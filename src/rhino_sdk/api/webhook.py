"""
Webhook API for the Rhino SDK.
"""

import hashlib
import json
from typing import Any

import httpx

from rhino_sdk.constants import DEFAULT_API_URL


class WebhookAPI:
    """Synchronous Webhook API client."""

    def __init__(self, base_url: str = DEFAULT_API_URL):
        self._base_url = f"{base_url.rstrip('/')}/webhook"
        self._client = httpx.Client()
        self._public_key: str | None = None

    def _get_public_key(self) -> str:
        """Fetch and cache the Rhino public key."""
        if self._public_key:
            return self._public_key

        response = self._client.get(f"{self._base_url}/public-key")
        response.raise_for_status()
        # Response is base64 encoded public key
        import base64

        self._public_key = base64.b64decode(response.json()).decode()
        return self._public_key

    def verify_signature(
        self,
        webhook_event: dict[str, Any],
        signature: str,
    ) -> bool:
        """
        Verify the signature of a webhook event.

        Args:
            webhook_event: The webhook event payload
            signature: The signature from the X-Rhino-Signature header

        Returns:
            True if the signature is valid, False otherwise
        """
        try:
            from cryptography.hazmat.primitives import hashes, serialization
            from cryptography.hazmat.primitives.asymmetric import padding

            public_key_pem = self._get_public_key()
            public_key = serialization.load_pem_public_key(public_key_pem.encode())

            # Hash the message
            message_json = json.dumps(webhook_event, separators=(",", ":"), sort_keys=True)
            message_hash = hashlib.sha256(message_json.encode()).hexdigest()

            # Verify signature
            signature_bytes = bytes.fromhex(signature)
            public_key.verify(  # type: ignore
                signature_bytes,
                message_hash.encode(),
                padding.PKCS1v15(),
                hashes.SHA256(),
            )
            return True
        except Exception:
            return False


class AsyncWebhookAPI:
    """Asynchronous Webhook API client."""

    def __init__(self, base_url: str = DEFAULT_API_URL):
        self._base_url = f"{base_url.rstrip('/')}/webhook"
        self._client = httpx.AsyncClient()
        self._public_key: str | None = None

    async def _get_public_key(self) -> str:
        """Fetch and cache the Rhino public key."""
        if self._public_key:
            return self._public_key

        response = await self._client.get(f"{self._base_url}/public-key")
        response.raise_for_status()
        import base64

        self._public_key = base64.b64decode(response.json()).decode()
        return self._public_key

    async def verify_signature(
        self,
        webhook_event: dict[str, Any],
        signature: str,
    ) -> bool:
        """
        Verify the signature of a webhook event.

        Args:
            webhook_event: The webhook event payload
            signature: The signature from the X-Rhino-Signature header

        Returns:
            True if the signature is valid, False otherwise
        """
        try:
            from cryptography.hazmat.primitives import hashes, serialization
            from cryptography.hazmat.primitives.asymmetric import padding

            public_key_pem = await self._get_public_key()
            public_key = serialization.load_pem_public_key(public_key_pem.encode())

            # Hash the message
            message_json = json.dumps(webhook_event, separators=(",", ":"), sort_keys=True)
            message_hash = hashlib.sha256(message_json.encode()).hexdigest()

            # Verify signature
            signature_bytes = bytes.fromhex(signature)
            public_key.verify(  # type: ignore
                signature_bytes,
                message_hash.encode(),
                padding.PKCS1v15(),
                hashes.SHA256(),
            )
            return True
        except Exception:
            return False
