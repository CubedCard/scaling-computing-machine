import json
import os
from pathlib import Path
from urllib.parse import urlsplit


class ProfileConfigurationError(ValueError):
    pass


def validate_url(url, field, *, contact=False):
    if not isinstance(url, str) or any(char.isspace() or ord(char) < 32 for char in url):
        raise ProfileConfigurationError(
            f"{field} must be a URL without whitespace or control characters"
        )
    try:
        parts = urlsplit(url)
    except ValueError:
        raise ProfileConfigurationError(f"{field} is not a valid URL") from None
    if parts.username is not None:
        raise ProfileConfigurationError(f"{field} must not contain URL credentials")
    if parts.scheme in ("http", "https") and parts.hostname:
        return parts
    if contact and parts.scheme == "mailto" and parts.path and not parts.netloc:
        return parts
    schemes = "an absolute HTTP(S) or mailto: URL" if contact else "an absolute HTTP(S) URL"
    raise ProfileConfigurationError(f"{field} must use {schemes}")


def load_profile(root_path, instance_path):
    try:
        return _load_profile(root_path, instance_path)
    except ProfileConfigurationError:
        raise
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        raise ProfileConfigurationError(
            "Invalid profile JSON or missing fields; see profile.example.json"
        ) from None


def _load_profile(root_path, instance_path):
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

    site = profile["site_url"]
    parts = validate_url(site, "site_url")
    if parts.path.rstrip("/") or "?" in site or "#" in site:
        raise ProfileConfigurationError(
            "site_url must be the site's origin, without a path, query or fragment"
        )
    profile["site_url"] = site.rstrip("/")
    for project in profile["projects"]:
        validate_url(project["url"], "projects[].url")
    for contact in profile["contacts"]:
        validate_url(contact["url"], "contacts[].url", contact=True)
    return profile
