"""Unit tests for Model Fusion Server payload validation and security constraints."""

import unittest
from server import validate_config_payload, _safe_model_path, ALLOWED_ROLE_IDS
from harness.config import PIPELINE_ROLES


class TestServerValidation(unittest.TestCase):
    def test_safe_model_path_valid(self):
        """Verifies valid GGUF filepaths inside models/ directory pass."""
        path = _safe_model_path("./models/deepseek-r1-14b.gguf")
        self.assertEqual(path, "./models/deepseek-r1-14b.gguf")

        path2 = _safe_model_path("models/qwen2.5-coder-14b.gguf")
        self.assertEqual(path2, "./models/qwen2.5-coder-14b.gguf")

    def test_safe_model_path_path_traversal_blocked(self):
        """Verifies path traversal attempts (../) are rejected."""
        with self.assertRaises(ValueError):
            _safe_model_path("../models/evil.gguf")

        with self.assertRaises(ValueError):
            _safe_model_path("models/../../etc/passwd")

    def test_safe_model_path_non_gguf_rejected(self):
        """Verifies non-gguf file extensions are rejected."""
        with self.assertRaises(ValueError):
            _safe_model_path("models/malicious.sh")

    def test_validate_config_payload_valid(self):
        """Verifies full valid config payload parses successfully."""
        roles_payload = {}
        for r in PIPELINE_ROLES:
            role_id = r["id"]
            if r["default_type"] == "command":
                roles_payload[role_id] = {
                    "execution_type": "command",
                    "provider_route": "local_cmd",
                    "provider_name": "cmd",
                    "model_id": "npx vitest run",
                }
            elif r["default_type"] == "local":
                roles_payload[role_id] = {
                    "execution_type": "local",
                    "provider_route": "llama_server",
                    "provider_name": "local",
                    "model_id": "deepseek-r1-14b.gguf",
                    "gguf_path": "./models/deepseek-r1-14b.gguf",
                }
            else:
                roles_payload[role_id] = {
                    "execution_type": "api",
                    "provider_route": "native",
                    "provider_name": "gemini",
                    "model_id": "gemini-2.0-flash",
                    "api_key_env": "GEMINI_API_KEY",
                }

        config_data = {
            "language": "en",
            "project_dir": ".",
            "roles": roles_payload,
        }

        validated = validate_config_payload(config_data)
        self.assertEqual(validated["language"], "en")
        self.assertEqual(len(validated["roles"]), len(ALLOWED_ROLE_IDS))


if __name__ == "__main__":
    unittest.main()
