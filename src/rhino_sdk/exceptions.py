"""
Exceptions for the Rhino SDK.
"""

from typing import Any, Optional


class RhinoError(Exception):
    """Base exception for all Rhino SDK errors."""

    def __init__(self, message: str, details: Optional[dict[str, Any]] = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class RhinoAPIError(RhinoError):
    """Error returned from the Rhino API."""

    def __init__(
        self,
        message: str,
        status_code: Optional[int] = None,
        code: Optional[str] = None,
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(message, details)
        self.status_code = status_code
        self.code = code


class NetworkError(RhinoError):
    """Network-level error (connection failed, timeout, etc.)."""

    pass


class QuoteExpiredError(RhinoAPIError):
    """Quote has expired and can no longer be committed."""

    def __init__(self, quote_id: str):
        super().__init__(
            message=f"Quote {quote_id} has expired",
            code="QUOTE_EXPIRED",
        )
        self.quote_id = quote_id


class InsufficientBalanceError(RhinoError):
    """Insufficient token balance to execute the bridge."""

    def __init__(self, token: str, required: str, available: str):
        super().__init__(
            message=f"Insufficient {token} balance: required {required}, available {available}",
            details={"token": token, "required": required, "available": available},
        )
        self.token = token
        self.required = required
        self.available = available


class InvalidAddressError(RhinoError):
    """Invalid address format for the given chain type."""

    def __init__(self, address: str, chain_type: str, field: str = "address"):
        super().__init__(
            message=f"Invalid {chain_type} address for {field}: {address}",
            details={"address": address, "chain_type": chain_type, "field": field},
        )
        self.address = address
        self.chain_type = chain_type
        self.field = field


class ChainAdapterError(RhinoError):
    """Error from a chain adapter."""

    pass


class TokenApprovalError(ChainAdapterError):
    """Error during token approval."""

    pass


class DepositError(ChainAdapterError):
    """Error during deposit transaction."""

    pass
