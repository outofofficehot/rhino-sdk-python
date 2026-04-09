"""
Bridge API for the Rhino SDK.
"""

from typing import Any, Optional

from rhino_sdk.api.client import AsyncRhinoAPIClient, RhinoAPIClient
from rhino_sdk.types import (
    BridgeHistoryEntry,
    BridgeHistoryResponse,
    BridgeMode,
    BridgeQuote,
    BridgeStatus,
    ChainConfig,
    PostBridgeData,
    QuoteCommitment,
    SwapTokenConfig,
)


class BridgeAPI:
    """Synchronous Bridge API client."""

    def __init__(self, client: RhinoAPIClient):
        self._client = client

    def get_public_quote(
        self,
        token: str,
        amount: str,
        chain_in: str,
        chain_out: str,
        mode: BridgeMode = BridgeMode.PAY,
    ) -> BridgeQuote:
        """Get a public bridge quote (no authentication required)."""
        data = self._client.get(
            "/bridge/quote/public",
            params={
                "token": token,
                "amount": amount,
                "chainIn": chain_in,
                "chainOut": chain_out,
                "mode": mode.value,
            },
            require_auth=False,
        )
        return BridgeQuote.model_validate(data)

    def get_swap_public_quote(
        self,
        token_in: str,
        token_out: str,
        amount: str,
        chain_in: str,
        chain_out: str,
        mode: BridgeMode = BridgeMode.PAY,
    ) -> BridgeQuote:
        """Get a public swap quote (no authentication required)."""
        data = self._client.get(
            "/bridge/quote/bridge-swap/public",
            params={
                "tokenIn": token_in,
                "tokenOut": token_out,
                "amount": amount,
                "chainIn": chain_in,
                "chainOut": chain_out,
                "mode": mode.value,
            },
            require_auth=False,
        )
        return BridgeQuote.model_validate(data)

    def get_user_quote(
        self,
        token: str,
        amount: str,
        chain_in: str,
        chain_out: str,
        depositor: str,
        recipient: str,
        mode: BridgeMode = BridgeMode.PAY,
        amount_native: Optional[str] = None,
        post_bridge_data: Optional[PostBridgeData] = None,
    ) -> BridgeQuote:
        """Get a user bridge quote (requires authentication)."""
        body: dict[str, Any] = {
            "token": token,
            "amount": amount,
            "chainIn": chain_in,
            "chainOut": chain_out,
            "depositor": depositor,
            "recipient": recipient,
            "mode": mode.value,
        }
        if amount_native:
            body["amountNative"] = amount_native
        if post_bridge_data:
            body["postBridgeData"] = post_bridge_data.to_api_dict()

        data = self._client.post("/bridge/quote/user", json=body)
        return BridgeQuote.model_validate(data)

    def get_swap_user_quote(
        self,
        token_in: str,
        token_out: str,
        amount: str,
        chain_in: str,
        chain_out: str,
        depositor: str,
        recipient: str,
        mode: BridgeMode = BridgeMode.PAY,
        amount_native: Optional[str] = None,
        post_bridge_data: Optional[PostBridgeData] = None,
        refund_address: Optional[str] = None,
    ) -> BridgeQuote:
        """Get a user swap quote (requires authentication)."""
        body: dict[str, Any] = {
            "tokenIn": token_in,
            "tokenOut": token_out,
            "amount": amount,
            "chainIn": chain_in,
            "chainOut": chain_out,
            "depositor": depositor,
            "recipient": recipient,
            "mode": mode.value,
        }
        if amount_native:
            body["amountNative"] = amount_native
        if post_bridge_data:
            body["postBridgeData"] = post_bridge_data.to_api_dict()
        if refund_address:
            body["refundAddress"] = refund_address

        data = self._client.post("/bridge/quote/bridge-swap/user", json=body)
        return BridgeQuote.model_validate(data)

    def commit_quote(self, quote_id: str) -> QuoteCommitment:
        """Commit a quote to start watching for the deposit."""
        data = self._client.post(f"/bridge/quote/commit/{quote_id}")
        return QuoteCommitment.model_validate(data)

    def get_status(self, bridge_id: str) -> BridgeStatus:
        """Get the status of a bridge by commitment/bridge ID."""
        data = self._client.get(f"/bridge/history/bridge/{bridge_id}")
        return BridgeStatus.model_validate(data)

    def get_status_by_deposit_hash(self, deposit_tx_hash: str) -> BridgeStatus:
        """Get the status of a bridge by deposit transaction hash."""
        data = self._client.get(f"/bridge/history/bridge/by-deposit-hash/{deposit_tx_hash}")
        return BridgeStatus.model_validate(data)

    def get_status_by_withdraw_hash(self, withdraw_tx_hash: str) -> BridgeStatus:
        """Get the status of a bridge by withdraw transaction hash."""
        data = self._client.get(f"/bridge/history/bridge/by-withdraw-hash/{withdraw_tx_hash}")
        return BridgeStatus.model_validate(data)

    def get_config(self) -> dict[str, ChainConfig]:
        """Get the bridge configuration."""
        data = self._client.get("/bridge/configs", require_auth=False)
        return {chain: ChainConfig.model_validate(config) for chain, config in data.items()}

    def get_swap_tokens_config(self) -> dict[str, list[SwapTokenConfig]]:
        """Get the swap tokens configuration."""
        data = self._client.get("/bridge/bridge-swap-token-configs", require_auth=False)
        return {
            chain: [SwapTokenConfig.model_validate(token) for token in tokens]
            for chain, tokens in data.items()
        }

    def get_swap_calldata(self, commitment_id: str) -> dict[str, Any]:
        """Get calldata for a swap."""
        return self._client.get(f"/bridge/swap/calldata/{commitment_id}")

    def get_user_history(
        self,
        page: int = 1,
        limit: int = 20,
        sort_by: str = "createdAt",
        sort_direction: str = "desc",
        chain_in: Optional[str] = None,
        chain_out: Optional[str] = None,
        state: Optional[str] = None,
    ) -> BridgeHistoryResponse:
        """Get the user's bridge history."""
        params: dict[str, Any] = {
            "page": str(page),
            "limit": str(limit),
            "sortBy": sort_by,
            "sortDirection": sort_direction,
        }
        if chain_in:
            params["chainIn"] = chain_in
        if chain_out:
            params["chainOut"] = chain_out
        if state:
            params["state"] = state

        data = self._client.get("/bridge/history/user", params=params)
        return BridgeHistoryResponse(
            items=[BridgeHistoryEntry.model_validate(item) for item in data.get("items", [])],
            total=data.get("total", 0),
            page=page,
            limit=limit,
        )

    def cancel_bridge(self, bridge_id: str) -> BridgeStatus:
        """Cancel a pending bridge."""
        data = self._client.patch(
            f"/bridge/history/bridge/{bridge_id}",
            json={"state": "CANCELLED"},
        )
        return BridgeStatus.model_validate(data)


class AsyncBridgeAPI:
    """Asynchronous Bridge API client."""

    def __init__(self, client: AsyncRhinoAPIClient):
        self._client = client

    async def get_public_quote(
        self,
        token: str,
        amount: str,
        chain_in: str,
        chain_out: str,
        mode: BridgeMode = BridgeMode.PAY,
    ) -> BridgeQuote:
        """Get a public bridge quote (no authentication required)."""
        data = await self._client.get(
            "/bridge/quote/public",
            params={
                "token": token,
                "amount": amount,
                "chainIn": chain_in,
                "chainOut": chain_out,
                "mode": mode.value,
            },
            require_auth=False,
        )
        return BridgeQuote.model_validate(data)

    async def get_swap_public_quote(
        self,
        token_in: str,
        token_out: str,
        amount: str,
        chain_in: str,
        chain_out: str,
        mode: BridgeMode = BridgeMode.PAY,
    ) -> BridgeQuote:
        """Get a public swap quote (no authentication required)."""
        data = await self._client.get(
            "/bridge/quote/bridge-swap/public",
            params={
                "tokenIn": token_in,
                "tokenOut": token_out,
                "amount": amount,
                "chainIn": chain_in,
                "chainOut": chain_out,
                "mode": mode.value,
            },
            require_auth=False,
        )
        return BridgeQuote.model_validate(data)

    async def get_user_quote(
        self,
        token: str,
        amount: str,
        chain_in: str,
        chain_out: str,
        depositor: str,
        recipient: str,
        mode: BridgeMode = BridgeMode.PAY,
        amount_native: Optional[str] = None,
        post_bridge_data: Optional[PostBridgeData] = None,
    ) -> BridgeQuote:
        """Get a user bridge quote (requires authentication)."""
        body: dict[str, Any] = {
            "token": token,
            "amount": amount,
            "chainIn": chain_in,
            "chainOut": chain_out,
            "depositor": depositor,
            "recipient": recipient,
            "mode": mode.value,
        }
        if amount_native:
            body["amountNative"] = amount_native
        if post_bridge_data:
            body["postBridgeData"] = post_bridge_data.to_api_dict()

        data = await self._client.post("/bridge/quote/user", json=body)
        return BridgeQuote.model_validate(data)

    async def get_swap_user_quote(
        self,
        token_in: str,
        token_out: str,
        amount: str,
        chain_in: str,
        chain_out: str,
        depositor: str,
        recipient: str,
        mode: BridgeMode = BridgeMode.PAY,
        amount_native: Optional[str] = None,
        post_bridge_data: Optional[PostBridgeData] = None,
        refund_address: Optional[str] = None,
    ) -> BridgeQuote:
        """Get a user swap quote (requires authentication)."""
        body: dict[str, Any] = {
            "tokenIn": token_in,
            "tokenOut": token_out,
            "amount": amount,
            "chainIn": chain_in,
            "chainOut": chain_out,
            "depositor": depositor,
            "recipient": recipient,
            "mode": mode.value,
        }
        if amount_native:
            body["amountNative"] = amount_native
        if post_bridge_data:
            body["postBridgeData"] = post_bridge_data.to_api_dict()
        if refund_address:
            body["refundAddress"] = refund_address

        data = await self._client.post("/bridge/quote/bridge-swap/user", json=body)
        return BridgeQuote.model_validate(data)

    async def commit_quote(self, quote_id: str) -> QuoteCommitment:
        """Commit a quote to start watching for the deposit."""
        data = await self._client.post(f"/bridge/quote/commit/{quote_id}")
        return QuoteCommitment.model_validate(data)

    async def get_status(self, bridge_id: str) -> BridgeStatus:
        """Get the status of a bridge by commitment/bridge ID."""
        data = await self._client.get(f"/bridge/history/bridge/{bridge_id}")
        return BridgeStatus.model_validate(data)

    async def get_status_by_deposit_hash(self, deposit_tx_hash: str) -> BridgeStatus:
        """Get the status of a bridge by deposit transaction hash."""
        data = await self._client.get(
            f"/bridge/history/bridge/by-deposit-hash/{deposit_tx_hash}"
        )
        return BridgeStatus.model_validate(data)

    async def get_status_by_withdraw_hash(self, withdraw_tx_hash: str) -> BridgeStatus:
        """Get the status of a bridge by withdraw transaction hash."""
        data = await self._client.get(
            f"/bridge/history/bridge/by-withdraw-hash/{withdraw_tx_hash}"
        )
        return BridgeStatus.model_validate(data)

    async def get_config(self) -> dict[str, ChainConfig]:
        """Get the bridge configuration."""
        data = await self._client.get("/bridge/configs", require_auth=False)
        return {chain: ChainConfig.model_validate(config) for chain, config in data.items()}

    async def get_swap_tokens_config(self) -> dict[str, list[SwapTokenConfig]]:
        """Get the swap tokens configuration."""
        data = await self._client.get("/bridge/bridge-swap-token-configs", require_auth=False)
        return {
            chain: [SwapTokenConfig.model_validate(token) for token in tokens]
            for chain, tokens in data.items()
        }

    async def get_swap_calldata(self, commitment_id: str) -> dict[str, Any]:
        """Get calldata for a swap."""
        return await self._client.get(f"/bridge/swap/calldata/{commitment_id}")

    async def get_user_history(
        self,
        page: int = 1,
        limit: int = 20,
        sort_by: str = "createdAt",
        sort_direction: str = "desc",
        chain_in: Optional[str] = None,
        chain_out: Optional[str] = None,
        state: Optional[str] = None,
    ) -> BridgeHistoryResponse:
        """Get the user's bridge history."""
        params: dict[str, Any] = {
            "page": str(page),
            "limit": str(limit),
            "sortBy": sort_by,
            "sortDirection": sort_direction,
        }
        if chain_in:
            params["chainIn"] = chain_in
        if chain_out:
            params["chainOut"] = chain_out
        if state:
            params["state"] = state

        data = await self._client.get("/bridge/history/user", params=params)
        return BridgeHistoryResponse(
            items=[BridgeHistoryEntry.model_validate(item) for item in data.get("items", [])],
            total=data.get("total", 0),
            page=page,
            limit=limit,
        )

    async def cancel_bridge(self, bridge_id: str) -> BridgeStatus:
        """Cancel a pending bridge."""
        data = await self._client.patch(
            f"/bridge/history/bridge/{bridge_id}",
            json={"state": "CANCELLED"},
        )
        return BridgeStatus.model_validate(data)
