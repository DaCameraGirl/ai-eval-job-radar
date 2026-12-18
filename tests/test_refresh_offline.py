"""Run the refresh orchestration with the network faked out."""
from __future__ import annotations

import csv

import duckdb

from pipeline import check_links, detect_signup, load_seed
from scripts import refresh


def test_run_network_writes_snapshot(monkeypatch, tmp_path):
    snapshot = tmp_path / "status_snapshot.csv"
    monkeypatch.setattr(refresh, "SNAPSHOT", snapshot)
    monkeypatch.setattr(refresh, "ROOT", tmp_path)
    def fake_links(ps):
        return {p["id"]: {"link_ok": True, "status_code": 200} for p in ps}

    monkeypatch.setattr(check_links, "check_all", fake_links)
    monkeypatch.setattr(detect_signup, "detect_all", lambda ps: {p["id"]: "open" for p in ps})

    platforms = [{"id": "a", "url": "https://a.test"}, {"id": "b", "url": "https://b.test"}]
    refresh.run_network(platforms, do_discovery=False)

    rows = list(csv.DictReader(snapshot.open(encoding="utf-8")))
    assert [r["id"] for r in rows] == ["a", "b"]
    assert {r["signup_status"] for r in rows} == {"open"}
    assert all(r["checked_at"] for r in rows)


def test_load_seed_builds_raw_tables(monkeypatch, tmp_path):
    warehouse = tmp_path / "radar.duckdb"
    def fake_connect(read_only=False):
        return duckdb.connect(str(warehouse))

    monkeypatch.setattr(load_seed, "connect", fake_connect)
    load_seed.load()

    con = duckdb.connect(str(warehouse), read_only=True)
    try:
        n = con.execute("select count(*) from raw.platforms").fetchone()[0]
        assert n == len(refresh._load_platforms())
        # Optional tables are always created so dbt sources resolve.
        con.execute("select * from raw.status_snapshot limit 0")
        con.execute("select * from raw.discovered limit 0")
    finally:
        con.close()
