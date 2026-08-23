"""Unit tests for Model Fusion Crypto Vault (AES-256-GCM authenticated encryption)."""

import os
import tempfile
import unittest
from harness.crypto_vault import (
    encrypt_secret,
    decrypt_secret,
    get_or_create_master_key,
    load_encrypted_secrets,
    save_encrypted_secrets,
    delete_encrypted_secret,
    MASTER_KEY_FILE,
    SECRETS_FILE,
)


class TestCryptoVault(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.TemporaryDirectory()
        self.old_cwd = os.getcwd()
        os.chdir(self.test_dir.name)

    def tearDown(self):
        os.chdir(self.old_cwd)
        self.test_dir.cleanup()

    def test_master_key_generation_and_caching(self):
        """Verifies master key generation produces 32 bytes and reuses existing key."""
        key1 = get_or_create_master_key()
        self.assertEqual(len(key1), 32)
        self.assertTrue(os.path.exists(MASTER_KEY_FILE))

        key2 = get_or_create_master_key()
        self.assertEqual(key1, key2)

    def test_encrypt_decrypt_roundtrip(self):
        """Verifies plaintext encrypts to hex and decrypts accurately."""
        secret = "sk-ant-api03-test-token-123456789"
        encrypted = encrypt_secret(secret)
        self.assertNotEqual(secret, encrypted)
        self.assertTrue(encrypted.startswith(b"v2".hex()))

        decrypted = decrypt_secret(encrypted)
        self.assertEqual(secret, decrypted)

    def test_empty_string_handling(self):
        """Verifies empty strings return empty string without error."""
        self.assertEqual(encrypt_secret(""), "")
        self.assertEqual(decrypt_secret(""), "")

    def test_tamper_detection(self):
        """Verifies modifying ciphertext payload fails decryption safely."""
        secret = "sensitive-api-token"
        encrypted = encrypt_secret(secret)
        raw_bytes = bytearray.fromhex(encrypted)
        raw_bytes[-1] ^= 0xFF
        tampered_hex = raw_bytes.hex()

        decrypted = decrypt_secret(tampered_hex)
        self.assertEqual(decrypted, "")

    def test_save_and_load_encrypted_secrets(self):
        """Verifies batch saving, loading, and deletion of secrets in vault."""
        secrets_to_save = {
            "OPENROUTER_API_KEY": "sk-or-test-key",
            "GEMINI_API_KEY": "AIzaSyTestKey123",
        }
        ok = save_encrypted_secrets(secrets_to_save)
        self.assertTrue(ok)
        self.assertTrue(os.path.exists(SECRETS_FILE))

        loaded = load_encrypted_secrets()
        self.assertEqual(loaded["OPENROUTER_API_KEY"], "sk-or-test-key")
        self.assertEqual(loaded["GEMINI_API_KEY"], "AIzaSyTestKey123")

        deleted = delete_encrypted_secret("OPENROUTER_API_KEY")
        self.assertTrue(deleted)

        reloaded = load_encrypted_secrets()
        self.assertEqual(reloaded["OPENROUTER_API_KEY"], "")
        self.assertEqual(reloaded["GEMINI_API_KEY"], "AIzaSyTestKey123")


if __name__ == "__main__":
    unittest.main()
