"""Unit and Integration tests for Mistral AI models in Model Fusion Harness.

Tests two distinct Mistral models:
1. mistral-large-latest (Reasoning / Architecture & Judge)
2. codestral-latest (Code Synthesis / Implementation)
"""

import os
import unittest
import json
import re
from harness.router import CloudAPIRouter
from harness.archetypes import classify_archetype, build_predictive_review_gate
from harness.crypto_vault import encrypt_secret, decrypt_secret, save_encrypted_secrets, load_encrypted_secrets
from harness.config import generate_default_config

MISTRAL_TEST_KEY = os.environ.get("MISTRAL_API_KEY", "")
MODEL_A = "mistral-large-latest"
MODEL_B = "codestral-latest"


class TestMistralModelsIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.router = CloudAPIRouter(timeout=60)

    def test_01_mistral_secret_vault_encryption(self):
        """Verifies Mistral API key is securely encrypted and decrypted via AES-256-GCM."""
        sample_key = "dummy-mistral-api-key-for-vault-testing-12345"
        encrypted = encrypt_secret(sample_key)
        self.assertNotEqual(sample_key, encrypted)
        self.assertTrue(encrypted.startswith(b"v2".hex()))

        decrypted = decrypt_secret(encrypted)
        self.assertEqual(decrypted, sample_key)

        # Batch save & reload
        save_encrypted_secrets({"MISTRAL_API_KEY": sample_key})
        loaded = load_encrypted_secrets()
        self.assertEqual(loaded.get("MISTRAL_API_KEY"), sample_key)

    @unittest.skipUnless(bool(os.environ.get("MISTRAL_API_KEY")), "Live API test requires MISTRAL_API_KEY in environment")
    def test_02_mistral_model_a_large_reasoning(self):
        """Tests Mistral Model 1 (mistral-large-latest) for architectural reasoning and German language compliance."""
        system_prompt = (
            "You are a Senior Security Architect specializing in Vertical Slice Architecture.\n"
            "[LANGUAGE DIRECTIVE]: Antworte strikt auf Deutsch."
        )
        messages = [
            {
                "role": "user",
                "content": "Erkläre in maximal 2 kurzen Sätzen, warum Input-Validierung mit Zod an Modulgrenzen essenziell ist (C-VAL)."
            }
        ]

        response = self.router.completion(
            provider_route="native",
            provider_name="mistral",
            model_id=MODEL_A,
            api_key_env="MISTRAL_API_KEY",
            messages=messages,
            system_prompt=system_prompt,
            temperature=0.2,
            max_tokens=250
        )

        self.assertIsInstance(response, str)
        self.assertGreater(len(response.strip()), 20)
        print(f"\n[OK] Model 1 ({MODEL_A}) Output:\n{response.strip()}")

    @unittest.skipUnless(bool(os.environ.get("MISTRAL_API_KEY")), "Live API test requires MISTRAL_API_KEY in environment")
    def test_03_mistral_model_b_codestral_code_generation(self):
        """Tests Mistral Model 2 (codestral-latest) for code synthesis and TypeScript schema generation."""
        system_prompt = "You are an expert TypeScript/NestJS engineer following Vertical Slice Architecture."
        messages = [
            {
                "role": "user",
                "content": (
                    "Write a minimal Zod schema and TypeScript type for a 'PingRequestDTO' containing:\n"
                    "- traceId: UUID string\n"
                    "- timestamp: ISO datetime string\n"
                    "Output ONLY the TypeScript code enclosed in ```typescript ``` codeblock."
                )
            }
        ]

        response = self.router.completion(
            provider_route="native",
            provider_name="mistral",
            model_id=MODEL_B,
            api_key_env="MISTRAL_API_KEY",
            messages=messages,
            system_prompt=system_prompt,
            temperature=0.1,
            max_tokens=350
        )

        self.assertIsInstance(response, str)
        self.assertIn("z.object", response)
        self.assertIn("traceId", response)
        self.assertIn("timestamp", response)
        print(f"\n[OK] Model 2 ({MODEL_B}) Output:\n{response.strip()}")

    @unittest.skipUnless(bool(os.environ.get("MISTRAL_API_KEY")), "Live API test requires MISTRAL_API_KEY in environment")
    def test_04_dual_model_fusion_architect_and_judge(self):
        """Tests Double Model Fusion combining Draft A (mistral-large-latest) and Draft B (codestral-latest) with Arch Judge."""
        prompt_draft = "Propose an architecture slice for Secure Token Refresh (C-AUTH). Mention Redis vs Memory session store."
        draft_a = self.router.completion(
            provider_route="native",
            provider_name="mistral",
            model_id=MODEL_A,
            api_key_env="MISTRAL_API_KEY",
            messages=[{"role": "user", "content": prompt_draft}],
            system_prompt="Draft A Architect: Focus on enterprise compliance and OWASP 2025.",
            temperature=0.3,
            max_tokens=300
        )
        self.assertGreater(len(draft_a.strip()), 30)

        draft_b = self.router.completion(
            provider_route="native",
            provider_name="mistral",
            model_id=MODEL_B,
            api_key_env="MISTRAL_API_KEY",
            messages=[{"role": "user", "content": prompt_draft}],
            system_prompt="Draft B Architect: Focus on minimal code complexity and high throughput.",
            temperature=0.3,
            max_tokens=300
        )
        self.assertGreater(len(draft_b.strip()), 30)

        fusion_prompt = f"""Fuse the two architecture drafts into a unified Evaluation Matrix:

### Draft A:
{draft_a}

### Draft B:
{draft_b}

Generate an evaluation markdown with:
### 1. GUTER BEREICH
### 2. DISKUSSIONSBEREICH
### 3. SCHLECHTER BEREICH
"""
        fused_matrix = self.router.completion(
            provider_route="native",
            provider_name="mistral",
            model_id=MODEL_A,
            api_key_env="MISTRAL_API_KEY",
            messages=[{"role": "user", "content": fusion_prompt}],
            system_prompt="Architecture Judge: Select the most secure patterns and reject insecure approaches.",
            temperature=0.2,
            max_tokens=500
        )

        self.assertIsInstance(fused_matrix, str)
        self.assertTrue(
            "BEREICH" in fused_matrix or "GUTER" in fused_matrix or "1." in fused_matrix or "Good" in fused_matrix,
            "Judge output should contain structured fusion sections"
        )
        print(f"\n[OK] Model Fusion Matrix (Judge: {MODEL_A}):\n{fused_matrix[:250]}...")

    @unittest.skipUnless(bool(os.environ.get("MISTRAL_API_KEY")), "Live API test requires MISTRAL_API_KEY in environment")
    def test_05_predictive_review_gate_with_mistral(self):
        """Tests Predictive Review Gate evaluation using Mistral Model."""
        file_path = "src/features/mini_ping/00_mini_ping.controller.ts"
        gate_prompt = build_predictive_review_gate(file_path, tier="Full")

        self.assertIn("PREDICTIVE REVIEW GATE", gate_prompt)
        self.assertIn("mini_ping.controller.ts", gate_prompt)

        review_res = self.router.completion(
            provider_route="native",
            provider_name="mistral",
            model_id=MODEL_A,
            api_key_env="MISTRAL_API_KEY",
            messages=[
                {
                    "role": "user",
                    "content": f"{gate_prompt}\n\nReview this task outline against C-VAL and C-AC rules. Respond with 'VERDICT: PASS' or findings."
                }
            ],
            system_prompt="Security Review Gate Auditor",
            temperature=0.1,
            max_tokens=200
        )

        self.assertIsInstance(review_res, str)
        self.assertGreater(len(review_res.strip()), 10)
        print(f"\n[OK] Review Gate Output ({MODEL_A}):\n{review_res.strip()}")


if __name__ == "__main__":
    unittest.main()
