"""
Example: Using the async SDK.
"""

import asyncio
import os

from rhino_sdk import AsyncRhinoSDK


async def main():
    # Initialize the async SDK
    sdk = AsyncRhinoSDK(api_key=os.environ.get("RHINO_API_KEY"))

    try:
        # Fetch multiple things concurrently
        print("Fetching config and prices concurrently...")

        config_task = sdk.config.bridge()
        prices_task = sdk.usd_prices.get_all()

        config, prices = await asyncio.gather(config_task, prices_task)

        print(f"Chains: {list(config.keys())[:5]}...")
        print(f"Token prices: {list(prices.keys())[:5]}...")

        # Get a quote
        print("\nGetting quote...")
        quote = await sdk.bridge.get_public_quote(
            token="USDC",
            amount="100",
            chain_in="ETHEREUM",
            chain_out="BASE",
        )
        print(f"Quote: {quote.pay_amount} -> {quote.receive_amount}")

    finally:
        await sdk.close()


if __name__ == "__main__":
    asyncio.run(main())
