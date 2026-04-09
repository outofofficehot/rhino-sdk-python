"""
Tests for type definitions.
"""

from datetime import datetime
from decimal import Decimal

import pytest

from rhino_sdk.types import (
    BridgeMode,
    BridgeQuote,
    BridgeState,
    ChainConfig,
    ChainType,
    DepositAddress,
    PostBridgeData,
    QuoteFees,
    TokenConfig,
)


class TestBridgeQuote:
    def test_parse_from_api_response(self):
        data = {
            "quoteId": "quote-123",
            "payAmount": "100.5",
            "receiveAmount": "99.5",
            "fees": {
                "feeAmount": "0.5",
                "feeUsd": 0.5,
                "gasFee": "0.5",
                "gasFeeUsd": 0.5,
            },
            "expiresAt": "2024-01-01T12:00:00Z",
            "chainIn": "ETHEREUM",
            "chainOut": "BASE",
            "mode": "pay",
        }

        quote = BridgeQuote.model_validate(data)

        assert quote.quote_id == "quote-123"
        assert quote.pay_amount == "100.5"
        assert quote.receive_amount == "99.5"
        assert quote.chain_in == "ETHEREUM"
        assert quote.chain_out == "BASE"
        assert quote.mode == BridgeMode.PAY


class TestChainConfig:
    def test_parse_from_api_response(self):
        data = {
            "name": "Ethereum",
            "type": "EVM",
            "networkId": 1,
            "status": "enabled",
            "enabledDepositAddress": True,
            "tokens": {
                "USDC": {
                    "symbol": "USDC",
                    "address": "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48",
                    "decimals": 6,
                }
            },
        }

        config = ChainConfig.model_validate(data)

        assert config.name == "Ethereum"
        assert config.type == ChainType.EVM
        assert config.network_id == 1
        assert config.enabled_deposit_address is True
        assert "USDC" in config.tokens


class TestDepositAddress:
    def test_parse_from_api_response(self):
        data = {
            "depositAddress": "0x123...",
            "depositChain": "ETHEREUM",
            "destinationChain": "BASE",
            "destinationAddress": "0x456...",
            "supportedTokens": [
                {
                    "symbol": "USDC",
                    "address": "0x...",
                    "minDepositLimitUsd": 10,
                    "maxDepositLimitUsd": 100000,
                }
            ],
            "isActive": True,
        }

        sda = DepositAddress.model_validate(data)

        assert sda.deposit_address == "0x123..."
        assert sda.deposit_chain == "ETHEREUM"
        assert sda.destination_chain == "BASE"
        assert sda.is_active is True
        assert len(sda.supported_tokens) == 1


class TestPostBridgeData:
    def test_to_api_dict(self):
        pbd = PostBridgeData(tag="MorphoVault", extra_params={"userId": "123"})

        result = pbd.to_api_dict()

        assert result == {"_tag": "MorphoVault", "userId": "123"}

    def test_from_api_format(self):
        data = {"_tag": "MorphoVault", "userId": "123"}

        pbd = PostBridgeData(tag=data["_tag"], extra_params={"userId": data["userId"]})

        assert pbd.tag == "MorphoVault"
        assert pbd.extra_params == {"userId": "123"}
