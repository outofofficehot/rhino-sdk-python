"""
Example: Creating Smart Deposit Addresses.
"""

import os
from rhino_sdk import RhinoSDK


def main():
    # Initialize the SDK with API key
    api_key = os.environ.get("RHINO_API_KEY")
    if not api_key:
        print("Please set RHINO_API_KEY environment variable")
        return

    sdk = RhinoSDK(api_key=api_key)

    # Get supported chains for SDAs
    print("Chains supporting Smart Deposit Addresses:")
    supported_chains = sdk.deposit_addresses.get_supported_chains()
    print(f"  {supported_chains}")

    # Create an SDA on multiple chains
    print("\nCreating SDA for Ethereum, Arbitrum, and Base -> Base...")
    sda_list = sdk.deposit_addresses.create(
        deposit_chains=["ETHEREUM", "ARBITRUM", "BASE"],
        destination_chain="BASE",
        destination_address="0x742d35Cc6634C0532925a3b844Bc9e7595f2bD2b",  # Example address
        token_out="USDC",  # Convert all deposits to USDC
        address_note="user-123",  # Optional: track which user this is for
    )

    for sda in sda_list:
        print(f"\n  Chain: {sda.deposit_chain}")
        print(f"  Deposit Address: {sda.deposit_address}")
        print(f"  Supported Tokens: {[t.symbol for t in sda.supported_tokens]}")
        print(f"  Active: {sda.is_active}")

    # Create SDAs on ALL supported EVM chains at once
    print("\n\nCreating SDA on all EVM chains...")
    all_evm_sda = sdk.deposit_addresses.create_for_all_evm_chains(
        destination_chain="BASE",
        destination_address="0x742d35Cc6634C0532925a3b844Bc9e7595f2bD2b",
    )
    print(f"Created SDAs on {len(all_evm_sda)} chains")

    sdk.close()


if __name__ == "__main__":
    main()
