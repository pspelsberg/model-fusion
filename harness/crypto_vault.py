"""
Model Fusion Crypto Vault (harness/crypto_vault.py)
Provides authenticated AES-256-GCM local secret encryption.
Guarantees API keys are encrypted at rest with 0600 file permissions and never exposed in plaintext.
"""

import os
import sys
import json
import secrets
import tempfile

MASTER_KEY_FILE = ".master.key"
SECRETS_FILE = ".harness_secrets.enc"

def _ensure_file_permissions(filepath: str):
    """Sets OS file permissions to 0600 (owner read/write only)."""
    try:
        if os.path.exists(filepath):
            os.chmod(filepath, 0o600)
    except Exception:
        pass

def get_or_create_master_key() -> bytes:
    """Retrieves or creates a 256-bit master key saved in .master.key with 0600 permissions."""
    if os.path.exists(MASTER_KEY_FILE):
        try:
            with open(MASTER_KEY_FILE, "rb") as f:
                key = f.read()
                if len(key) == 32:
                    return key
        except Exception:
            pass

    # Generate new 256-bit random key
    new_key = secrets.token_bytes(32)
    with open(MASTER_KEY_FILE, "wb") as f:
        f.write(new_key)
    _ensure_file_permissions(MASTER_KEY_FILE)
    return new_key

def _aesgcm():
    """Load the vetted AES-GCM implementation lazily so the CLI can report a clear dependency error."""
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    except ImportError as exc:
        raise RuntimeError("cryptography is required for the secret vault") from exc
    return AESGCM


def encrypt_secret(plaintext: str) -> str:
    """Encrypt a secret with AES-256-GCM and authenticated versioned payload metadata."""
    if not plaintext:
        return ""
    nonce = secrets.token_bytes(12)
    ciphertext = _aesgcm()(get_or_create_master_key()).encrypt(nonce, plaintext.encode("utf-8"), b"model-fusion-v2")
    return (b"v2" + nonce + ciphertext).hex()


def decrypt_secret(hex_payload: str) -> str:
    """Decrypt only authenticated AES-GCM vault payloads; malformed data fails closed."""
    if not hex_payload:
        return ""
    try:
        payload = bytes.fromhex(hex_payload)
        if len(payload) < 3 + 12 + 16 or payload[:2] != b"v2":
            return ""
        plaintext = _aesgcm()(get_or_create_master_key()).decrypt(payload[2:14], payload[14:], b"model-fusion-v2")
        return plaintext.decode("utf-8")
    except Exception:
        return ""

def load_encrypted_secrets() -> dict:
    """Loads encrypted secrets dictionary from .harness_secrets.enc."""
    secrets_map = {
        "OPENROUTER_API_KEY": "",
        "GEMINI_API_KEY": "",
        "ANTHROPIC_API_KEY": "",
        "OPENAI_API_KEY": "",
        "MISTRAL_API_KEY": "",
        "MOONSHOT_API_KEY": "",
        "RUNPOD_API_KEY": "",
        "RUNPOD_BASE_URL": "",
        "GENESIS_CLOUD_API_KEY": "",
        "GENESIS_CLOUD_BASE_URL": "",
        "NEBIUS_API_KEY": "",
        "NEBIUS_BASE_URL": "",
        "SCALEWAY_API_KEY": "",
        "SCALEWAY_BASE_URL": ""
    }
    
    if os.path.exists(SECRETS_FILE):
        try:
            with open(SECRETS_FILE, "r", encoding="utf-8") as f:
                enc_data = json.load(f)
                for k, v in enc_data.items():
                    if k in secrets_map and v:
                        decrypted = decrypt_secret(v)
                        if decrypted:
                            secrets_map[k] = decrypted
                            os.environ[k] = decrypted
        except Exception as e:
            print(f"[!] Error reading encrypted secrets file: {e}")
            
    # Fallback to current process env if present
    for k in secrets_map:
        if not secrets_map[k] and os.environ.get(k):
            secrets_map[k] = os.environ[k].strip()
            
    return secrets_map

def save_encrypted_secrets(new_secrets: dict) -> dict:
    """Encrypt and atomically save approved secrets to .harness_secrets.enc."""
    if not isinstance(new_secrets, dict):
        raise ValueError("Secrets payload must be an object")
    current = load_encrypted_secrets()
    for k, v in new_secrets.items():
        if k in current:
            if isinstance(v, str):
                if len(v) > 4096:
                    raise ValueError(f"Secret {k} exceeds the allowed size")
                clean_v = v.strip()
                if not clean_v:
                    current[k] = ""
                    if k in os.environ:
                        del os.environ[k]
                elif "..." in clean_v or clean_v.startswith("***"):
                    # Ignore masked placeholder value to preserve real key
                    pass
                else:
                    current[k] = clean_v
                    os.environ[k] = clean_v
            elif v is None:
                current[k] = ""
                if k in os.environ:
                    del os.environ[k]
                    
    enc_data = {}
    for k, v in current.items():
        if v:
            enc_data[k] = encrypt_secret(v)
            
    fd, temp_file = tempfile.mkstemp(prefix=".harness_secrets.", dir=os.path.dirname(os.path.abspath(SECRETS_FILE)) or ".")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(enc_data, f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        _ensure_file_permissions(temp_file)
        os.replace(temp_file, SECRETS_FILE)
        _ensure_file_permissions(SECRETS_FILE)
    except Exception:
        try:
            os.unlink(temp_file)
        except OSError:
            pass
        raise
    return current

def delete_encrypted_secret(key_name: str) -> bool:
    """Deletes an encrypted secret by key_name from memory, env, and vault file."""
    current = load_encrypted_secrets()
    was_present = bool(current.get(key_name) or os.environ.get(key_name))
    current[key_name] = ""
    if key_name in os.environ:
        del os.environ[key_name]
        
    enc_data = {}
    for k, v in current.items():
        if v:
            enc_data[k] = encrypt_secret(v)
            
    fd, temp_file = tempfile.mkstemp(prefix=".harness_secrets.", dir=os.path.dirname(os.path.abspath(SECRETS_FILE)) or ".")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(enc_data, f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        _ensure_file_permissions(temp_file)
        os.replace(temp_file, SECRETS_FILE)
        _ensure_file_permissions(SECRETS_FILE)
    except Exception:
        try:
            os.unlink(temp_file)
        except OSError:
            pass
        raise
    return was_present

# Alias for convenience
delete_secret = delete_encrypted_secret

if __name__ == "__main__":
    test_str = "sk-or-v1-sample-api-key-123456"
    encrypted = encrypt_secret(test_str)
    print("Encrypted payload:", encrypted[:32] + "...")
    decrypted = decrypt_secret(encrypted)
    assert decrypted == test_str, "Decryption failed!"
    print("Crypto Vault Verification PASSED!")
