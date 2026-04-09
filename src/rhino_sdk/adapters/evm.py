"""
EVM chain adapter for the Rhino SDK.
"""

from typing import Any, Callable, Optional

from web3 import Web3
from web3.contract import Contract
from web3.types import TxReceipt

from rhino_sdk.adapters.base import ChainAdapter
from rhino_sdk.exceptions import DepositError, TokenApprovalError
from rhino_sdk.types import TokenConfig

# Standard ERC20 ABI for approve and allowance
ERC20_ABI = [
    {
        "constant": True,
        "inputs": [
            {"name": "_owner", "type": "address"},
            {"name": "_spender", "type": "address"},
        ],
        "name": "allowance",
        "outputs": [{"name": "", "type": "uint256"}],
        "type": "function",
    },
    {
        "constant": False,
        "inputs": [
            {"name": "_spender", "type": "address"},
            {"name": "_value", "type": "uint256"},
        ],
        "name": "approve",
        "outputs": [{"name": "", "type": "bool"}],
        "type": "function",
    },
    {
        "constant": True,
        "inputs": [{"name": "_owner", "type": "address"}],
        "name": "balanceOf",
        "outputs": [{"name": "balance", "type": "uint256"}],
        "type": "function",
    },
]

# DVF Bridge Contract ABI (deposit function)
BRIDGE_ABI = [
    {
        "inputs": [
            {"name": "token", "type": "address"},
            {"name": "amount", "type": "uint256"},
            {"name": "commitmentId", "type": "bytes32"},
        ],
        "name": "deposit",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function",
    },
]


class EVMChainAdapter(ChainAdapter):
    """
    Chain adapter for EVM-compatible chains.

    Supports Ethereum, Arbitrum, Base, Polygon, Optimism, BSC, etc.
    """

    def __init__(
        self,
        web3: Web3,
        account: Any,  # LocalAccount from web3
        bridge_contract_address: Optional[str] = None,
    ):
        """
        Initialize the EVM chain adapter.

        Args:
            web3: Web3 instance connected to the chain
            account: The account to use for transactions
            bridge_contract_address: Address of the bridge contract (optional, can be set later)
        """
        self._web3 = web3
        self._account = account
        self._bridge_contract_address = bridge_contract_address

    @classmethod
    def from_private_key(
        cls,
        private_key: str,
        rpc_url: str,
        bridge_contract_address: Optional[str] = None,
    ) -> "EVMChainAdapter":
        """
        Create an adapter from a private key.

        Args:
            private_key: The private key (with or without 0x prefix)
            rpc_url: RPC URL for the chain
            bridge_contract_address: Address of the bridge contract
        """
        web3 = Web3(Web3.HTTPProvider(rpc_url))
        account = web3.eth.account.from_key(private_key)
        return cls(web3, account, bridge_contract_address)

    @property
    def network_id(self) -> int:
        """Get the network ID."""
        return self._web3.eth.chain_id

    @property
    def address(self) -> str:
        """Get the account address."""
        return self._account.address

    def _get_token_contract(self, token_config: TokenConfig) -> Contract:
        """Get a contract instance for a token."""
        return self._web3.eth.contract(
            address=Web3.to_checksum_address(token_config.address),
            abi=ERC20_ABI,
        )

    def _get_bridge_contract(self, address: Optional[str] = None) -> Contract:
        """Get the bridge contract instance."""
        contract_address = address or self._bridge_contract_address
        if not contract_address:
            raise ValueError("Bridge contract address not set")
        return self._web3.eth.contract(
            address=Web3.to_checksum_address(contract_address),
            abi=BRIDGE_ABI,
        )

    def get_balance(self, address: str, token_config: TokenConfig) -> int:
        """Get the token balance for an address."""
        contract = self._get_token_contract(token_config)
        return contract.functions.balanceOf(Web3.to_checksum_address(address)).call()

    def get_allowance(
        self,
        owner: str,
        spender: str,
        token_config: TokenConfig,
    ) -> int:
        """Get the current allowance for a spender."""
        contract = self._get_token_contract(token_config)
        return contract.functions.allowance(
            Web3.to_checksum_address(owner),
            Web3.to_checksum_address(spender),
        ).call()

    def get_approval_amount(
        self,
        deposit_amount: int,
        depositor: str,
        token_config: TokenConfig,
        is_atomic_swap: bool = False,
    ) -> Optional[dict[str, Any]]:
        """Check if token approval is needed."""
        if not self._bridge_contract_address:
            return None

        spender = self._bridge_contract_address
        current_allowance = self.get_allowance(depositor, spender, token_config)

        if current_allowance >= deposit_amount:
            return None

        return {
            "requiredAllowance": deposit_amount,
            "currentAllowance": current_allowance,
        }

    def handle_token_approval(
        self,
        amount: int,
        token_config: TokenConfig,
        is_atomic_swap: bool = False,
        gas_options: Optional[dict[str, Any]] = None,
    ) -> str:
        """Approve token spending."""
        if not self._bridge_contract_address:
            raise TokenApprovalError("Bridge contract address not set")

        contract = self._get_token_contract(token_config)

        # Build approval transaction
        tx = contract.functions.approve(
            Web3.to_checksum_address(self._bridge_contract_address),
            amount,
        ).build_transaction(
            {
                "from": self._account.address,
                "nonce": self._web3.eth.get_transaction_count(self._account.address),
                **(gas_options or {}),
            }
        )

        # Sign and send
        signed_tx = self._account.sign_transaction(tx)
        tx_hash = self._web3.eth.send_raw_transaction(signed_tx.raw_transaction)

        # Wait for confirmation
        receipt: TxReceipt = self._web3.eth.wait_for_transaction_receipt(tx_hash)

        if receipt["status"] != 1:
            raise TokenApprovalError(f"Approval transaction failed: {tx_hash.hex()}")

        return tx_hash.hex()

    def handle_deposit(
        self,
        deposit_amount: int,
        commitment_id: str,
        token_config: TokenConfig,
        on_deposit_tx_sent: Optional[Callable[[str], None]] = None,
        calldata: Optional[str] = None,
        gas_options: Optional[dict[str, Any]] = None,
    ) -> dict[str, str]:
        """Execute a deposit transaction."""
        if not self._bridge_contract_address:
            raise DepositError("Bridge contract address not set")

        contract = self._get_bridge_contract()

        # Convert commitment_id to bytes32
        if commitment_id.startswith("0x"):
            commitment_bytes = bytes.fromhex(commitment_id[2:])
        else:
            commitment_bytes = bytes.fromhex(commitment_id)

        # Ensure it's 32 bytes
        commitment_bytes = commitment_bytes.ljust(32, b"\x00")

        # Build deposit transaction
        tx = contract.functions.deposit(
            Web3.to_checksum_address(token_config.address),
            deposit_amount,
            commitment_bytes,
        ).build_transaction(
            {
                "from": self._account.address,
                "nonce": self._web3.eth.get_transaction_count(self._account.address),
                **(gas_options or {}),
            }
        )

        # Sign and send
        signed_tx = self._account.sign_transaction(tx)
        tx_hash = self._web3.eth.send_raw_transaction(signed_tx.raw_transaction)
        tx_hash_hex = tx_hash.hex()

        # Call callback if provided
        if on_deposit_tx_sent:
            on_deposit_tx_sent(tx_hash_hex)

        # Wait for confirmation
        receipt: TxReceipt = self._web3.eth.wait_for_transaction_receipt(tx_hash)

        if receipt["status"] != 1:
            raise DepositError(f"Deposit transaction failed: {tx_hash_hex}")

        return {"depositTxHash": tx_hash_hex}
