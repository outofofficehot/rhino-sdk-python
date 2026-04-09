"""
Block explorer URL utilities.
"""

from typing import Optional

from rhino_sdk.types import ChainConfig


def get_transaction_url(tx_hash: str, chain_config: ChainConfig) -> Optional[str]:
    """
    Get the block explorer URL for a transaction.

    Args:
        tx_hash: The transaction hash
        chain_config: The chain configuration

    Returns:
        The explorer URL or None if not available
    """
    if not chain_config.explorer_url:
        return None

    base_url = chain_config.explorer_url.rstrip("/")
    return f"{base_url}/tx/{tx_hash}"
