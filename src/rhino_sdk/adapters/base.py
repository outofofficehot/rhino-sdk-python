"""
Base chain adapter interface.
"""

from abc import ABC, abstractmethod
from typing import Any, Callable, Optional

from rhino_sdk.types import TokenConfig


class ChainAdapter(ABC):
    """
    Abstract base class for chain adapters.

    Chain adapters handle chain-specific operations like:
    - Token approvals
    - Deposit transactions
    - Balance queries
    """

    @property
    @abstractmethod
    def network_id(self) -> int:
        """Get the network ID this adapter is connected to."""
        pass

    @abstractmethod
    def get_balance(self, address: str, token_config: TokenConfig) -> int:
        """
        Get the token balance for an address.

        Args:
            address: The wallet address
            token_config: The token configuration

        Returns:
            The balance in the token's smallest unit (wei, etc.)
        """
        pass

    @abstractmethod
    def get_approval_amount(
        self,
        deposit_amount: int,
        depositor: str,
        token_config: TokenConfig,
        is_atomic_swap: bool = False,
    ) -> Optional[dict[str, Any]]:
        """
        Check if token approval is needed and return the required amount.

        Args:
            deposit_amount: Amount to deposit in smallest unit
            depositor: The depositor's address
            token_config: The token configuration
            is_atomic_swap: Whether this is a same-chain atomic swap

        Returns:
            Dict with 'requiredAllowance' and 'currentAllowance' if approval needed, None otherwise
        """
        pass

    @abstractmethod
    def handle_token_approval(
        self,
        amount: int,
        token_config: TokenConfig,
        is_atomic_swap: bool = False,
        gas_options: Optional[dict[str, Any]] = None,
    ) -> str:
        """
        Approve token spending.

        Args:
            amount: Amount to approve in smallest unit
            token_config: The token configuration
            is_atomic_swap: Whether this is a same-chain atomic swap
            gas_options: Optional gas configuration

        Returns:
            The approval transaction hash
        """
        pass

    @abstractmethod
    def handle_deposit(
        self,
        deposit_amount: int,
        commitment_id: str,
        token_config: TokenConfig,
        on_deposit_tx_sent: Optional[Callable[[str], None]] = None,
        calldata: Optional[str] = None,
        gas_options: Optional[dict[str, Any]] = None,
    ) -> dict[str, str]:
        """
        Execute a deposit transaction.

        Args:
            deposit_amount: Amount to deposit in smallest unit
            commitment_id: The bridge commitment ID
            token_config: The token configuration
            on_deposit_tx_sent: Callback when the transaction is sent
            calldata: Optional calldata for the deposit
            gas_options: Optional gas configuration

        Returns:
            Dict with 'depositTxHash'
        """
        pass
