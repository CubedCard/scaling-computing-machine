import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from profile_data import load_profile


ROOT = Path(__file__).resolve().parents[1]


class ProfileTest(unittest.TestCase):
    def test_profile_precedence(self):
        with TemporaryDirectory() as instance, patch.dict(os.environ, clear=True):
            sample = load_profile(ROOT, instance)
            local = dict(sample, name="Local profile")
            (Path(instance) / "profile.json").write_text(json.dumps(local), encoding="utf-8")
            self.assertEqual(load_profile(ROOT, instance), local)
            remote = dict(sample, name="Deployed profile")
            with patch.dict(os.environ, PROFILE_JSON=json.dumps(remote)):
                self.assertEqual(load_profile(ROOT, instance), remote)

    def test_project_links_require_http_or_https(self):
        with TemporaryDirectory() as instance, patch.dict(os.environ, clear=True):
            profile = load_profile(ROOT, instance)
            profile["projects"][0]["url"] = "file:///projects/example"
            with patch.dict(os.environ, PROFILE_JSON=json.dumps(profile)):
                with self.assertRaisesRegex(ValueError, "absolute HTTP"):
                    load_profile(ROOT, instance)

    def test_cloud_run_requires_an_explicit_profile(self):
        with TemporaryDirectory() as instance, patch.dict(
            os.environ, {"K_SERVICE": "portfolio"}, clear=True
        ):
            with self.assertRaisesRegex(RuntimeError, "PROFILE_JSON is required"):
                load_profile(ROOT, instance)
