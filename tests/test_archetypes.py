"""Unit tests for Model Fusion Archetypes and Review Gate generation."""

import unittest
from harness.archetypes import (
    classify_archetype,
    build_predictive_review_gate,
    ARCHETYPE_RULES,
    CRITERIA_MAP,
)


class TestArchetypes(unittest.TestCase):
    def test_auth_archetype_classification(self):
        """Verifies authentication and session tasks are classified into Auth/Session archetype."""
        matched, core, full = classify_archetype("src/features/user_auth/handlers/login.controller.ts")
        self.assertIn("Auth / Session / Token Module", matched)
        self.assertIn("HTTP Controller / Route Handler", matched)
        self.assertIn("C-AUTH", core)
        self.assertIn("C-AC", core)

    def test_database_archetype_classification(self):
        """Verifies database, ORM, and SQL tasks are classified into DB Repository archetype."""
        matched, core, full = classify_archetype("src/features/users/user.repository.ts")
        self.assertIn("DB Repository / DAO Layer", matched)
        self.assertIn("C-INJ", core)

    def test_dto_schema_archetype_classification(self):
        """Verifies DTO and schema validators are classified into Schema Validator archetype."""
        matched, core, full = classify_archetype("src/features/users/user.dto.ts")
        self.assertIn("Input DTO / Schema Validator", matched)
        self.assertIn("C-VAL", core)

    def test_config_env_archetype_classification(self):
        """Verifies env loaders and bootstrap files are classified into Config archetype."""
        matched, core, full = classify_archetype("src/shared/env.ts")
        self.assertIn("Config / Bootstrap / Env Loader", matched)
        self.assertIn("C-CFG", core)

    def test_fallback_archetype_classification(self):
        """Verifies unclassified tasks fallback to General Module."""
        matched, core, full = classify_archetype("src/shared/utils/formatter.ts")
        self.assertIn("General Module", matched)
        self.assertIn("C-VAL", core)

    def test_build_predictive_review_gate(self):
        """Verifies review gate markdown prompts contain archetype details and checklist items."""
        gate_prompt = build_predictive_review_gate(
            filepath="src/features/user_auth/handlers/login.controller.ts",
            tier="Full"
        )
        self.assertIn("PREDICTIVE REVIEW GATE", gate_prompt)
        self.assertIn("login.controller.ts", gate_prompt)
        self.assertIn("C-AUTH", gate_prompt)
        self.assertIn("C-AC", gate_prompt)


if __name__ == "__main__":
    unittest.main()
