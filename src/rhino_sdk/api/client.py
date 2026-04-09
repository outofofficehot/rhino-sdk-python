"""
HTTP client for the Rhino API.
"""

import os
from typing import Any, Optional, TypeVar

import httpx

from rhino_sdk.constants import DEFAULT_API_URL, DEFAULT_TIMEOUT_SECONDS
from rhino_sdk.exceptions import NetworkError, RhinoAPIError

T = TypeVar("T")


class RhinoAPIClient:
    """Synchronous HTTP client for the Rhino API."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: int = DEFAULT_TIMEOUT_SECONDS,
    ):
        self.api_key = api_key or os.environ.get("RHINO_API_KEY")
        self.base_url = (base_url or os.environ.get("RHINO_API_URL") or DEFAULT_API_URL).rstrip("/")
        self.timeout = timeout
        self._jwt: Optional[str] = None
        self._client = httpx.Client(timeout=timeout)

    def _get_headers(self, require_auth: bool = True) -> dict[str, str]:
        """Get headers for API requests."""
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        if require_auth and self._jwt:
            headers["Authorization"] = self._jwt
        return headers

    def _ensure_authenticated(self) -> None:
        """Ensure we have a valid JWT."""
        if self._jwt:
            return

        if not self.api_key:
            raise RhinoAPIError("API key required for authenticated requests")

        # Get JWT from auth endpoint
        response = self._client.post(
            f"{self.base_url}/authentication/auth/apiKey",
            headers={"Content-Type": "application/json"},
            json={"apiKey": self.api_key},
        )

        if response.status_code != 200:
            raise RhinoAPIError(
                message="Authentication failed",
                status_code=response.status_code,
                details=response.json() if response.content else None,
            )

        data = response.json()
        self._jwt = data.get("jwt")

    def _handle_response(self, response: httpx.Response) -> Any:
        """Handle API response and raise appropriate errors."""
        if response.status_code >= 400:
            try:
                error_data = response.json()
                message = error_data.get("message", "Unknown error")
                code = error_data.get("code")
            except Exception:
                message = response.text or "Unknown error"
                code = None

            raise RhinoAPIError(
                message=message,
                status_code=response.status_code,
                code=code,
            )

        if response.status_code == 204:
            return None

        return response.json()

    def get(
        self,
        path: str,
        params: Optional[dict[str, Any]] = None,
        require_auth: bool = True,
    ) -> Any:
        """Make a GET request."""
        if require_auth:
            self._ensure_authenticated()

        try:
            response = self._client.get(
                f"{self.base_url}{path}",
                params=params,
                headers=self._get_headers(require_auth),
            )
            return self._handle_response(response)
        except httpx.RequestError as e:
            raise NetworkError(f"Request failed: {e}") from e

    def post(
        self,
        path: str,
        json: Optional[dict[str, Any]] = None,
        require_auth: bool = True,
    ) -> Any:
        """Make a POST request."""
        if require_auth:
            self._ensure_authenticated()

        try:
            response = self._client.post(
                f"{self.base_url}{path}",
                json=json,
                headers=self._get_headers(require_auth),
            )
            return self._handle_response(response)
        except httpx.RequestError as e:
            raise NetworkError(f"Request failed: {e}") from e

    def patch(
        self,
        path: str,
        json: Optional[dict[str, Any]] = None,
        require_auth: bool = True,
    ) -> Any:
        """Make a PATCH request."""
        if require_auth:
            self._ensure_authenticated()

        try:
            response = self._client.patch(
                f"{self.base_url}{path}",
                json=json,
                headers=self._get_headers(require_auth),
            )
            return self._handle_response(response)
        except httpx.RequestError as e:
            raise NetworkError(f"Request failed: {e}") from e

    def close(self) -> None:
        """Close the HTTP client."""
        self._client.close()

    def __enter__(self) -> "RhinoAPIClient":
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()


class AsyncRhinoAPIClient:
    """Asynchronous HTTP client for the Rhino API."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: int = DEFAULT_TIMEOUT_SECONDS,
    ):
        self.api_key = api_key or os.environ.get("RHINO_API_KEY")
        self.base_url = (base_url or os.environ.get("RHINO_API_URL") or DEFAULT_API_URL).rstrip("/")
        self.timeout = timeout
        self._jwt: Optional[str] = None
        self._client = httpx.AsyncClient(timeout=timeout)

    def _get_headers(self, require_auth: bool = True) -> dict[str, str]:
        """Get headers for API requests."""
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        if require_auth and self._jwt:
            headers["Authorization"] = self._jwt
        return headers

    async def _ensure_authenticated(self) -> None:
        """Ensure we have a valid JWT."""
        if self._jwt:
            return

        if not self.api_key:
            raise RhinoAPIError("API key required for authenticated requests")

        response = await self._client.post(
            f"{self.base_url}/authentication/auth/apiKey",
            headers={"Content-Type": "application/json"},
            json={"apiKey": self.api_key},
        )

        if response.status_code != 200:
            raise RhinoAPIError(
                message="Authentication failed",
                status_code=response.status_code,
                details=response.json() if response.content else None,
            )

        data = response.json()
        self._jwt = data.get("jwt")

    def _handle_response(self, response: httpx.Response) -> Any:
        """Handle API response and raise appropriate errors."""
        if response.status_code >= 400:
            try:
                error_data = response.json()
                message = error_data.get("message", "Unknown error")
                code = error_data.get("code")
            except Exception:
                message = response.text or "Unknown error"
                code = None

            raise RhinoAPIError(
                message=message,
                status_code=response.status_code,
                code=code,
            )

        if response.status_code == 204:
            return None

        return response.json()

    async def get(
        self,
        path: str,
        params: Optional[dict[str, Any]] = None,
        require_auth: bool = True,
    ) -> Any:
        """Make a GET request."""
        if require_auth:
            await self._ensure_authenticated()

        try:
            response = await self._client.get(
                f"{self.base_url}{path}",
                params=params,
                headers=self._get_headers(require_auth),
            )
            return self._handle_response(response)
        except httpx.RequestError as e:
            raise NetworkError(f"Request failed: {e}") from e

    async def post(
        self,
        path: str,
        json: Optional[dict[str, Any]] = None,
        require_auth: bool = True,
    ) -> Any:
        """Make a POST request."""
        if require_auth:
            await self._ensure_authenticated()

        try:
            response = await self._client.post(
                f"{self.base_url}{path}",
                json=json,
                headers=self._get_headers(require_auth),
            )
            return self._handle_response(response)
        except httpx.RequestError as e:
            raise NetworkError(f"Request failed: {e}") from e

    async def patch(
        self,
        path: str,
        json: Optional[dict[str, Any]] = None,
        require_auth: bool = True,
    ) -> Any:
        """Make a PATCH request."""
        if require_auth:
            await self._ensure_authenticated()

        try:
            response = await self._client.patch(
                f"{self.base_url}{path}",
                json=json,
                headers=self._get_headers(require_auth),
            )
            return self._handle_response(response)
        except httpx.RequestError as e:
            raise NetworkError(f"Request failed: {e}") from e

    async def close(self) -> None:
        """Close the HTTP client."""
        await self._client.aclose()

    async def __aenter__(self) -> "AsyncRhinoAPIClient":
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()
