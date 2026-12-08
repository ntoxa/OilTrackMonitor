"""Scheduled OilTrack tank connection monitor with Telegram notifications."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any

import requests

from oiltrack_client.api_client import APIError, DEFAULT_BASE_URL, OilTrackClient
from oiltrack_client.models import CollectedApplicantData


LOGGER = logging.getLogger("oiltrack_monitor")
TELEGRAM_MESSAGE_LIMIT = 4096


@dataclass(frozen=True)
class AccountToken:
    name: str
    token: str


@dataclass(frozen=True)
class MonitorConfig:
    tokens: list[AccountToken]
    threshold_hours: float
    telegram_bot_token: str
    telegram_chat_id: str
    api_base_url: str = DEFAULT_BASE_URL
    timeout_seconds: float = 15


@dataclass(frozen=True)
class StaleTank:
    account_name: str
    applicant_name: str
    applicant_bin: str
    object_name: str
    tank_name: str
    tank_id: int
    last_connection: datetime | None
    age: timedelta | None


class ConfigurationError(ValueError):
    """Raised when the monitor configuration is missing or invalid."""


class TelegramNotificationError(RuntimeError):
    """Raised when Telegram rejects or cannot receive a notification."""


def load_config(config_path: Path) -> MonitorConfig:
    try:
        raw = json.loads(config_path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ConfigurationError(
            f"Config file not found: {config_path}. Copy monitor_config.example.json "
            "to monitor_config.json and fill in credentials."
        ) from exc
    except (OSError, json.JSONDecodeError) as exc:
        raise ConfigurationError(f"Cannot read config {config_path}: {exc}") from exc

    if not isinstance(raw, dict):
        raise ConfigurationError("The config root must be a JSON object")

    raw_tokens = raw.get("tokens")
    if not isinstance(raw_tokens, list) or not raw_tokens:
        raise ConfigurationError("Config must contain a non-empty 'tokens' list")

    tokens: list[AccountToken] = []
    for index, item in enumerate(raw_tokens, start=1):
        if isinstance(item, str):
            name, token = f"Аккаунт {index}", item
        elif isinstance(item, dict):
            name = str(item.get("name") or f"Аккаунт {index}")
            token = item.get("token")
        else:
            raise ConfigurationError(
                f"Token #{index} must be a string or an object with name/token"
            )
        if not isinstance(token, str) or not token.strip():
            raise ConfigurationError(f"Bearer token is empty for {name!r}")
        tokens.append(AccountToken(name=name, token=token.strip()))

    try:
        threshold_hours = float(raw.get("threshold_hours", 1))
        timeout_seconds = float(raw.get("timeout_seconds", 15))
    except (TypeError, ValueError) as exc:
        raise ConfigurationError("threshold_hours and timeout_seconds must be numbers") from exc
    if threshold_hours <= 0:
        raise ConfigurationError("threshold_hours must be greater than zero")
    if timeout_seconds <= 0:
        raise ConfigurationError("timeout_seconds must be greater than zero")

    telegram = raw.get("telegram")
    if not isinstance(telegram, dict):
        raise ConfigurationError("Config must contain a 'telegram' object")
    bot_token = telegram.get("bot_token")
    chat_id = telegram.get("chat_id")
    if not isinstance(bot_token, str) or not bot_token.strip():
        raise ConfigurationError("telegram.bot_token is required")
    if not isinstance(chat_id, (str, int)) or not str(chat_id).strip():
        raise ConfigurationError("telegram.chat_id is required")

    return MonitorConfig(
        tokens=tokens,
        threshold_hours=threshold_hours,
        telegram_bot_token=bot_token.strip(),
        telegram_chat_id=str(chat_id).strip(),
        api_base_url=str(raw.get("api_base_url") or DEFAULT_BASE_URL).rstrip("/"),
        timeout_seconds=timeout_seconds,
    )


def _as_utc(value: datetime) -> datetime:
    """Treat timestamps without an offset as UTC; normalize offset timestamps."""
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def find_stale_tanks(
    applicant: CollectedApplicantData,
    account_name: str,
    threshold: timedelta,
    now: datetime | None = None,
) -> list[StaleTank]:
    checked_at = _as_utc(now or datetime.now(timezone.utc))
    stale: list[StaleTank] = []

    for obj in applicant.objects:
        for tank in obj.tanks:
            last_connection = tank.lastConnectionTime
            if last_connection is None:
                stale.append(
                    StaleTank(
                        account_name=account_name,
                        applicant_name=applicant.applicantName,
                        applicant_bin=applicant.applicantBin,
                        object_name=obj.objectName,
                        tank_name=tank.tankName,
                        tank_id=tank.tankId,
                        last_connection=None,
                        age=None,
                    )
                )
                continue

            last_connection = _as_utc(last_connection)
            age = checked_at - last_connection
            if age > threshold:
                stale.append(
                    StaleTank(
                        account_name=account_name,
                        applicant_name=applicant.applicantName,
                        applicant_bin=applicant.applicantBin,
                        object_name=obj.objectName,
                        tank_name=tank.tankName,
                        tank_id=tank.tankId,
                        last_connection=last_connection,
                        age=age,
                    )
                )
    return stale


def check_account(config: MonitorConfig, account: AccountToken) -> list[StaleTank]:
    with OilTrackClient(
        base_url=config.api_base_url,
        token=account.token,
        timeout=config.timeout_seconds,
    ) as client:
        response = client.get_applicant_data()

    if not response.success:
        raise APIError(200, response.error or "API reported an unsuccessful response")
    if response.applicantData is None:
        raise APIError(200, "API response does not contain applicantData")

    return find_stale_tanks(
        response.applicantData,
        account.name,
        timedelta(hours=config.threshold_hours),
    )


def _format_alert(item: StaleTank, threshold_hours: float) -> str:
    last_seen = (
        "соединение не зафиксировано"
        if item.last_connection is None
        else item.last_connection.strftime("%Y-%m-%d %H:%M:%S UTC")
    )
    age = "нет данных о времени" if item.age is None else f"{item.age.total_seconds() / 3600:.2f} ч"
    return (
        f"Аккаунт: {item.account_name}\n"
        f"Заявитель: {item.applicant_name} (БИН {item.applicant_bin})\n"
        f"Объект: {item.object_name}\n"
        f"Резервуар: {item.tank_name} (ID {item.tank_id})\n"
        f"Последнее соединение: {last_seen}\n"
        f"Без соединения: {age}; порог: {threshold_hours:g} ч"
    )


def _split_message(text: str, limit: int = TELEGRAM_MESSAGE_LIMIT) -> list[str]:
    chunks: list[str] = []
    current = ""
    for line in text.splitlines():
        while len(line) > limit:
            if current:
                chunks.append(current)
                current = ""
            chunks.append(line[:limit])
            line = line[limit:]
        candidate = f"{current}\n{line}" if current else line
        if len(candidate) > limit:
            chunks.append(current)
            current = line
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks


def send_telegram(config: MonitorConfig, alerts: list[StaleTank]) -> None:
    if not alerts:
        return

    sections = [
        "⚠️ Обнаружены резервуары без успешного соединения дольше порога:\n"
        + _format_alert(item, config.threshold_hours)
        for item in alerts
    ]
    messages = _split_message("\n\n".join(sections))
    url = f"https://api.telegram.org/bot{config.telegram_bot_token}/sendMessage"

    with requests.Session() as session:
        for message in messages:
            try:
                response = session.post(
                    url,
                    json={"chat_id": config.telegram_chat_id, "text": message},
                    timeout=config.timeout_seconds,
                )
                response.raise_for_status()
                payload: Any = response.json()
            except requests.RequestException as exc:
                # Do not log the request URL: Telegram embeds the bot token in it.
                raise TelegramNotificationError(
                    f"Telegram request failed ({type(exc).__name__})"
                ) from exc
            except ValueError as exc:
                raise TelegramNotificationError("Telegram returned invalid JSON") from exc

            if not isinstance(payload, dict) or not payload.get("ok"):
                raise TelegramNotificationError("Telegram rejected the notification")


def _configure_logging() -> None:
    log_dir = Path(__file__).resolve().parent / "logs"
    log_dir.mkdir(exist_ok=True)
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    file_handler = RotatingFileHandler(
        log_dir / "monitor.log", maxBytes=2_000_000, backupCount=3, encoding="utf-8"
    )
    file_handler.setFormatter(formatter)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    LOGGER.setLevel(logging.INFO)
    LOGGER.addHandler(file_handler)
    LOGGER.addHandler(console_handler)


def run(config: MonitorConfig) -> int:
    alerts: list[StaleTank] = []
    failed_accounts: list[str] = []

    for account in config.tokens:
        try:
            account_alerts = check_account(config, account)
            alerts.extend(account_alerts)
            LOGGER.info(
                "Проверен аккаунт %s: обнаружено проблемных резервуаров: %d",
                account.name,
                len(account_alerts),
            )
        except Exception as exc:
            failed_accounts.append(account.name)
            LOGGER.error("Ошибка проверки аккаунта %s: %s", account.name, exc)

    if alerts:
        for item in alerts:
            LOGGER.warning("Резервуар без соединения: %s", _format_alert(item, config.threshold_hours))
        try:
            send_telegram(config, alerts)
            LOGGER.info("Telegram: отправлено уведомлений о резервуарах: %d", len(alerts))
        except TelegramNotificationError as exc:
            LOGGER.error("Не удалось отправить Telegram-уведомление: %s", exc)
            return 1
    else:
        LOGGER.info("Проблемных резервуаров не обнаружено")

    return 1 if failed_accounts else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Мониторинг соединения резервуаров OilTrack")
    parser.add_argument(
        "--config",
        type=Path,
        default=Path(__file__).resolve().parent / "monitor_config.json",
        help="путь к JSON-конфигу (по умолчанию monitor_config.json рядом с программой)",
    )
    args = parser.parse_args(argv)
    _configure_logging()

    try:
        config = load_config(args.config)
        LOGGER.info(
            "Запуск проверки: аккаунтов=%d, порог=%.2f ч",
            len(config.tokens),
            config.threshold_hours,
        )
        return run(config)
    except ConfigurationError as exc:
        LOGGER.error("Ошибка конфигурации: %s", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
