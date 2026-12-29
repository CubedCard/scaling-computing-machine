import json
import os
from pathlib import Path
from urllib.parse import urlsplit


def validate_url(url, *, contact=False):
    if any(char.isspace() or ord(char) < 32 for char in url):
        raise ValueError("Profile URLs must not contain whitespace or control characters")
    parts = urlsplit(url)
    if parts.scheme in ("http", "https") and parts.hostname:
        return
    if contact and parts.scheme == "mailto" and parts.path:
        return
    raise ValueError("Use absolute HTTP(S) URLs, or mailto: for contact links")


def load_profile(root_path, instance_path):
    env_profile = os.environ.get("PROFILE_JSON")
    if env_profile is not None:
        profile = json.loads(env_profile)
    elif os.environ.get("K_SERVICE"):
        raise RuntimeError("PROFILE_JSON is required on Cloud Run")
    else:
        profile_path = Path(instance_path) / "profile.json"
        if not profile_path.is_file():
            profile_path = Path(root_path) / "profile.example.json"
        profile = json.loads(profile_path.read_text(encoding="utf-8"))

    site = profile["site_url"].rstrip("/")
    validate_url(site)
    if urlsplit(site).path or "?" in site or "#" in site:
        raise ValueError("site_url must be the site's origin, without a path, query or fragment")
    profile["site_url"] = site
    for project in profile["projects"]:
        validate_url(project["url"])
    for contact in profile["contacts"]:
        validate_url(contact["url"], contact=True)
    return profile
