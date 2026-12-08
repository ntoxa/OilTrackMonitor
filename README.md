# OilTrack Tank Monitor

Проверяет список Bearer-токенов и отправляет уведомление в Telegram, если время
последнего соединения резервуара старше заданного порога. Резервуар без
`lastConnectionTime` также считается проблемным.

## Настройка

1. Установите Python 3.10 или новее.
2. В каталоге проекта создайте виртуальное окружение и установите зависимости:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

3. Скопируйте `monitor_config.example.json` в `monitor_config.json` и заполните:

   ```powershell
   Copy-Item monitor_config.example.json monitor_config.json
   ```

   - `tokens` — список Bearer-токенов и подписей для понятных уведомлений;
   - `threshold_hours` — допустимый возраст соединения в часах;
   - `telegram.bot_token` и `telegram.chat_id` — реквизиты Telegram-бота и чата.

   Конфиг `monitor_config.json` исключен из Git, так как содержит секреты.

## Запуск вручную

Из каталога проекта:

```powershell
.\.venv\Scripts\python.exe main.py
```

Можно указать другой файл конфигурации параметром `--config`. Результаты
проверки выводятся в консоль и записываются в `logs/monitor.log`.

## Планировщик заданий Windows

Создайте задачу с действием:

- **Программа:** полный путь к `.venv\Scripts\python.exe`;
- **Аргументы:** полный путь к `main.py` в кавычках (при необходимости добавьте
  `--config "полный\путь\к\monitor_config.json"`);
- **Рабочая папка:** каталог проекта.

Интервал запуска задается в Планировщике заданий. Порог устаревшего соединения
задается отдельно в `threshold_hours`.
