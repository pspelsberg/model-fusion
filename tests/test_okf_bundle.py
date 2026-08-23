"""Unit tests for Model Fusion Open Knowledge Format (OKF v0.2) Bundle Manager."""

import os
import tempfile
import unittest
from harness import okf_bundle


class TestOKFBundle(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.TemporaryDirectory()
        self.old_cwd = os.getcwd()
        os.chdir(self.test_dir.name)

        # Patch directory paths in okf_bundle for testing
        self.orig_base = okf_bundle.OKF_BASE_DIR
        self.orig_specs = okf_bundle.SPECS_DIR
        self.orig_contracts = okf_bundle.CONTRACTS_DIR
        self.orig_lessons = okf_bundle.LESSONS_DIR
        self.orig_reviews = okf_bundle.REVIEWS_DIR
        self.orig_index = okf_bundle.INDEX_PATH
        self.orig_log = okf_bundle.LOG_PATH
        self.orig_visualizer = okf_bundle.VISUALIZER_PATH

        okf_bundle.OKF_BASE_DIR = "./docs/okf"
        okf_bundle.SPECS_DIR = "./docs/okf/specs"
        okf_bundle.CONTRACTS_DIR = "./docs/okf/contracts"
        okf_bundle.LESSONS_DIR = "./docs/okf/lessons"
        okf_bundle.REVIEWS_DIR = "./docs/okf/reviews"
        okf_bundle.INDEX_PATH = "./docs/okf/index.md"
        okf_bundle.LOG_PATH = "./docs/okf/log.md"
        okf_bundle.VISUALIZER_PATH = "./docs/okf/visualizer.html"

    def tearDown(self):
        okf_bundle.OKF_BASE_DIR = self.orig_base
        okf_bundle.SPECS_DIR = self.orig_specs
        okf_bundle.CONTRACTS_DIR = self.orig_contracts
        okf_bundle.LESSONS_DIR = self.orig_lessons
        okf_bundle.REVIEWS_DIR = self.orig_reviews
        okf_bundle.INDEX_PATH = self.orig_index
        okf_bundle.LOG_PATH = self.orig_log
        okf_bundle.VISUALIZER_PATH = self.orig_visualizer

        os.chdir(self.old_cwd)
        self.test_dir.cleanup()

    def test_init_okf_bundle_creates_hierarchy(self):
        """Verifies init_okf_bundle creates directory tree and index.md / log.md."""
        okf_bundle.init_okf_bundle()
        self.assertTrue(os.path.exists("./docs/okf"))
        self.assertTrue(os.path.exists("./docs/okf/specs"))
        self.assertTrue(os.path.exists("./docs/okf/contracts"))
        self.assertTrue(os.path.exists("./docs/okf/lessons"))
        self.assertTrue(os.path.exists("./docs/okf/reviews"))
        self.assertTrue(os.path.exists("./docs/okf/index.md"))
        self.assertTrue(os.path.exists("./docs/okf/log.md"))

    def test_append_log_entry(self):
        """Verifies structured logging entries are appended to log.md."""
        okf_bundle.init_okf_bundle()
        okf_bundle.append_okf_log("VSA_STEP_COMPLETED", "/specs/01_auth.md", "Slice 01_user_auth completed successfully.")
        with open("./docs/okf/log.md", "r", encoding="utf-8") as f:
            content = f.read()
        self.assertIn("VSA_STEP_COMPLETED", content)
        self.assertIn("Slice 01_user_auth completed", content)

    def test_save_spec_as_okf(self):
        """Verifies saving a VSA fused spec produces markdown with YAML frontmatter."""
        okf_bundle.init_okf_bundle()
        path = okf_bundle.save_spec_as_okf(
            slice_name="01_user_auth",
            fused_spec_content="# VSA Architecture Spec for 01_user_auth\nDetails here.",
            zones_dict={"good": ["Auth Module"], "discussion": [], "bad": []}
        )
        self.assertTrue(os.path.exists(path))
        with open(path, "r", encoding="utf-8") as f:
            spec_content = f.read()
        self.assertIn("type: VSAArchitectureSpec", spec_content)
        self.assertIn("01_user_auth", spec_content)

    def test_generate_okf_visualizer_html(self):
        """Verifies interactive standalone D3/HTML visualizer is generated."""
        okf_bundle.init_okf_bundle()
        vis_path = okf_bundle.generate_okf_visualizer_html()
        self.assertTrue(os.path.exists(vis_path))
        with open(vis_path, "r", encoding="utf-8") as f:
            html = f.read()
        self.assertIn("<!DOCTYPE html>", html)
        self.assertIn("Model Fusion OKF Knowledge Graph", html)


if __name__ == "__main__":
    unittest.main()
