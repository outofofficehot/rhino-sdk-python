"""
Quickstart example for the Rhino Python SDK.
"""

import os
from rhino_sdk import RhinoSDK


def main():
    # Initialize the SDK
    # Will use RHINO_API_KEY environment variable if not provided
    sdk = RhinoSDK(api_key=os.environ.get("RHINO_API_KEY"))

    # Get bridge configuration
    print("Fetching bridge configuration...")
    config = sdk.config.bridge()
    print(f"Supported chains: {list(config.keys())[:5]}...")  # Show first 5

    # Get a public quote (no auth required)
    print("\nGetting a quote for 100 USDC from Arbitrum to Base...")
    quote = sdk.bridge.get_public_quote(
        token="USDC",
        amount="100",
        chain_in="ARBITRUM",
        chain_out="BASE",
    )
    print(f"Pay: {quote.pay_amount} USDC")
    print(f"Receive: {quote.receive_amount} USDC")
    print(f"Fee: ${quote.fees.fee_usd}")

    # Get USD prices
    print("\nFetching USD prices...")
    usdc_price = sdk.usd_prices.get_token("USDC")
    if usdc_price:
        print(f"USDC price: ${usdc_price.price}")

    # Close the SDK
    sdk.close()


if __name__ == "__main__":
    main()
