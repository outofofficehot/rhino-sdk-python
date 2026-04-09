"""
Address validation utilities.
"""

import re


def is_valid_evm_address(address: str) -> bool:
    """Check if an address is a valid EVM address."""
    if not address:
        return False
    return bool(re.match(r"^0x[a-fA-F0-9]{40}$", address))


def is_valid_solana_address(address: str) -> bool:
    """Check if an address is a valid Solana address."""
    if not address:
        return False
    # Solana addresses are base58 encoded, 32-44 characters
    return bool(re.match(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$", address))


def is_valid_starknet_address(address: str) -> bool:
    """Check if an address is a valid Starknet address."""
    if not address:
        return False
    # Starknet addresses are hex, 64 or 66 characters (with 0x prefix)
    return bool(re.match(r"^0x[a-fA-F0-9]{63,64}$", address))


def is_valid_ton_address(address: str) -> bool:
    """Check if an address is a valid TON address."""
    if not address:
        return False
    # TON addresses can be raw (hex) or user-friendly (base64)
    # User-friendly: 48 characters
    # Raw: 64 hex characters
    if re.match(r"^[a-fA-F0-9]{64}$", address):
        return True
    if re.match(r"^[A-Za-z0-9_-]{48}$", address):
        return True
    return False


def is_valid_tron_address(address: str) -> bool:
    """Check if an address is a valid TRON address."""
    if not address:
        return False
    # TRON addresses start with T and are 34 characters (base58)
    return bool(re.match(r"^T[a-zA-Z1-9]{33}$", address))


def is_valid_address(chain_type: str, address: str) -> bool:
    """
    Check if an address is valid for the given chain type.

    Args:
        chain_type: The type of chain (EVM, SOLANA, STARKNET, TON, TRON)
        address: The address to validate

    Returns:
        True if the address is valid, False otherwise
    """
    validators = {
        "EVM": is_valid_evm_address,
        "SOLANA": is_valid_solana_address,
        "STARKNET": is_valid_starknet_address,
        "TON": is_valid_ton_address,
        "TRON": is_valid_tron_address,
    }

    validator = validators.get(chain_type.upper())
    if not validator:
        # Unknown chain type - assume valid
        return True

    return validator(address)
