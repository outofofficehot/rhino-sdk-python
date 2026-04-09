"""
Tests for address validation.
"""

import pytest

from rhino_sdk.utils.address import (
    is_valid_address,
    is_valid_evm_address,
    is_valid_solana_address,
    is_valid_tron_address,
)


class TestEVMAddressValidation:
    def test_valid_address(self):
        assert is_valid_evm_address("0x1234567890123456789012345678901234567890")
        assert is_valid_evm_address("0xABCDEF1234567890abcdef1234567890ABCDEF12")

    def test_invalid_address_no_prefix(self):
        assert not is_valid_evm_address("1234567890123456789012345678901234567890")

    def test_invalid_address_wrong_length(self):
        assert not is_valid_evm_address("0x123456789012345678901234567890123456789")
        assert not is_valid_evm_address("0x12345678901234567890123456789012345678901")

    def test_invalid_address_non_hex(self):
        assert not is_valid_evm_address("0xGHIJKL7890123456789012345678901234567890")

    def test_empty_address(self):
        assert not is_valid_evm_address("")
        assert not is_valid_evm_address(None)  # type: ignore


class TestSolanaAddressValidation:
    def test_valid_address(self):
        # Example Solana address
        assert is_valid_solana_address("7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU")

    def test_invalid_address_wrong_chars(self):
        # Contains 0, O, I, l which are not in base58
        assert not is_valid_solana_address("0xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU")


class TestTronAddressValidation:
    def test_valid_address(self):
        assert is_valid_tron_address("TJYeasTPa6gpBZAiLxu1oXMNqNspdYLcqz")

    def test_invalid_address_wrong_prefix(self):
        assert not is_valid_tron_address("AJYeasTPa6gpBZAiLxu1oXMNqNspdYLcqz")


class TestGenericAddressValidation:
    def test_evm_chain_type(self):
        assert is_valid_address("EVM", "0x1234567890123456789012345678901234567890")
        assert not is_valid_address("EVM", "invalid")

    def test_solana_chain_type(self):
        assert is_valid_address("SOLANA", "7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU")

    def test_unknown_chain_type(self):
        # Unknown chain types should return True (assume valid)
        assert is_valid_address("UNKNOWN", "anything")
