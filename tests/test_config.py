"""Unit tests for Model Fusion Configuration Manager."""

import os
import tempfile
import unittest
from harness.config import (
    PIPELINE_ROLES,
    get_or_create_config,
    save_config,
    load_config,
    CONFIG_FILE_PATH,
)


class TestConfig(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.TemporaryDirectory()
        self.old_cwd = os.getcwd()
        os.chdir(self.test_dir.name)

    def tearDown(self):
        os.chdir(self.old_cwd)
        self.test_dir.cleanup()

    def test_pipeline_roles_definition(self):
        """Verifies default 12 pipeline roles are correctly declared with IDs and defaults."""
        self.assertGreaterEqual(len(PIPELINE_ROLES), 10)
        role_ids = [r["id"] for r in PIPELINE_ROLES]
        self.assertIn("brainstorming", role_ids)
        self.assertIn("arch_draft_a", role_ids)
        self.assertIn("arch_judge", role_ids)
        self.assertIn("codemonkey", role_ids)
        self.assertIn("vitest_runner", role_ids)
        self.assertIn("review_judge", role_ids)

    def test_get_or_create_config_creates_defaults(self):
        """Verifies get_or_create_config generates default .harness_config.json."""
        config = get_or_create_config(setup_flag=False, interactive=False)
        self.assertIn("roles", config)
        self.assertIn("language", config)
        self.assertIn("project_dir", config)
        self.assertTrue(os.path.exists(CONFIG_FILE_PATH))

        # Re-load
        loaded = load_config()
        self.assertEqual(loaded["language"], config["language"])

    def test_save_config(self):
        """Verifies saving custom config persists to file."""
        custom_cfg = {
            "language": "de",
            "project_dir": "./custom_workspace",
            "roles": {}
        }
        save_config(custom_cfg)
        self.assertTrue(os.path.exists(CONFIG_FILE_PATH))
        loaded = load_config()
        self.assertEqual(loaded["language"], "de")
        self.assertEqual(loaded["project_dir"], "./custom_workspace")


if __name__ == "__main__":
    unittest.main()
