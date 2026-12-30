"""The hand-curated registry is the source of truth, so guard its shape."""
from __future__ import annotations

from urllib.parse import urlparse

import yaml

from pipeline.db import DATA_DIR

ALLOWED_CATEGORIES = {
    "expert_match", "eval_platform", "research_fellowship", "microtask", "contest", "ip_research",
}
REQUIRED = {"id", "name", "url", "category", "tier"}


def _platforms() -> list[dict]:
    with open(DATA_DIR / "platforms.yml", encoding="utf-8") as f:
        return yaml.safe_load(f)["platforms"]


def test_registry_is_not_empty():
    assert len(_platforms()) > 0


def test_every_platform_has_required_fields_and_valid_values():
    for p in _platforms():
        missing = REQUIRED - p.keys()
        assert not missing, f"{p.get('id')} missing {missing}"
        assert p["category"] in ALLOWED_CATEGORIES, p["id"]
        assert int(p["tier"]) in (1, 2, 3), p["id"]
        assert p["id"] == p["id"].lower() and " " not in p["id"], p["id"]


def test_ids_are_unique():
    ids = [p["id"] for p in _platforms()]
    assert len(ids) == len(set(ids)), "duplicate platform ids"


def test_urls_are_https():
    for p in _platforms():
        for key in ("url", "signup_url"):
            if key in p:
                parsed = urlparse(p[key])
                assert parsed.scheme == "https" and parsed.netloc, f"{p['id']} {key}"
