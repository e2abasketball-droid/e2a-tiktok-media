#!/usr/bin/env python3
"""Build the E2A Weekly Control Center: one self-contained private HTML page from the versioned data.

  python3 weekly/dashboard/build_control_center.py --out /tmp/cc/index.html [--images DIR] [--demo-dir DIR]

Reads only local files (weekly/data, weekly/research, weekly/reports, fixtures). Nothing is invented: every block shows
its origin; fixture/demo data is labelled DEMO; hypotheses are labelled as hypotheses. Images (EP001 contact sheet, covers,
library renders) are optional and passed with --images because third-party photos never go in the public repo.
"""
from __future__ import annotations
import argparse, base64, html, json, subprocess, sys, tempfile
from pathlib import Path

W = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(W))


def J(rel, default=None):
    p = W / rel
    try:
        return json.loads(p.read_text())
    except Exception:
        return default


def md(rel):
    p = W / rel
    return p.read_text() if p.exists() else ""


def collect(demo_dir: Path | None):
    from e2aweekly import editorial, script, costs, hooks as H
    items = J("data/fixtures/ep001_items.json", []); claims = J("data/fixtures/ep001_claims.json", [])
    by = {}
    for c in claims: by.setdefault(c["news_id"], []).append(c)
    plan = editorial.plan(items, 8, by, window_end="2026-12-20")
    S = {it["news_id"]: it for it in items}
    rank = []
    for r in plan["ranked"]:
        it = r["item"]; cl = by.get(r["news_id"], [])
        rank.append({"id": r["news_id"], "headline": it["headline"], "competition": it.get("competition"),
                     "region": it.get("region"), "event_date": it.get("event_date"), "score": r.get("score"),
                     "gate": r.get("eligible"), "gate_reasons": r.get("gate_reasons", []), "bucket": r.get("bucket"),
                     "emotions": r.get("emotions", []), "contrib": (r.get("breakdown") or {}).get("contributions", {}),
                     "claims": [{"t": c["text"], "s": c["status"], "k": c["kind"]} for c in cl],
                     "source": it.get("primary_source")})
    order = plan["order"]["order"]
    stories = [dict(S[n], story_id=n, claims=[c for c in by.get(n, []) if c["status"] == "CONFIRMED"],
                    league=S[n].get("competition")) for n in order]
    sc = script.write(stories, "STANDARD", "ep901")
    fast = script.write(stories, "FAST", "ep901")
    legacy = script.write(stories, "STANDARD", "ep901", numbered=True)
    cands = H.candidates(stories, n=8)
    est = costs.estimate(sc["narration"]["characters"], sc["est_duration_sec"])
    qa = J("reports/ep001_v001_qa/QA_REPORT.json", {})
    return {
        "radar": rank, "order": order, "order_breakdown": plan["order"].get("breakdown"),
        "selection": {"mix": plan["selection"].get("mix"), "log": plan["selection"].get("log")},
        "script": sc, "script_fast": fast, "script_legacy": legacy, "hook_candidates": cands,
        "sources": J("data/sources/sources.json", []), "hooks": J("data/hooks/hooks.json", []),
        "humour": J("data/hooks/humour.json", []), "formulas": J("data/hooks/formulas.json", []),
        "connectives": J("data/hooks/connectives.json", {}).get("connectives", []),
        "studies": J("research/audience/studies.json", []), "rules": J("data/production_rules.json", []),
        "formats": J("research/competitors/formats.json", {}).get("formats", []), "presenter_tools": J("research/presenter/tools.json", []),
        "concepts": J("research/presenter/concepts.json", {}), "voice_styles": J("data/voice_styles.json", {}),
        "tools": J("research/tools/tools_catalog.json", {}).get("entries", []), "components": J("data/components.json", []),
        "experiments": J("data/experiments.json", {}).get("experiments", []),
        "learning": J("data/learning.json", {}).get("entries", []), "schedule": J("data/schedule.json", {}),
        "weights": J("data/editorial_weights.json", {}), "taxonomy": [c.get("name", c.get("id")) for c in
                                                                        J("data/taxonomy.json", {}).get("categories", [])],
        "qa": qa, "costs": est, "business": J("data/business_model.json", {}),
        "status_md": md("STATUS.md"), "findings_md": md("research/audience/FINDINGS.md"),
        "benchmark_md": md("research/competitors/BENCHMARK.md"), "presenter_md": md("docs/PRESENTER_GUIDELINES.md"),
        "monet_md": md("research/business/MONETISATION.md"),
    }


def img64(d: Path | None, name: str) -> str:
    if not d or not (d / name).exists(): return ""
    return "data:image/jpeg;base64," + base64.b64encode((d / name).read_bytes()).decode()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--images")
    ap.add_argument("--demo-dir"); a = ap.parse_args()
    data = collect(Path(a.demo_dir) if a.demo_dir else None)
    imgs = Path(a.images) if a.images else None
    data["img"] = {k: img64(imgs, f"{k}.jpg") for k in ["looks", "lib", "ep001_contact", "cov_a", "cov_b", "cov_c"]}
    page = (W / "dashboard" / "control_center.html").read_text()
    blob = json.dumps(data, ensure_ascii=False, default=str).replace("</", "<\\/")
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page.replace("/*__DATA__*/null", blob))
    print(f"wrote {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
