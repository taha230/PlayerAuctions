"""Encrypted credential vault boundary (`Fernet` / Windows DPAPI).

TODO(P1-1): Implement envelope encryption/decryption using `PA_VAULT_KEY` or DPAPI/keyring,
key version tagging, and audit logging on reveal.
"""

from __future__ import annotations


class SecretVault:
    """Encrypts and decrypts account passwords and 2FA/Gauth secrets."""

    def encrypt(self, plaintext: str) -> bytes:
        """Encrypt a secret string into ciphertext bytes for `account_secrets`."""
        _ = plaintext
        raise NotImplementedError("TODO(P1-1): Implement Fernet/DPAPI encryption.")

    def decrypt(self, ciphertext: bytes) -> str:
        """Decrypt ciphertext bytes back into plaintext on demand."""
        _ = ciphertext
        raise NotImplementedError("TODO(P1-1): Implement Fernet/DPAPI decryption.")
