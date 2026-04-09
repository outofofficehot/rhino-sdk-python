# Rhino Python SDK

Python SDK for the [Rhino Stablecoin Activation Stack](https://rhino.fi).

## Installation

```bash
pip install rhino-sdk
```

For Solana support:
```bash
pip install rhino-sdk[solana]
```

For Tron support:
```bash
pip install rhino-sdk[tron]
```

## Quick Start

```python
from rhino_sdk import RhinoSDK

# Initialize the SDK
sdk = RhinoSDK(api_key="YOUR_API_KEY")

# Get bridge configuration
config = sdk.config.bridge()
print(f"Supported chains: {list(config.keys())}")

# Get a quote
quote = sdk.bridge.get_public_quote(
    token="USDC",
    amount="100",
    chain_in="ARBITRUM",
    chain_out="BASE",
    mode="pay",
)
print(f"Quote: {quote.pay_amount} -> {quote.receive_amount}")

# Create a Smart Deposit Address
sda = sdk.deposit_addresses.create(
    deposit_chains=["ETHEREUM", "ARBITRUM", "BASE"],
    destination_chain="BASE",
    destination_address="0x...",
)
print(f"Deposit to: {sda[0].deposit_address}")
```

## Async Support

All methods have async equivalents:

```python
import asyncio
from rhino_sdk import AsyncRhinoSDK

async def main():
    sdk = AsyncRhinoSDK(api_key="YOUR_API_KEY")
    
    config = await sdk.config.bridge()
    print(f"Supported chains: {list(config.keys())}")

asyncio.run(main())
```

## Features

### Bridge API

```python
# Get public quote (no auth required)
quote = sdk.bridge.get_public_quote(
    token="USDC",
    amount="100",
    chain_in="ETHEREUM",
    chain_out="BASE",
    mode="pay",
)

# Get user quote (requires auth)
quote = sdk.bridge.get_user_quote(
    token="USDC",
    amount="100",
    chain_in="ETHEREUM",
    chain_out="BASE",
    depositor="0x...",
    recipient="0x...",
    mode="pay",
)

# Commit and execute bridge
commitment = sdk.bridge.commit_quote(quote.quote_id)

# Check bridge status
status = sdk.bridge.get_status(commitment.commitment_id)
```

### Smart Deposit Addresses

```python
# Create SDA
sda = sdk.deposit_addresses.create(
    deposit_chains=["ETHEREUM", "ARBITRUM"],
    destination_chain="BASE",
    destination_address="0x...",
    token_out="USDC",  # Optional: convert to this token
)

# Create SDA on all supported EVM chains
sda = sdk.deposit_addresses.create_for_all_evm_chains(
    destination_chain="BASE",
    destination_address="0x...",
)

# Check SDA status
status = sdk.deposit_addresses.get_status(
    deposit_address="0x...",
    deposit_chain="ETHEREUM",
)

# Get SDA history
history = sdk.deposit_addresses.get_history(
    deposit_address="0x...",
    deposit_chain="ETHEREUM",
)

# Search your SDAs
results = sdk.deposit_addresses.search(
    destination_chain="BASE",
    address_note="user-123",
)
```

### Configuration

```python
# Get bridge config
bridge_config = sdk.config.bridge()

# Get swap tokens config
swap_tokens = sdk.config.swap_tokens()

# Get all config in one call
all_config = sdk.config.all()
```

### USD Prices

```python
# Get all token prices
prices = sdk.usd_prices.get_all()

# Get specific token price
usdc_price = sdk.usd_prices.get_token("USDC")
```

### Webhooks

```python
# Verify webhook signature
is_valid = sdk.webhook.verify_signature(
    webhook_event=event_data,
    signature=request.headers["X-Rhino-Signature"],
)
```

## Chain Adapters

For executing bridges, you'll need chain-specific adapters:

### EVM Chains

```python
from rhino_sdk.adapters.evm import EVMChainAdapter
from web3 import Web3

# Using private key
adapter = EVMChainAdapter.from_private_key(
    private_key="0x...",
    rpc_url="https://arb1.arbitrum.io/rpc",
)

# Using Web3 instance
w3 = Web3(Web3.HTTPProvider("https://arb1.arbitrum.io/rpc"))
adapter = EVMChainAdapter(web3=w3, account=w3.eth.account.from_key("0x..."))
```

### Executing a Bridge

```python
from rhino_sdk import RhinoSDK
from rhino_sdk.adapters.evm import EVMChainAdapter

sdk = RhinoSDK(api_key="YOUR_API_KEY")

# Get quote
quote = sdk.bridge.get_user_quote(
    token="USDC",
    amount="100",
    chain_in="ARBITRUM",
    chain_out="BASE",
    depositor="0x...",
    recipient="0x...",
    mode="pay",
)

# Execute bridge
adapter = EVMChainAdapter.from_private_key(
    private_key="0x...",
    rpc_url="https://arb1.arbitrum.io/rpc",
)

result = sdk.bridge.execute(
    quote=quote,
    chain_adapter=adapter,
    on_status_change=lambda status: print(f"Status: {status}"),
)

print(f"Bridge complete! Withdraw tx: {result.withdraw_tx_hash}")
```

## Error Handling

```python
from rhino_sdk.exceptions import (
    RhinoAPIError,
    QuoteExpiredError,
    InsufficientBalanceError,
    InvalidAddressError,
)

try:
    quote = sdk.bridge.get_user_quote(...)
except QuoteExpiredError:
    print("Quote expired, please request a new one")
except InsufficientBalanceError as e:
    print(f"Insufficient balance: {e.required} {e.token}, have {e.available}")
except RhinoAPIError as e:
    print(f"API error: {e.message} (code: {e.code})")
```

## Environment Variables

You can configure the SDK using environment variables:

```bash
RHINO_API_KEY=your_api_key
RHINO_API_URL=https://api.rhino.fi  # Optional, defaults to mainnet
```

```python
from rhino_sdk import RhinoSDK

# Will use RHINO_API_KEY from environment
sdk = RhinoSDK()
```

## License

MIT
