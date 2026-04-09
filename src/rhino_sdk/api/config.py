"""
Config API for the Rhino SDK.
"""

from typing import Any

from rhino_sdk.api.client import AsyncRhinoAPIClient, RhinoAPIClient
from rhino_sdk.types import ChainConfig, SwapTokenConfig


class ConfigAPI:
    """Synchronous Config API client."""

    def __init__(self, client: RhinoAPIClient):
        self._client = client

    def bridge(self) -> dict[str, ChainConfig]:
        """Get the bridge configuration."""
        data = self._client.get("/bridge/configs", require_auth=False)
        return {chain: ChainConfig.model_validate(config) for chain, config in data.items()}

    def swap_tokens(self) -> dict[str, list[SwapTokenConfig]]:
        """Get the swap tokens configuration."""
        data = self._client.get("/bridge/bridge-swap-token-configs", require_auth=False)
        return {
            chain: [SwapTokenConfig.model_validate(token) for token in tokens]
            for chain, tokens in data.items()
        }

    def all(self) -> dict[str, Any]:
        """Get both bridge and swap tokens config in one call."""
        bridge_config = self.bridge()
        swap_tokens = self.swap_tokens()
        return {
            "bridge_config": bridge_config,
            "swap_tokens": swap_tokens,
        }


class AsyncConfigAPI:
    """Asynchronous Config API client."""

    def __init__(self, client: AsyncRhinoAPIClient):
        self._client = client

    async def bridge(self) -> dict[str, ChainConfig]:
        """Get the bridge configuration."""
        data = await self._client.get("/bridge/configs", require_auth=False)
        return {chain: ChainConfig.model_validate(config) for chain, config in data.items()}

    async def swap_tokens(self) -> dict[str, list[SwapTokenConfig]]:
        """Get the swap tokens configuration."""
        data = await self._client.get("/bridge/bridge-swap-token-configs", require_auth=False)
        return {
            chain: [SwapTokenConfig.model_validate(token) for token in tokens]
            for chain, tokens in data.items()
        }

    async def all(self) -> dict[str, Any]:
        """Get both bridge and swap tokens config in one call."""
        bridge_config = await self.bridge()
        swap_tokens = await self.swap_tokens()
        return {
            "bridge_config": bridge_config,
            "swap_tokens": swap_tokens,
        }
