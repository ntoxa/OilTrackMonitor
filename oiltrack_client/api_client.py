"""Small ``requests`` client for the Sunp API described by swagger.json."""

from __future__ import annotations

import uuid
from typing import Any, Mapping, Optional, TypeVar, cast
from urllib.parse import quote

import requests
from oiltrack_client.models import (
    ApiModel,
    GetApplicantDataResponseBody,
    GetPackageStatusResponseBody,
    GetPackagesStatusResponseBody,
    RefItem,
    ResponseBodyBase,
)


DEFAULT_BASE_URL = "https://sunp-api.qoldau.kz"
_ClientT = TypeVar("_ClientT", bound="BaseAPIClient")
_ModelT = TypeVar("_ModelT", bound=ApiModel)


class APIError(Exception):
    """Raised when a request fails or the API returns an unsuccessful status."""

    def __init__(self, status_code: int, message: str) -> None:
        self.status_code = status_code
        self.message = message
        super().__init__(f"API error ({status_code}): {message}")


def _json_body(body: Any) -> Any:
    """Convert the project's dataclass API models to JSON-compatible data."""
    if hasattr(body, "to_dict"):
        return body.to_dict()
    if isinstance(body, Mapping):
        return dict(body)
    return body


def _parse_model(model_type: type[_ModelT], data: Any) -> _ModelT:
    """Deserialize one JSON object into its API dataclass."""
    if data is None:
        raise APIError(200, f"Expected a {model_type.__name__} response, got an empty body")
    return cast(_ModelT, model_type.from_dict(data))


class BaseAPIClient:
    """HTTP transport shared by API clients.

    A Bearer token is required by the API and is sent with every request.
    """

    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        token: Optional[str] = None,
        timeout: float = 10,
        session: Optional[requests.Session] = None,
    ) -> None:
        if not token or not token.strip():
            raise ValueError("A non-empty Bearer token is required")

        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = session or requests.Session()
        self.session.headers.update(
            {
                "Accept": "application/json",
                "Content-Type": "application/json",
            }
        )
        self.session.headers["Authorization"] = f"Bearer {token.strip()}"

    def _request(
        self,
        method: str,
        endpoint: str,
        *,
        response_format: str = "json",
        **kwargs: Any,
    ) -> Any:
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        kwargs.setdefault("timeout", self.timeout)

        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
        except requests.HTTPError as exc:
            response = exc.response
            status_code = response.status_code if response is not None else 0
            message = response.text if response is not None else str(exc)
            raise APIError(status_code, message) from exc
        except requests.RequestException as exc:
            raise APIError(0, str(exc)) from exc

        if response_format == "content":
            return response.content
        if not response.content:
            return None

        try:
            return response.json()
        except ValueError:
            # Some Swagger operations advertise text/plain despite returning
            # useful content; preserve it rather than hiding it in a decode error.
            return response.text

    def get(self, endpoint: str, params: Optional[Mapping[str, Any]] = None) -> Any:
        return self._request("GET", endpoint, params=params)

    def post(self, endpoint: str, data: Any) -> Any:
        return self._request("POST", endpoint, json=_json_body(data))

    def close(self) -> None:
        self.session.close()

    def __enter__(self: _ClientT) -> _ClientT:
        return self

    def __exit__(self, exc_type: Any, exc_value: Any, traceback: Any) -> None:
        self.close()


class OilTrackClient(BaseAPIClient):
    """Convenience methods for the operations in the supplied Swagger file."""

    # Assistant endpoints have ``type: file`` responses in Swagger, so these
    # methods return response bytes.
    def get_assistant_overview(self) -> bytes:
        return self._request(
            "GET", "/Assistant/Overview", response_format="content",
            headers={"Accept": "*/*"},
        )

    def get_assistant_packages(self, limit: int = 10) -> bytes:
        return self._request(
            "GET", "/Assistant/Packages", params={"limit": limit},
            response_format="content", headers={"Accept": "*/*"},
        )

    def get_assistant_package(self, package_id: str) -> bytes:
        return self._request(
            "GET", f"/Assistant/Packages/{quote(package_id, safe='')}",
            response_format="content",
            headers={"Accept": "*/*"},
        )

    def get_assistant_measurements(self, days: int = 3) -> bytes:
        return self._request(
            "GET", "/Assistant/Measurements", params={"days": days},
            response_format="content", headers={"Accept": "*/*"},
        )

    def send_flowmeter_indicators(self, data: Any) -> ResponseBodyBase:
        return _parse_model(
            ResponseBodyBase, self.post("/Device/SendFlowmeterIndicators", data)
        )

    def send_electronic_scale_data(self, data: Any) -> ResponseBodyBase:
        return _parse_model(
            ResponseBodyBase, self.post("/ElectronicScale/SendElectronicScaleData", data)
        )

    def get_applicant_data(
        self, request_guid: Optional[str] = None
    ) -> GetApplicantDataResponseBody:
        return _parse_model(
            GetApplicantDataResponseBody,
            self.post(
                "/Provider/GetApplicantData",
                {"requestGuid": request_guid or str(uuid.uuid4())},
            ),
        )

    def get_package_status(
        self, package_id: str, request_guid: Optional[str] = None
    ) -> GetPackageStatusResponseBody:
        return _parse_model(
            GetPackageStatusResponseBody,
            self.post(
                "/Provider/GetPackageStatus",
                {
                    "requestGuid": request_guid or str(uuid.uuid4()),
                    "packageId": package_id,
                },
            ),
        )

    def get_packages_status(
        self, package_ids: list[str], request_guid: Optional[str] = None
    ) -> GetPackagesStatusResponseBody:
        return _parse_model(
            GetPackagesStatusResponseBody,
            self.post(
                "/Provider/GetPackagesStatus",
                {
                    "requestGuid": request_guid or str(uuid.uuid4()),
                    "packageIds": package_ids,
                },
            ),
        )

    def get_oil_product_type_reference(self) -> list[RefItem]:
        items = self.get("/Reference/GetOilProductTypeReference")
        if items is None:
            raise APIError(200, "Expected a list of RefItem responses, got an empty body")
        return [_parse_model(RefItem, item) for item in items]

    def send_tank_indicators(self, data: Any) -> ResponseBodyBase:
        return _parse_model(ResponseBodyBase, self.post("/Tank/SendTankIndicators", data))

    def send_tank_transfers(self, data: Any) -> ResponseBodyBase:
        return _parse_model(ResponseBodyBase, self.post("/Tank/SendTankTransfers", data))


__all__ = ["APIError", "BaseAPIClient", "OilTrackClient", "DEFAULT_BASE_URL"]
