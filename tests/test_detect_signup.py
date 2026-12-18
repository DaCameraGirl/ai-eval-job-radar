from __future__ import annotations

import pytest

from pipeline import detect_signup


@pytest.mark.parametrize(
    "text, expected",
    [
        ("we are hiring! apply now", "open"),
        ("join the waitlist to hear first", "waitlist"),
        ("applications are closed for this cohort", "closed"),
        ("about our company and mission", "unknown"),
        # Closed wins over open when a page says both.
        ("apply now ... applications are paused", "closed"),
        # Waitlist wins over open.
        ("sign up to join the waitlist", "waitlist"),
    ],
)
def test_detect_classifies_page_text(monkeypatch, text, expected):
    monkeypatch.setattr(detect_signup, "_page_text", lambda url: text)
    assert detect_signup.detect("https://example.com") == expected


def test_detect_returns_unknown_when_page_unreachable(monkeypatch):
    monkeypatch.setattr(detect_signup, "_page_text", lambda url: None)
    assert detect_signup.detect("https://example.com") == "unknown"


def test_page_text_strips_scripts_and_lowercases(monkeypatch):
    class Resp:
        status_code = 200
        text = "<html><script>APPLY NOW</script><p>Join The Waitlist</p></html>"

    monkeypatch.setattr(detect_signup.requests, "get", lambda *a, **k: Resp())
    text = detect_signup._page_text("https://example.com")
    assert "join the waitlist" in text
    assert "apply now" not in text


def test_detect_all_prefers_signup_url(monkeypatch):
    seen = []
    monkeypatch.setattr(detect_signup, "detect", lambda url: seen.append(url) or "open")
    out = detect_signup.detect_all(
        [{"id": "a", "url": "https://a.test", "signup_url": "https://a.test/join"},
         {"id": "b", "url": "https://b.test"}]
    )
    assert out == {"a": "open", "b": "open"}
    assert seen == ["https://a.test/join", "https://b.test"]
