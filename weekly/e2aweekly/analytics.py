"""Analytics snapshots (schema `analytics_snapshot`), normalised metrics and a Metricool-like importer (no API calls).

    snapshot(**fields) -> validated dict          normalise(s) -> per-1k-views metrics + conversions
    relative(s, account_snapshots) -> ratio vs account median for the same platform + hours bucket
    import_rows(rows | path, mapping=None, source="metricool") -> [snapshots]   (JSON list or CSV)
    conclusions_allowed(snapshots) -> filters out DEMO data (labelled, never used for conclusions)
"""
from __future__ import annotations
import csv, json, statistics
from pathlib import Path

from .models import validate

BUCKETS = [1, 6, 24, 72, 168, 720]
METRICS = ["views", "reach", "avg_watch_sec", "completion", "likes", "comments", "shares", "saves", "profile_visits", "follows",
           "followers_at_publish"]
DEFAULT_MAPPING = {   # Metricool-like export column → snapshot field (configurable)
    "postId": "post_id", "id": "post_id", "network": "platform", "date": "captured_at", "capturedAt": "captured_at",
    "views": "views", "videoViews": "views", "plays": "views", "reach": "reach", "averageWatchTime": "avg_watch_sec",
    "avgWatchTime": "avg_watch_sec", "completionRate": "completion", "likes": "likes", "comments": "comments", "shares": "shares",
    "saved": "saves", "saves": "saves", "profileVisits": "profile_visits", "follows": "follows", "newFollowers": "follows",
    "followers": "followers_at_publish", "hoursSincePublish": "hours_since_publish", "episode": "episode_id", "variant": "variant",
}


def bucket(hours: float) -> int:
    return min(BUCKETS, key=lambda b: abs(b - float(hours)))


def snapshot(**f) -> dict:
    s = {"schema_version": 1, "episode_id": None, "variant": None}
    s.update(f)
    s["hours_since_publish"] = bucket(s.get("hours_since_publish", 24))
    for m in METRICS: s.setdefault(m, None)
    errs = validate("analytics_snapshot", s)
    if errs: raise ValueError(f"snapshot invalid: {errs}")
    return s


def _per_k(x, views):
    return round(1000 * x / views, 3) if (x is not None and views) else None


def normalise(s: dict) -> dict:
    v = s.get("views")
    out = {k: _per_k(s.get(k), v) for k in ("likes", "comments", "shares", "saves", "follows", "profile_visits")}
    out = {f"{k}_per_1k": val for k, val in out.items()}
    pv, fo = s.get("profile_visits"), s.get("follows")
    out["profile_visit_to_follow"] = round(fo / pv, 4) if (pv and fo is not None) else None
    out["follower_growth_pct"] = round(100 * fo / s["followers_at_publish"], 3) if (fo is not None and s.get("followers_at_publish")) else None
    out["demo"] = s.get("source") == "DEMO"
    if out["demo"]: out["label"] = "DEMO DATA — excluded from conclusions"
    return out


def conclusions_allowed(snaps: list[dict]) -> list[dict]:
    return [s for s in snaps if s.get("source") != "DEMO"]


def relative(s: dict, account: list[dict], metric: str = "follows_per_1k") -> dict:
    pool = [normalise(x)[metric] for x in conclusions_allowed(account)
            if x["platform"] == s["platform"] and x["hours_since_publish"] == s["hours_since_publish"] and x["post_id"] != s["post_id"]]
    pool = [p for p in pool if p is not None]
    mine = normalise(s)[metric]
    if s.get("source") == "DEMO":
        return {"metric": metric, "ratio": None, "note": "DEMO snapshot: not compared"}
    if not pool or mine is None:
        return {"metric": metric, "ratio": None, "n": len(pool), "note": "not enough real account data"}
    med = statistics.median(pool)
    return {"metric": metric, "value": mine, "account_median": med, "n": len(pool), "ratio": round(mine / med, 3) if med else None}


def import_rows(rows, mapping: dict | None = None, source: str = "metricool", platform: str | None = None) -> list[dict]:
    if isinstance(rows, (str, Path)):
        p = Path(rows)
        rows = list(csv.DictReader(p.open())) if p.suffix.lower() == ".csv" else json.loads(p.read_text())
    if isinstance(rows, dict): rows = rows.get("data") or rows.get("posts") or []
    mp = dict(DEFAULT_MAPPING, **(mapping or {})); out = []
    for r in rows:
        f = {}
        for k, v in r.items():
            if k in mp and v not in (None, ""): f[mp[k]] = v
        for m in METRICS + ["hours_since_publish"]:
            if m in f:
                try: f[m] = float(f[m]) if m in ("avg_watch_sec", "completion") else int(float(f[m]))
                except (TypeError, ValueError): f[m] = None
        f["platform"] = (f.get("platform") or platform or "other").lower()
        if f["platform"] not in ("instagram", "tiktok", "youtube", "facebook"): f["platform"] = "other"
        f["source"] = source; f["post_id"] = str(f.get("post_id", "unknown"))
        f.setdefault("captured_at", ""); f.setdefault("views", None)
        out.append(snapshot(**f))
    return out
