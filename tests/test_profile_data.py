import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import traceback
import unittest
from unittest.mock import patch

from profile_data import ProfileConfigurationError, load_profile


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

    def test_invalid_profile_urls_do_not_leak_in_startup_tracebacks(self):
        cases = (
            (
                "site_url",
                "https://example.com/path",
                "site_url must be the site's origin, without a path, query or fragment",
            ),
            (
                "projects",
                "https://demo:placeholder@example.com/",
                "projects[].url must not contain URL credentials",
            ),
            (
                "contacts",
                "https://demo:placeholder@[not-an-ip]/",
                "contacts[].url is not a valid URL",
            ),
        )
        with TemporaryDirectory() as instance, patch.dict(os.environ, clear=True):
            for field, url, message in cases:
                with self.subTest(field=field):
                    profile = load_profile(ROOT, instance)
                    if field == "site_url":
                        profile[field] = url
                    else:
                        profile[field][0]["url"] = url
                    with patch.dict(os.environ, PROFILE_JSON=json.dumps(profile)):
                        try:
                            load_profile(ROOT, instance)
                        except ProfileConfigurationError as error:
                            self.assertEqual(str(error), message)
                            output = traceback.format_exc()
                            self.assertNotIn(url, output)
                            self.assertNotIn("placeholder", output)
                        else:
                            self.fail("Expected invalid profile to prevent startup")
