"""
Type definitions for the Rhino SDK.
"""

from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class BridgeMode(str, Enum):
    """Bridge mode - pay a specific amount or receive a specific amount."""

    PAY = "pay"
    RECEIVE = "receive"


class BridgeState(str, Enum):
    """State of a bridge transaction."""

    PENDING = "PENDING"
    DEPOSITED = "DEPOSITED"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"
    REFUNDED = "REFUNDED"


class ChainType(str, Enum):
    """Supported chain types."""

    EVM = "EVM"
    SOLANA = "SOLANA"
    STARKNET = "STARKNET"
    TON = "TON"
    TRON = "TRON"


# ============================================
# Configuration Types
# ============================================


class TokenConfig(BaseModel):
    """Configuration for a token on a specific chain."""

    symbol: str
    address: str
    decimals: int
    min_deposit_usd: Optional[Decimal] = Field(None, alias="minDepositUsd")
    max_deposit_usd: Optional[Decimal] = Field(None, alias="maxDepositUsd")

    class Config:
        populate_by_name = True


class ChainConfig(BaseModel):
    """Configuration for a supported chain."""

    name: str
    type: ChainType
    network_id: int = Field(alias="networkId")
    status: str
    enabled_deposit_address: bool = Field(alias="enabledDepositAddress")
    tokens: dict[str, TokenConfig]
    bridge_contract: Optional[str] = Field(None, alias="bridgeContract")
    explorer_url: Optional[str] = Field(None, alias="explorerUrl")

    class Config:
        populate_by_name = True


class SwapTokenConfig(BaseModel):
    """Configuration for a swap token."""

    symbol: str
    address: str
    decimals: int


# ============================================
# Quote Types
# ============================================


class QuoteFees(BaseModel):
    """Fees breakdown for a quote."""

    fee_amount: str = Field(alias="feeAmount")
    fee_usd: Decimal = Field(alias="feeUsd")
    gas_fee: str = Field(alias="gasFee")
    gas_fee_usd: Decimal = Field(alias="gasFeeUsd")

    class Config:
        populate_by_name = True


class BridgeQuote(BaseModel):
    """A bridge quote from the Rhino API."""

    quote_id: str = Field(alias="quoteId")
    pay_amount: str = Field(alias="payAmount")
    receive_amount: str = Field(alias="receiveAmount")
    fees: QuoteFees
    expires_at: datetime = Field(alias="expiresAt")
    token: Optional[str] = None
    token_in: Optional[str] = Field(None, alias="tokenIn")
    token_out: Optional[str] = Field(None, alias="tokenOut")
    chain_in: str = Field(alias="chainIn")
    chain_out: str = Field(alias="chainOut")
    mode: BridgeMode
    is_atomic_swap: bool = Field(False, alias="isAtomicSwap")

    class Config:
        populate_by_name = True


class QuoteCommitment(BaseModel):
    """Result of committing a quote."""

    commitment_id: str = Field(alias="commitmentId")
    quote_id: str = Field(alias="quoteId")

    class Config:
        populate_by_name = True


# ============================================
# Bridge Status Types
# ============================================


class BridgeStatus(BaseModel):
    """Status of a bridge transaction."""

    bridge_id: str = Field(alias="bridgeId")
    state: BridgeState
    chain_in: str = Field(alias="chainIn")
    chain_out: str = Field(alias="chainOut")
    token_in: Optional[str] = Field(None, alias="tokenIn")
    token_out: Optional[str] = Field(None, alias="tokenOut")
    pay_amount: str = Field(alias="payAmount")
    receive_amount: Optional[str] = Field(None, alias="receiveAmount")
    depositor: str
    recipient: str
    deposit_tx_hash: Optional[str] = Field(None, alias="depositTxHash")
    withdraw_tx_hash: Optional[str] = Field(None, alias="withdrawTxHash")
    created_at: datetime = Field(alias="createdAt")
    updated_at: datetime = Field(alias="updatedAt")

    class Config:
        populate_by_name = True


# ============================================
# Deposit Address Types
# ============================================


class SupportedToken(BaseModel):
    """A token supported for deposit."""

    symbol: str
    address: str
    min_deposit_limit_usd: Decimal = Field(alias="minDepositLimitUsd")
    max_deposit_limit_usd: Decimal = Field(alias="maxDepositLimitUsd")

    class Config:
        populate_by_name = True


class DepositAddress(BaseModel):
    """A Smart Deposit Address."""

    deposit_address: str = Field(alias="depositAddress")
    deposit_chain: str = Field(alias="depositChain")
    destination_chain: str = Field(alias="destinationChain")
    destination_address: Optional[str] = Field(None, alias="destinationAddress")
    supported_tokens: list[SupportedToken] = Field(alias="supportedTokens")
    is_active: bool = Field(alias="isActive")
    token_out: Optional[str] = Field(None, alias="tokenOut")
    address_note: Optional[str] = Field(None, alias="addressNote")

    class Config:
        populate_by_name = True


class DepositAddressStatus(BaseModel):
    """Status of a Smart Deposit Address."""

    deposit_address: str = Field(alias="depositAddress")
    deposit_chain: str = Field(alias="depositChain")
    destination_chain: str = Field(alias="destinationChain")
    is_active: bool = Field(alias="isActive")
    supported_tokens: list[SupportedToken] = Field(alias="supportedTokens")
    last_activity: Optional[datetime] = Field(None, alias="lastActivity")

    class Config:
        populate_by_name = True


class DepositAddressHistoryEntry(BaseModel):
    """A single entry in deposit address history."""

    bridge_id: str = Field(alias="bridgeId")
    state: BridgeState
    token_in: str = Field(alias="tokenIn")
    token_out: str = Field(alias="tokenOut")
    amount_in: str = Field(alias="amountIn")
    amount_out: Optional[str] = Field(None, alias="amountOut")
    deposit_tx_hash: str = Field(alias="depositTxHash")
    withdraw_tx_hash: Optional[str] = Field(None, alias="withdrawTxHash")
    created_at: datetime = Field(alias="createdAt")

    class Config:
        populate_by_name = True


# ============================================
# Price Types
# ============================================


class UsdPrice(BaseModel):
    """USD price for a token."""

    token: str
    price: Decimal
    timestamp: datetime


# ============================================
# Bridge History Types
# ============================================


class BridgeHistoryEntry(BaseModel):
    """A single entry in bridge history."""

    bridge_id: str = Field(alias="bridgeId")
    state: BridgeState
    chain_in: str = Field(alias="chainIn")
    chain_out: str = Field(alias="chainOut")
    token_in: str = Field(alias="tokenIn")
    token_out: str = Field(alias="tokenOut")
    pay_amount: str = Field(alias="payAmount")
    receive_amount: Optional[str] = Field(None, alias="receiveAmount")
    depositor: str
    recipient: str
    created_at: datetime = Field(alias="createdAt")

    class Config:
        populate_by_name = True


class BridgeHistoryResponse(BaseModel):
    """Paginated bridge history response."""

    items: list[BridgeHistoryEntry]
    total: int
    page: int
    limit: int


# ============================================
# Webhook Types
# ============================================


class WebhookEvent(BaseModel):
    """A webhook event from Rhino."""

    event_id: str = Field(alias="eventId")
    event_type: str = Field(alias="eventType")
    timestamp: datetime = Field(alias="ts")
    data: dict[str, Any]

    class Config:
        populate_by_name = True


# ============================================
# Post Bridge Data Types
# ============================================


class PostBridgeData(BaseModel):
    """Post-bridge action configuration."""

    tag: str = Field(alias="_tag")
    extra_params: dict[str, Any] = Field(default_factory=dict)

    class Config:
        populate_by_name = True

    def to_api_dict(self) -> dict[str, Any]:
        """Convert to API format."""
        result: dict[str, Any] = {"_tag": self.tag}
        result.update(self.extra_params)
        return result
