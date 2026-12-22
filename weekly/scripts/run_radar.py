#!/usr/bin/env python3
"""Live News Radar run: collect automatable feeds → dedup → classify → store → radar JSON/MD for a window.

  python3 weekly/scripts/run_radar.py --since 2026-12-15 --out weekly/var/radar
Network: only sources with rss + automation_allowed in (yes, rss_only). Category F (aggregators) are kept as
DISCOVERY leads: never evidence. Nothing is verified here: every item starts UNVERIFIED.
"""
import argparse, json, sys
from pathlib import Path
W = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(W))
from e2aweekly import collect, dedup, taxonomy, store, editorial

ap = argparse.ArgumentParser(); ap.add_argument("--since", required=True); ap.add_argument("--until")
ap.add_argument("--out", default=str(W / "var" / "radar")); ap.add_argument("--db", default=str(W / "var" / "weekly.db"))
a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
srcs = collect.load_sources()
statef = out / "fetch_state.json"
state = json.loads(statef.read_text()) if statef.exists() else {}
rep = collect.collect(srcs, state=state, min_interval=2.0)
statef.write_text(json.dumps(rep.state, indent=1))
items = [it for it in rep.items if (it.get("publication_date") or "")[:10] >= a.since and (not a.until or (it.get("publication_date") or "")[:10] <= a.until)]
for it in items:
    it["category"] = it.get("category") or taxonomy.classify(it)
    rc = collect.detect_recycled(it, a.since, a.until)
    if rc.get("recycled"): it.setdefault("sensitive_flags", []).append("possibly_recycled")
import re
NOISE = re.compile(r"\b(prediction|predictions|tips|odds|betting|bet|picks against the spread|game log|live stream|how to watch|tickets?)\b|\bvs\.? .+ (jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec) \d{1,2}, 20\d\d", re.I)
PERSONAL = re.compile(r"\b(pregnan\w*|engaged|engagement|wedding|divorce|baby|arrest\w*|charged|lawsuit|died|death|funeral)\b", re.I)
kept, noise = [], []
for it in items:
    h = it["headline"]
    if NOISE.search(h): noise.append(h); continue
    if PERSONAL.search(h): it.setdefault("sensitive_flags", []).append("personal_or_legal: editorial review, never humour")
    kept.append(it)
items = kept
(out / "noise_dropped.txt").write_text("\n".join(noise))
groups = dedup.group(items, sources=collect.sources_by_id(srcs))
items = dedup.consolidate(items, groups)
st = store.Store(a.db)
for it in items: st.upsert("news_item", it)
prim = dedup.primaries(items, groups)
rows = []
for it in prim:
    rows.append({"news_id": it["news_id"], "headline": it["headline"], "published": it.get("publication_date"),
                 "competition": it.get("competition"), "region": it.get("region"), "category": it.get("category"),
                 "source": it.get("source_id"), "url": it.get("primary_source"), "group_size": len(it.get("supporting_sources", [])) + 1,
                 "status": "UNVERIFIED (lead only)", "flags": it.get("sensitive_flags", [])})
rows.sort(key=lambda r: (-r["group_size"], r["published"] or ""), reverse=False)
(out / "radar.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
md = [f"# News Radar {a.since} → {a.until or 'now'} (UNVERIFIED leads)", "",
      f"requests {rep.requests} · items {len(rep.items)} kept {len(items)} (noise dropped {len(noise)}) · groups {len(prim)} · errors {rep.errors} · skipped {len(rep.skipped)}", "",
      "| # | headline | competition | sources | published |", "|---|---|---|---|---|"]
for i, r in enumerate(rows[:80], 1):
    md.append(f"| {i} | {r['headline'][:110]} | {r['competition']} | {r['group_size']} | {(r['published'] or '')[:10]} |")
(out / "RADAR.md").write_text("\n".join(md) + "\n")
print("\n".join(md[:3])); print(f"wrote {out}/radar.json, RADAR.md")
