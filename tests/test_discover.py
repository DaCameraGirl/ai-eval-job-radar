from __future__ import annotations

import pytest

from pipeline import discover


@pytest.mark.parametrize(
    "url, expected",
    [
        ("https://www.example.com/jobs", "example.com"),
        ("https://app.example.com", "example.com"),
        ("https://example.com", "example.com"),
        ("not a url", None),
    ],
)
def test_registrable_domain(url, expected):
    assert discover._registrable_domain(url) == expected


def test_discover_is_a_noop_without_api_key(monkeypatch):
    monkeypatch.delenv("TAVILY_API_KEY", raising=False)
    assert discover.discover(set()) == []
