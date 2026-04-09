"""
USD Prices API for the Rhino SDK.
"""

from datetime import datetime
from decimal import Decimal
from typing import Optional

import httpx

from rhino_sdk.constants import DEFAULT_API_URL
from rhino_sdk.types import UsdPrice


class UsdPricesAPI:
    """Synchronous USD Prices API client."""

    def __init__(self, base_url: str = DEFAULT_API_URL):
        self._base_url = f"{base_url.rstrip('/')}/usd-prices"
        self._client = httpx.Client()

    def get_all(self) -> dict[str, UsdPrice]:
        """Get USD prices for all supported tokens."""
        response = self._client.get(f"{self._base_url}/usd-prices")
        response.raise_for_status()
        data = response.json()

        return {
            token: UsdPrice(
                token=token,
                price=Decimal(str(info["price"])),
                timestamp=datetime.fromisoformat(info["timestamp"].replace("Z", "+00:00")),
            )
            for token, info in data.items()
        }

    def get_token(self, token: str) -> Optional[UsdPrice]:
        """Get USD price for a specific token."""
        try:
            response = self._client.get(f"{self._base_url}/usd-price/{token}")
            response.raise_for_status()
            data = response.json()

            return UsdPrice(
                token=token,
                price=Decimal(str(data["price"])),
                timestamp=datetime.fromisoformat(data["timestamp"].replace("Z", "+00:00")),
            )
        except httpx.HTTPStatusError:
            return None


class AsyncUsdPricesAPI:
    """Asynchronous USD Prices API client."""

    def __init__(self, base_url: str = DEFAULT_API_URL):
        self._base_url = f"{base_url.rstrip('/')}/usd-prices"
        self._client = httpx.AsyncClient()

    async def get_all(self) -> dict[str, UsdPrice]:
        """Get USD prices for all supported tokens."""
        response = await self._client.get(f"{self._base_url}/usd-prices")
        response.raise_for_status()
        data = response.json()

        return {
            token: UsdPrice(
                token=token,
                price=Decimal(str(info["price"])),
                timestamp=datetime.fromisoformat(info["timestamp"].replace("Z", "+00:00")),
            )
            for token, info in data.items()
        }

    async def get_token(self, token: str) -> Optional[UsdPrice]:
        """Get USD price for a specific token."""
        try:
            response = await self._client.get(f"{self._base_url}/usd-price/{token}")
            response.raise_for_status()
            data = response.json()

            return UsdPrice(
                token=token,
                price=Decimal(str(data["price"])),
                timestamp=datetime.fromisoformat(data["timestamp"].replace("Z", "+00:00")),
            )
        except httpx.HTTPStatusError:
            return None
