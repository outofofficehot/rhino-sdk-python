"""
Main SDK entry point.
"""

from typing import Optional

from rhino_sdk.api.bridge import AsyncBridgeAPI, BridgeAPI
from rhino_sdk.api.client import AsyncRhinoAPIClient, RhinoAPIClient
from rhino_sdk.api.config import AsyncConfigAPI, ConfigAPI
from rhino_sdk.api.deposit_addresses import AsyncDepositAddressesAPI, DepositAddressesAPI
from rhino_sdk.api.usd_prices import AsyncUsdPricesAPI, UsdPricesAPI
from rhino_sdk.api.webhook import AsyncWebhookAPI, WebhookAPI
from rhino_sdk.constants import DEFAULT_API_URL


class RhinoSDK:
    """
    Synchronous Rhino SDK.

    Example:
        >>> sdk = RhinoSDK(api_key="your_api_key")
        >>> config = sdk.config.bridge()
        >>> print(list(config.keys()))
        ['ETHEREUM', 'ARBITRUM', 'BASE', ...]
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = DEFAULT_API_URL,
        timeout: int = 30,
    ):
        """
        Initialize the Rhino SDK.

        Args:
            api_key: Your Rhino API key. If not provided, will look for RHINO_API_KEY env var.
            base_url: Base URL for the Rhino API. Defaults to mainnet.
            timeout: Request timeout in seconds.
        """
        self._client = RhinoAPIClient(api_key=api_key, base_url=base_url, timeout=timeout)
        self._base_url = base_url

        # Initialize API clients
        self.bridge = BridgeAPI(self._client)
        self.deposit_addresses = DepositAddressesAPI(self._client)
        self.config = ConfigAPI(self._client)
        self.usd_prices = UsdPricesAPI(base_url)
        self.webhook = WebhookAPI(base_url)

    def close(self) -> None:
        """Close the SDK and release resources."""
        self._client.close()

    def __enter__(self) -> "RhinoSDK":
        return self

    def __exit__(self, *args) -> None:
        self.close()


class AsyncRhinoSDK:
    """
    Asynchronous Rhino SDK.

    Example:
        >>> async def main():
        ...     sdk = AsyncRhinoSDK(api_key="your_api_key")
        ...     config = await sdk.config.bridge()
        ...     print(list(config.keys()))
        >>> asyncio.run(main())
        ['ETHEREUM', 'ARBITRUM', 'BASE', ...]
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = DEFAULT_API_URL,
        timeout: int = 30,
    ):
        """
        Initialize the async Rhino SDK.

        Args:
            api_key: Your Rhino API key. If not provided, will look for RHINO_API_KEY env var.
            base_url: Base URL for the Rhino API. Defaults to mainnet.
            timeout: Request timeout in seconds.
        """
        self._client = AsyncRhinoAPIClient(api_key=api_key, base_url=base_url, timeout=timeout)
        self._base_url = base_url

        # Initialize API clients
        self.bridge = AsyncBridgeAPI(self._client)
        self.deposit_addresses = AsyncDepositAddressesAPI(self._client)
        self.config = AsyncConfigAPI(self._client)
        self.usd_prices = AsyncUsdPricesAPI(base_url)
        self.webhook = AsyncWebhookAPI(base_url)

    async def close(self) -> None:
        """Close the SDK and release resources."""
        await self._client.close()

    async def __aenter__(self) -> "AsyncRhinoSDK":
        return self

    async def __aexit__(self, *args) -> None:
        await self.close()
