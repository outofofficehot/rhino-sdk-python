"""
Constants for the Rhino SDK.
"""

# API URLs
RHINO_API_URLS = {
    "mainnet": "https://api.rhino.fi",
}

DEFAULT_API_URL = RHINO_API_URLS["mainnet"]

# Timeouts
DEFAULT_TIMEOUT_SECONDS = 30
DEFAULT_BRIDGE_TIMEOUT_SECONDS = 600  # 10 minutes

# Supported chain types
CHAIN_TYPES = ["EVM", "SOLANA", "STARKNET", "TON", "TRON"]
