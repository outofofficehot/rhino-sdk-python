"""
Deposit Addresses API for the Rhino SDK.
"""

from datetime import datetime
from typing import Any, Optional

from rhino_sdk.api.client import AsyncRhinoAPIClient, RhinoAPIClient
from rhino_sdk.types import (
    ChainConfig,
    DepositAddress,
    DepositAddressHistoryEntry,
    DepositAddressStatus,
    PostBridgeData,
    SupportedToken,
)


class DepositAddressesAPI:
    """Synchronous Deposit Addresses API client."""

    def __init__(self, client: RhinoAPIClient):
        self._client = client

    def create(
        self,
        deposit_chains: list[str],
        destination_chain: str,
        destination_address: str,
        token_out: Optional[str] = None,
        address_note: Optional[str] = None,
        post_bridge_data: Optional[PostBridgeData] = None,
        refund_address: Optional[str] = None,
        webhook_url: Optional[str] = None,
        reuse_policy: str = "reuse-existing",
    ) -> list[DepositAddress]:
        """Create a new Smart Deposit Address."""
        body: dict[str, Any] = {
            "depositChains": deposit_chains,
            "destinationChain": destination_chain,
            "destinationAddress": destination_address,
            "reusePolicy": reuse_policy,
        }
        if token_out:
            body["tokenOut"] = token_out
        if address_note:
            body["addressNote"] = address_note
        if post_bridge_data:
            body["postBridgeData"] = post_bridge_data.to_api_dict()
        if refund_address:
            body["refundAddress"] = refund_address
        if webhook_url:
            body["webhookUrl"] = webhook_url

        data = self._client.post("/sda/deposit-addresses", json=body)
        return [DepositAddress.model_validate(item) for item in data]

    def create_for_all_evm_chains(
        self,
        destination_chain: str,
        destination_address: str,
        token_out: Optional[str] = None,
        address_note: Optional[str] = None,
        post_bridge_data: Optional[PostBridgeData] = None,
        refund_address: Optional[str] = None,
        webhook_url: Optional[str] = None,
        reuse_policy: str = "reuse-existing",
    ) -> list[DepositAddress]:
        """Create SDAs on all supported EVM chains."""
        supported_chains = self.get_supported_chains(chain_type="EVM")
        return self.create(
            deposit_chains=supported_chains,
            destination_chain=destination_chain,
            destination_address=destination_address,
            token_out=token_out,
            address_note=address_note,
            post_bridge_data=post_bridge_data,
            refund_address=refund_address,
            webhook_url=webhook_url,
            reuse_policy=reuse_policy,
        )

    def get_status(
        self,
        deposit_address: str,
        deposit_chain: str,
    ) -> DepositAddressStatus:
        """Get the status of a Smart Deposit Address."""
        data = self._client.get(f"/sda/deposit-addresses/{deposit_address}/{deposit_chain}")
        return DepositAddressStatus.model_validate(data)

    def get_public_status(
        self,
        deposit_address: str,
        deposit_chain: str,
        destination_address: str,
    ) -> dict[str, Any]:
        """Get public status of a Smart Deposit Address (for frontend use)."""
        return self._client.get(
            f"/sda/deposit-addresses/{deposit_address}/{deposit_chain}/public-status",
            params={"destinationAddress": destination_address},
            require_auth=True,
        )

    def activate(
        self,
        deposit_address: str,
        deposit_chain: str,
    ) -> DepositAddressStatus:
        """Reactivate an inactive Smart Deposit Address."""
        data = self._client.patch(
            f"/sda/deposit-addresses/{deposit_address}/{deposit_chain}/activate"
        )
        return DepositAddressStatus.model_validate(data)

    def get_history(
        self,
        deposit_address: str,
        deposit_chain: str,
        from_timestamp: Optional[datetime] = None,
        to_timestamp: Optional[datetime] = None,
    ) -> list[DepositAddressHistoryEntry]:
        """Get the history of a Smart Deposit Address."""
        params: dict[str, str] = {}
        if from_timestamp:
            params["from"] = from_timestamp.isoformat()
        if to_timestamp:
            params["to"] = to_timestamp.isoformat()

        data = self._client.get(
            f"/sda/deposit-addresses/{deposit_address}/{deposit_chain}/history",
            params=params if params else None,
        )
        return [DepositAddressHistoryEntry.model_validate(item) for item in data]

    def get_supported_chains(self, chain_type: Optional[str] = None) -> list[str]:
        """Get list of chains that support Smart Deposit Addresses."""
        config = self._client.get("/bridge/configs", require_auth=False)
        chains = []
        for chain, chain_config in config.items():
            if chain_config.get("status") != "enabled":
                continue
            if not chain_config.get("enabledDepositAddress"):
                continue
            if chain_type and chain_config.get("type") != chain_type:
                continue
            chains.append(chain)
        return chains

    def get_supported_configs(self) -> dict[str, ChainConfig]:
        """Get config for chains that support Smart Deposit Addresses."""
        config = self._client.get("/bridge/configs", require_auth=False)
        return {
            chain: ChainConfig.model_validate(chain_config)
            for chain, chain_config in config.items()
            if chain_config.get("enabledDepositAddress")
        }

    def get_supported_tokens(
        self,
        deposit_chain: str,
        destination_chain: str,
        token_out: Optional[str] = None,
    ) -> list[SupportedToken]:
        """Get supported tokens between two chains."""
        params: dict[str, str] = {}
        if token_out:
            params["tokenOut"] = token_out

        data = self._client.get(
            f"/sda/deposit-addresses/{deposit_chain}/{destination_chain}/supported-tokens",
            params=params if params else None,
        )
        return [SupportedToken.model_validate(item) for item in data]

    def search(
        self,
        address_note: Optional[str] = None,
        deposit_chain: Optional[str] = None,
        destination_chain: Optional[str] = None,
        destination_address: Optional[str] = None,
        page_size: int = 20,
        page_token: Optional[str] = None,
    ) -> dict[str, Any]:
        """Search for Smart Deposit Addresses."""
        params: dict[str, Any] = {"pageSize": page_size}
        if address_note:
            params["addressNote"] = address_note
        if deposit_chain:
            params["depositChain"] = deposit_chain
        if destination_chain:
            params["destinationChain"] = destination_chain
        if destination_address:
            params["destinationAddress"] = destination_address
        if page_token:
            params["pageToken"] = page_token

        return self._client.get("/sda/deposit-addresses/search", params=params)


class AsyncDepositAddressesAPI:
    """Asynchronous Deposit Addresses API client."""

    def __init__(self, client: AsyncRhinoAPIClient):
        self._client = client

    async def create(
        self,
        deposit_chains: list[str],
        destination_chain: str,
        destination_address: str,
        token_out: Optional[str] = None,
        address_note: Optional[str] = None,
        post_bridge_data: Optional[PostBridgeData] = None,
        refund_address: Optional[str] = None,
        webhook_url: Optional[str] = None,
        reuse_policy: str = "reuse-existing",
    ) -> list[DepositAddress]:
        """Create a new Smart Deposit Address."""
        body: dict[str, Any] = {
            "depositChains": deposit_chains,
            "destinationChain": destination_chain,
            "destinationAddress": destination_address,
            "reusePolicy": reuse_policy,
        }
        if token_out:
            body["tokenOut"] = token_out
        if address_note:
            body["addressNote"] = address_note
        if post_bridge_data:
            body["postBridgeData"] = post_bridge_data.to_api_dict()
        if refund_address:
            body["refundAddress"] = refund_address
        if webhook_url:
            body["webhookUrl"] = webhook_url

        data = await self._client.post("/sda/deposit-addresses", json=body)
        return [DepositAddress.model_validate(item) for item in data]

    async def create_for_all_evm_chains(
        self,
        destination_chain: str,
        destination_address: str,
        token_out: Optional[str] = None,
        address_note: Optional[str] = None,
        post_bridge_data: Optional[PostBridgeData] = None,
        refund_address: Optional[str] = None,
        webhook_url: Optional[str] = None,
        reuse_policy: str = "reuse-existing",
    ) -> list[DepositAddress]:
        """Create SDAs on all supported EVM chains."""
        supported_chains = await self.get_supported_chains(chain_type="EVM")
        return await self.create(
            deposit_chains=supported_chains,
            destination_chain=destination_chain,
            destination_address=destination_address,
            token_out=token_out,
            address_note=address_note,
            post_bridge_data=post_bridge_data,
            refund_address=refund_address,
            webhook_url=webhook_url,
            reuse_policy=reuse_policy,
        )

    async def get_status(
        self,
        deposit_address: str,
        deposit_chain: str,
    ) -> DepositAddressStatus:
        """Get the status of a Smart Deposit Address."""
        data = await self._client.get(
            f"/sda/deposit-addresses/{deposit_address}/{deposit_chain}"
        )
        return DepositAddressStatus.model_validate(data)

    async def get_public_status(
        self,
        deposit_address: str,
        deposit_chain: str,
        destination_address: str,
    ) -> dict[str, Any]:
        """Get public status of a Smart Deposit Address (for frontend use)."""
        return await self._client.get(
            f"/sda/deposit-addresses/{deposit_address}/{deposit_chain}/public-status",
            params={"destinationAddress": destination_address},
            require_auth=True,
        )

    async def activate(
        self,
        deposit_address: str,
        deposit_chain: str,
    ) -> DepositAddressStatus:
        """Reactivate an inactive Smart Deposit Address."""
        data = await self._client.patch(
            f"/sda/deposit-addresses/{deposit_address}/{deposit_chain}/activate"
        )
        return DepositAddressStatus.model_validate(data)

    async def get_history(
        self,
        deposit_address: str,
        deposit_chain: str,
        from_timestamp: Optional[datetime] = None,
        to_timestamp: Optional[datetime] = None,
    ) -> list[DepositAddressHistoryEntry]:
        """Get the history of a Smart Deposit Address."""
        params: dict[str, str] = {}
        if from_timestamp:
            params["from"] = from_timestamp.isoformat()
        if to_timestamp:
            params["to"] = to_timestamp.isoformat()

        data = await self._client.get(
            f"/sda/deposit-addresses/{deposit_address}/{deposit_chain}/history",
            params=params if params else None,
        )
        return [DepositAddressHistoryEntry.model_validate(item) for item in data]

    async def get_supported_chains(self, chain_type: Optional[str] = None) -> list[str]:
        """Get list of chains that support Smart Deposit Addresses."""
        config = await self._client.get("/bridge/configs", require_auth=False)
        chains = []
        for chain, chain_config in config.items():
            if chain_config.get("status") != "enabled":
                continue
            if not chain_config.get("enabledDepositAddress"):
                continue
            if chain_type and chain_config.get("type") != chain_type:
                continue
            chains.append(chain)
        return chains

    async def get_supported_configs(self) -> dict[str, ChainConfig]:
        """Get config for chains that support Smart Deposit Addresses."""
        config = await self._client.get("/bridge/configs", require_auth=False)
        return {
            chain: ChainConfig.model_validate(chain_config)
            for chain, chain_config in config.items()
            if chain_config.get("enabledDepositAddress")
        }

    async def get_supported_tokens(
        self,
        deposit_chain: str,
        destination_chain: str,
        token_out: Optional[str] = None,
    ) -> list[SupportedToken]:
        """Get supported tokens between two chains."""
        params: dict[str, str] = {}
        if token_out:
            params["tokenOut"] = token_out

        data = await self._client.get(
            f"/sda/deposit-addresses/{deposit_chain}/{destination_chain}/supported-tokens",
            params=params if params else None,
        )
        return [SupportedToken.model_validate(item) for item in data]

    async def search(
        self,
        address_note: Optional[str] = None,
        deposit_chain: Optional[str] = None,
        destination_chain: Optional[str] = None,
        destination_address: Optional[str] = None,
        page_size: int = 20,
        page_token: Optional[str] = None,
    ) -> dict[str, Any]:
        """Search for Smart Deposit Addresses."""
        params: dict[str, Any] = {"pageSize": page_size}
        if address_note:
            params["addressNote"] = address_note
        if deposit_chain:
            params["depositChain"] = deposit_chain
        if destination_chain:
            params["destinationChain"] = destination_chain
        if destination_address:
            params["destinationAddress"] = destination_address
        if page_token:
            params["pageToken"] = page_token

        return await self._client.get("/sda/deposit-addresses/search", params=params)
