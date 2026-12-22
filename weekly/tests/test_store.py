import json
import sqlite3

import pytest

from e2aweekly import store as st_mod
from e2aweekly.models import DATA
from e2aweekly.store import KINDS, SCHEMA_VERSION, Store

FX = DATA / "fixtures"


@pytest.fixture
def st(tmp_path):
    s = Store(tmp_path / "var" / "weekly.db")
    yield s
    s.close()


@pytest.fixture(scope="module")
def ep001():
    return json.loads((FX / "ep001_items.json").read_text()), json.loads((FX / "ep001_claims.json").read_text())


def test_schema_v1_tables_and_version(st):
    names = {r[0] for r in st.conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    expected = {"sources", "news_items", "claims", "evidence", "episodes", "episode_stories", "job_runs",
                "analytics_snapshots", "experiments", "learning_entries", "cost_records", "quality_issues",
                "approvals", "schema_version"}
    assert expected <= names
    assert st.version() == SCHEMA_VERSION == 1
    assert st.migrate() == []                                      # idempotent
    idx = {r[0] for r in st.conn.execute("SELECT name FROM sqlite_master WHERE type='index'")}
    assert "ix_news_items_region" in idx and "ix_claims_status" in idx


def test_reopen_keeps_data_and_version(tmp_path):
    p = tmp_path / "w.db"
    with Store(p) as s:
        s.upsert("source", {"source_id": "src_x", "name": "X", "category": "A"})
    with Store(p) as s:
        assert s.get("source", "src_x")["name"] == "X"
        assert s.conn.execute("SELECT COUNT(*) FROM schema_version").fetchone()[0] == 1


def test_future_migration_applies_once(tmp_path, monkeypatch):
    calls = []

    def v2(conn):
        calls.append(2)
        conn.execute("ALTER TABLE news_items ADD COLUMN extra TEXT")

    monkeypatch.setitem(st_mod.MIGRATIONS, 2, v2)
    with Store(tmp_path / "m.db") as s:
        assert s.version() == 1
        assert s.migrate(target=2) == [2]
        assert s.migrate(target=2) == []
        assert s.version() == 2 and calls == [2]


def test_failed_migration_rolls_back(tmp_path, monkeypatch):
    def bad(conn):
        conn.execute("CREATE TABLE half_done (x)")
        raise RuntimeError("boom")

    monkeypatch.setitem(st_mod.MIGRATIONS, 2, bad)
    with Store(tmp_path / "b.db") as s:
        with pytest.raises(RuntimeError):
            s.migrate(target=2)
        assert s.version() == 1
        assert not s.conn.execute("SELECT name FROM sqlite_master WHERE name='half_done'").fetchone()


def test_upsert_idempotent_and_updates(st, ep001):
    items, _ = ep001
    for _ in range(2):
        st.upsert_many("news_item", items, check=True)
    assert st.count("news_item") == 8
    row = st.conn.execute("SELECT created_at, updated_at FROM news_items WHERE id=?", (items[0]["news_id"],)).fetchone()
    changed = dict(items[0], status="READY")
    st.upsert("news_items", changed)                               # table name also accepted
    assert st.get("news_item", items[0]["news_id"])["status"] == "READY"
    row2 = st.conn.execute("SELECT created_at FROM news_items WHERE id=?", (items[0]["news_id"],)).fetchone()
    assert row2["created_at"] == row["created_at"]
    assert st.count("news_item") == 8


def test_schema_check_rejects_invalid(st):
    with pytest.raises(ValueError):
        st.upsert("news_item", {"news_id": "nw_bad", "headline": "x"}, check=True)
    assert st.get("news_item", "nw_bad") is None


def test_query_helpers(st, ep001):
    items, claims = ep001
    st.upsert_many("news_item", items)
    st.upsert_many("claim", claims)
    assert {i["fixture_key"] for i in st.query("news_item", region="EUROPE")} == {"czv", "milan"}
    assert len(st.query("news_item", region=["WOMEN", "EUROPE"])) == 4
    assert [c["status"] for c in st.query("claim", status="PENDING")] == ["PENDING"]
    assert st.query("news_item", fixture_key="wnba")[0]["competition"] == "WNBA"      # json_extract on blob
    dates = [i["publication_date"] for i in st.query("news_item", order_by="publication_date")]
    assert dates == sorted(dates)
    assert len(st.query("news_item", limit=3)) == 3
    assert st.query("news_item", region=[]) == []
    czv = next(i for i in items if i["fixture_key"] == "czv")
    assert len(st.claims_for(czv["news_id"])) == 5
    assert len(st.items_in_window("2026-12-19", "2026-12-20")) == 5
    with pytest.raises(ValueError):
        st.query("news_item", **{"region; DROP TABLE news_items": "x"})
    with pytest.raises(KeyError):
        st.query("nonsense")


def test_all_kinds_roundtrip_and_generated_ids(st):
    for kind, (_, idf, _, _) in KINDS.items():
        oid = st.upsert(kind, {"note": f"sample {kind}", "episode_id": "ep001"})
        assert st.get(kind, oid)[idf] == oid
    ev = st.upsert("evidence", {"claim_id": "cl_1", "url": "https://x.test", "source_category": "A"})
    assert st.upsert("evidence", {"claim_id": "cl_1", "url": "https://x.test", "source_category": "A"}) == ev
    assert st.evidence_for("cl_1")[0]["url"] == "https://x.test"
    es = st.upsert("episode_story", {"episode_id": "ep001", "news_id": "nw_1", "position": 1})
    assert st.query("episode_story", position=1)[0]["story_id"] == es
    run = st.log_job("collect", "OK", "ep001", items=8)
    assert st.get("job_run", run)["items"] == 8
    assert st.delete("approval", st.query("approval")[0]["approval_id"])


def test_transaction_rollback_and_nesting(st):
    with pytest.raises(RuntimeError):
        with st.transaction():
            st.upsert("source", {"source_id": "src_a", "name": "A"})
            raise RuntimeError("abort")
    assert st.get("source", "src_a") is None
    with st.transaction():
        st.upsert("source", {"source_id": "src_b", "name": "B"})
        with pytest.raises(RuntimeError):
            with st.transaction():
                st.upsert("source", {"source_id": "src_c", "name": "C"})
                raise RuntimeError("inner")
    assert st.get("source", "src_b") and st.get("source", "src_c") is None


def test_export_import_roundtrip(st, tmp_path, ep001):
    items, claims = ep001
    st.upsert_many("news_item", items)
    st.upsert_many("claim", claims)
    path = tmp_path / "exp" / "db.json"
    doc = st.export_json(path)
    assert doc["schema_version"] == 1 and len(doc["tables"]["claim"]) == len(claims)
    with Store(":memory:") as other:
        counts = other.import_json(path)
        assert counts["news_item"] == 8 and counts["claim"] == len(claims)
        assert other.query("claim") == st.query("claim")
        other.import_json(json.loads(path.read_text()))           # idempotent re-import
        assert other.count("news_item") == 8
        with pytest.raises(ValueError):
            other.import_json({"schema_version": 99, "tables": {}})
    bad = {"schema_version": 1, "tables": {"news_item": [items[0]], "nonsense": [{}]}}
    with Store(":memory:") as other:
        with pytest.raises(KeyError):
            other.import_json(bad)
        assert other.count("news_item") == 0                       # all-or-nothing


def test_default_path_is_gitignored():
    assert st_mod.DEFAULT_DB.parent.name == "var"
    gi = (st_mod.ROOT / ".gitignore").read_text()
    assert "var/" in gi.split()


def test_sqlite_file_is_valid(tmp_path):
    p = tmp_path / "x.db"
    Store(p).close()
    assert sqlite3.connect(p).execute("PRAGMA integrity_check").fetchone()[0] == "ok"
