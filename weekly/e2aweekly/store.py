"""SQLite store (schema v1): one table per kind, JSON blob + indexed key columns, idempotent upserts.

    with Store() as st:                       # weekly/var/weekly.db (gitignored)
        st.upsert("news_item", item)          # same id → updated in place (created_at kept)
        st.query("news_item", region="EUROPE", status=["NEW", "GROUPED"])
        st.export_json("episodes/ep001/db_export.json")
"""
from __future__ import annotations

import json
import re
import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path
from typing import Iterable

from .models import ROOT, new_id, now, validate

DEFAULT_DB = ROOT / "var" / "weekly.db"
SCHEMA_VERSION = 1

# kind → (table, id field, indexed columns, json schema name or None)
KINDS: dict[str, tuple[str, str, tuple[str, ...], str | None]] = {
    "source": ("sources", "source_id", ("category", "country", "name"), "source"),
    "news_item": ("news_items", "news_id", ("publication_date", "competition", "region", "status",
                                            "duplicate_group", "source_id"), "news_item"),
    "claim": ("claims", "claim_id", ("news_id", "kind", "status"), "claim"),
    "evidence": ("evidence", "evidence_id", ("claim_id", "url", "source_category"), None),
    "episode": ("episodes", "episode_id", ("number", "status", "period_start"), None),
    "episode_story": ("episode_stories", "story_id", ("episode_id", "news_id", "position"), None),
    "job_run": ("job_runs", "run_id", ("episode_id", "step", "status", "started_at"), None),
    "analytics_snapshot": ("analytics_snapshots", "snapshot_id", ("episode_id", "platform", "window"), None),
    "experiment": ("experiments", "experiment_id", ("status", "episode_id"), None),
    "learning_entry": ("learning_entries", "entry_id", ("category", "evidence_class"), None),
    "cost_record": ("cost_records", "cost_id", ("episode_id", "provider"), None),
    "quality_issue": ("quality_issues", "issue_id", ("episode_id", "severity", "status"), None),
    "approval": ("approvals", "approval_id", ("episode_id", "gate", "decision"), None),
}
_TABLE_TO_KIND = {v[0]: k for k, v in KINDS.items()}
_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def kind_of(name: str) -> str:
    if name in KINDS:
        return name
    if name in _TABLE_TO_KIND:
        return _TABLE_TO_KIND[name]
    raise KeyError(f"unknown kind {name!r}; known: {sorted(KINDS)}")


def _ddl_v1() -> list[str]:
    stmts = ["CREATE TABLE IF NOT EXISTS schema_version (version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL)"]
    for table, _, cols, _ in KINDS.values():
        colsql = "".join(f", {c} TEXT" for c in cols)
        stmts.append(f"CREATE TABLE IF NOT EXISTS {table} (id TEXT PRIMARY KEY, data TEXT NOT NULL{colsql}, "
                     f"created_at TEXT NOT NULL, updated_at TEXT NOT NULL)")
        for c in cols:
            stmts.append(f"CREATE INDEX IF NOT EXISTS ix_{table}_{c} ON {table}({c})")
    return stmts


def _migrate_v1(conn: sqlite3.Connection) -> None:
    for s in _ddl_v1():
        conn.execute(s)


# version → migration function. Append new versions; never edit applied ones.
MIGRATIONS = {1: _migrate_v1}


class Store:
    def __init__(self, path: str | Path | None = None):
        self.path = str(path) if path is not None else str(DEFAULT_DB)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.path, isolation_level=None, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys=ON")
        if self.path != ":memory:":
            self.conn.execute("PRAGMA journal_mode=WAL")
        self._lock = threading.RLock()
        self._depth = 0
        self.migrate()

    # ------------------------------------------------------------------ lifecycle
    def close(self) -> None:
        self.conn.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    # ------------------------------------------------------------------ migrations
    def version(self) -> int:
        try:
            row = self.conn.execute("SELECT MAX(version) FROM schema_version").fetchone()
        except sqlite3.OperationalError:
            return 0
        return row[0] or 0

    def migrate(self, target: int = SCHEMA_VERSION) -> list[int]:
        """Apply pending migrations up to target inside one transaction; returns versions applied."""
        applied = []
        with self.transaction():
            cur = self.version()
            for v in sorted(MIGRATIONS):
                if cur < v <= target:
                    MIGRATIONS[v](self.conn)
                    self.conn.execute("INSERT INTO schema_version(version, applied_at) VALUES (?, ?)", (v, now()))
                    applied.append(v)
        return applied

    # ------------------------------------------------------------------ transactions
    @contextmanager
    def transaction(self):
        """Atomic block; nests with SAVEPOINTs. Any exception rolls back the (inner) block."""
        with self._lock:
            if self._depth == 0:
                self.conn.execute("BEGIN IMMEDIATE")
            else:
                self.conn.execute(f"SAVEPOINT sp{self._depth}")
            self._depth += 1
            try:
                yield self
            except BaseException:
                self._depth -= 1
                if self._depth == 0:
                    self.conn.execute("ROLLBACK")
                else:
                    self.conn.execute(f"ROLLBACK TO sp{self._depth}")
                    self.conn.execute(f"RELEASE sp{self._depth}")
                raise
            else:
                self._depth -= 1
                if self._depth == 0:
                    self.conn.execute("COMMIT")
                else:
                    self.conn.execute(f"RELEASE sp{self._depth}")

    # ------------------------------------------------------------------ writes
    @staticmethod
    def _id_for(kind: str, obj: dict) -> str:
        _, idf, _, _ = KINDS[kind]
        if obj.get(idf):
            return str(obj[idf])
        if kind == "evidence" and obj.get("claim_id") and obj.get("url"):
            return new_id("ev", obj["claim_id"], obj["url"])
        if kind == "episode_story" and obj.get("episode_id") and obj.get("news_id"):
            return new_id("es", obj["episode_id"], obj["news_id"])
        return new_id(kind[:2], json.dumps(obj, sort_keys=True, ensure_ascii=False))

    def upsert(self, kind: str, obj: dict, *, check: bool = False) -> str:
        """Insert or replace by id (idempotent). check=True validates against the JSON schema first."""
        kind = kind_of(kind)
        table, idf, cols, schema_name = KINDS[kind]
        if check and schema_name:
            errs = validate(schema_name, obj)
            if errs:
                raise ValueError(f"{kind} failed schema validation: {errs[:5]}")
        oid = self._id_for(kind, obj)
        obj = dict(obj)
        obj.setdefault(idf, oid)
        ts = now()
        vals = [oid, json.dumps(obj, ensure_ascii=False, sort_keys=True)]
        vals += [None if obj.get(c) is None else (json.dumps(obj[c]) if isinstance(obj[c], (list, dict))
                                                  else str(obj[c])) for c in cols]
        collist = ", ".join(("id", "data") + cols + ("created_at", "updated_at"))
        qs = ", ".join("?" * (len(cols) + 4))
        upd = ", ".join(f"{c}=excluded.{c}" for c in ("data",) + cols) + ", updated_at=excluded.updated_at"
        with self.transaction():
            self.conn.execute(f"INSERT INTO {table} ({collist}) VALUES ({qs}) ON CONFLICT(id) DO UPDATE SET {upd}",
                              vals + [ts, ts])
        return oid

    def upsert_many(self, kind: str, objs: Iterable[dict], *, check: bool = False) -> list[str]:
        with self.transaction():
            return [self.upsert(kind, o, check=check) for o in objs]

    def delete(self, kind: str, oid: str) -> bool:
        table = KINDS[kind_of(kind)][0]
        with self.transaction():
            return self.conn.execute(f"DELETE FROM {table} WHERE id=?", (oid,)).rowcount > 0

    # ------------------------------------------------------------------ reads
    def get(self, kind: str, oid: str) -> dict | None:
        table = KINDS[kind_of(kind)][0]
        row = self.conn.execute(f"SELECT data FROM {table} WHERE id=?", (oid,)).fetchone()
        return json.loads(row["data"]) if row else None

    def query(self, kind: str, *, order_by: str | None = None, desc: bool = False, limit: int | None = None,
              **filters) -> list[dict]:
        """Equality filters (list/tuple/set value = IN). Indexed columns use SQL columns, others json_extract."""
        kind = kind_of(kind)
        table, _, cols, _ = KINDS[kind]
        where, args = [], []
        for k, v in filters.items():
            if not _IDENT.match(k):
                raise ValueError(f"bad filter field {k!r}")
            expr = k if k in cols or k == "id" else f"json_extract(data, '$.{k}')"
            if isinstance(v, (list, tuple, set)):
                v = list(v)
                if not v:
                    return []
                where.append(f"{expr} IN ({', '.join('?' * len(v))})")
                args += [str(x) if k in cols else x for x in v]
            elif v is None:
                where.append(f"{expr} IS NULL")
            else:
                where.append(f"{expr} = ?")
                args.append(str(v) if k in cols else v)
        sql = f"SELECT data FROM {table}"
        if where:
            sql += " WHERE " + " AND ".join(where)
        if order_by:
            if not _IDENT.match(order_by):
                raise ValueError(f"bad order_by {order_by!r}")
            ob = order_by if order_by in cols or order_by in ("id", "created_at", "updated_at") \
                else f"json_extract(data, '$.{order_by}')"
            sql += f" ORDER BY {ob} {'DESC' if desc else 'ASC'}, id"
        else:
            sql += " ORDER BY id"
        if limit is not None:
            sql += " LIMIT ?"
            args.append(int(limit))
        return [json.loads(r["data"]) for r in self.conn.execute(sql, args)]

    def count(self, kind: str, **filters) -> int:
        return len(self.query(kind, **filters))

    # convenience helpers
    def claims_for(self, news_id: str) -> list[dict]:
        return self.query("claim", news_id=news_id)

    def evidence_for(self, claim_id: str) -> list[dict]:
        return self.query("evidence", claim_id=claim_id)

    def items_in_window(self, start: str, end: str, **filters) -> list[dict]:
        """News items whose publication_date (YYYY-MM-DD…) falls in [start, end]."""
        return [it for it in self.query("news_item", order_by="publication_date", **filters)
                if start <= (it.get("publication_date") or "")[:10] <= end]

    def log_job(self, step: str, status: str, episode_id: str | None = None, **extra) -> str:
        run = {"step": step, "status": status, "episode_id": episode_id, "started_at": now(), **extra}
        run["run_id"] = new_id("run", step, episode_id or "", run["started_at"], json.dumps(extra, sort_keys=True))
        return self.upsert("job_run", run)

    # ------------------------------------------------------------------ export / import
    def export_json(self, path: str | Path | None = None, kinds: Iterable[str] | None = None) -> dict:
        doc = {"schema_version": self.version(), "exported_at": now(), "tables": {}}
        for k in (kinds or KINDS):
            k = kind_of(k)
            doc["tables"][k] = self.query(k)
        if path:
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            Path(path).write_text(json.dumps(doc, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
        return doc

    def import_json(self, data: dict | str | Path) -> dict[str, int]:
        """Upsert every object of an export (all-or-nothing). Returns counts per kind."""
        if isinstance(data, (str, Path)) and not str(data).lstrip().startswith("{"):
            data = json.loads(Path(data).read_text(encoding="utf-8"))
        elif isinstance(data, str):
            data = json.loads(data)
        if int(data.get("schema_version", 1)) > SCHEMA_VERSION:
            raise ValueError(f"export schema_version {data.get('schema_version')} newer than store {SCHEMA_VERSION}")
        counts = {}
        with self.transaction():
            for k, objs in data.get("tables", {}).items():
                counts[kind_of(k)] = len(self.upsert_many(k, objs))
        return counts
