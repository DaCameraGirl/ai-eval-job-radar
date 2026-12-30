from __future__ import annotations

import requests

from pipeline import check_links


class Resp:
    def __init__(self, code):
        self.status_code = code


def test_head_ok(monkeypatch):
    monkeypatch.setattr(check_links.requests, "head", lambda *a, **k: Resp(200))
    assert check_links.check_url("https://x.test") == (True, 200)


def test_falls_back_to_get_when_head_rejected(monkeypatch):
    monkeypatch.setattr(check_links.requests, "head", lambda *a, **k: Resp(405))
    monkeypatch.setattr(check_links.requests, "get", lambda *a, **k: Resp(200))
    assert check_links.check_url("https://x.test") == (True, 200)


def test_dead_link(monkeypatch):
    monkeypatch.setattr(check_links.requests, "head", lambda *a, **k: Resp(404))
    monkeypatch.setattr(check_links.requests, "get", lambda *a, **k: Resp(404))
    assert check_links.check_url("https://x.test") == (False, 404)


def test_network_error_is_reported_not_raised(monkeypatch):
    def boom(*a, **k):
        raise requests.ConnectionError("offline")

    monkeypatch.setattr(check_links.requests, "head", boom)
    assert check_links.check_url("https://x.test") == (False, None)
