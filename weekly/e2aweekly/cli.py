"""`python3 -m e2aweekly <command>` — local, offline commands. No network, no paid API, no scheduler, no publishing."""
from __future__ import annotations
import argparse, json, sys, tempfile
from pathlib import Path

from .models import ROOT, now

FIXTURE_PLAN = ROOT / "tests/fixtures/ep001_plan.json"
REPO = ROOT.parent


def _load(p):
    return json.loads(Path(p).read_text())


def _dump(obj, out=None):
    txt = json.dumps(obj, indent=1, ensure_ascii=False, default=str)
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True); Path(out).write_text(txt); print(f"wrote {out}")
    else:
        print(txt)


def _team_d(name):
    import importlib
    try:
        return importlib.import_module(f"e2aweekly.{name}")
    except ImportError as e:
        print(f"[skip] module e2aweekly.{name} not available ({e}); Team D step skipped", file=sys.stderr)
        return None


def cmd_status(a):
    from .orchestrator import Episode, schedule
    base = Path(a.base) if a.base else ROOT / "episodes"
    eps = sorted(p.name for p in base.glob("ep[0-9][0-9][0-9]") if (p / "state.json").exists()) if base.exists() else []
    rows = []
    for e in eps:
        ep = Episode.load(e, base); s = ep.state
        rows.append({"episode": e, "state": s["state"], "approvals": [x["gate"] for x in s["approvals"]], "steps": len(s["steps"]),
                     "costs": len(s["costs"])})
    sch = schedule()
    _dump({"episodes": rows, "schedule_enabled": sch.get("enabled", False), "schedule_status": sch.get("status")})
    return 0


def cmd_ingest(a):
    collect = _team_d("collect")
    if not collect: return 2
    data = Path(a.file).read_bytes()
    items = collect.parse_feed(data, {"source_id": a.source_id, "category": a.category} if a.source_id else None)
    _dump(items, a.out); return 0


def cmd_dedup(a):
    dedup = _team_d("dedup")
    if not dedup: return 2
    _dump(dedup.group(_load(a.items)), a.out); return 0


def cmd_verify(a):
    fc = _team_d("factcheck")
    if not fc: return 2
    items = _load(a.items); claims = _load(a.claims); by = {}
    for c in claims: by.setdefault(c["news_id"], []).append(c)
    res = []
    for it in items:
        ok, reasons = fc.gate(it, claims=by.get(it["news_id"], []))
        res.append({"news_id": it["news_id"], "headline": it["headline"], "selectable": ok, "reasons": reasons})
    _dump(res, a.out); return 0


def cmd_rank(a):
    ed = _team_d("editorial")
    if not ed: return 2
    items = _load(a.items); claims = _load(a.claims) if a.claims else []; by = {}
    for c in claims: by.setdefault(c["news_id"], []).append(c)
    p = ed.plan(items, a.n, by, window_end=a.window_end)
    _dump({"order": p["order"]["order"], "selected": [r["news_id"] for r in p["selection"]["selected"]],
           "rejected": p["selection"]["rejected"]}, a.out); return 0


def cmd_script(a):
    from . import script
    plan = _load(a.plan)
    s = script.write(plan["stories"], a.format or plan.get("format", "STANDARD"), plan.get("episode_id", "ep000"))
    _dump(s, a.out)
    if not s["traceability"]["ok"]: print("TRACEABILITY FAILED", file=sys.stderr); return 1
    return 0


def _assets(a, plan):
    from . import assets
    if getattr(a, "licenses", None):
        ev = {s["story_id"]: s.get("event_date") for s in plan["stories"]}
        return assets.parse_licenses_md(Path(a.licenses).read_text(), None, ev)
    return plan.get("assets", [])


def cmd_assets(a):
    from . import assets
    plan = _load(a.plan)
    req = {s["story_id"]: assets.requirements(s) for s in plan["stories"]}
    reg = _assets(a, plan)
    _dump({"requirements": req, "rights": assets.gate_all(reg) if reg else None}, a.out); return 0


def cmd_build_src(a):
    from . import episode
    plan = _load(a.plan); sc = _load(a.script)
    words = None
    if a.words:
        from .voice import load_words
        words = load_words(a.words)
    src, rep = episode.build_src_with_report({"episode": {"number": plan.get("number", "000"), "period": plan.get("period", {}).get("label", ""),
                                                          "slug": plan.get("episode_id")}, "stories": plan["stories"], "script": sc,
                                              "assets": _assets(a, plan), "words": words})
    _dump(src, a.out); print(json.dumps(rep, indent=1, ensure_ascii=False), file=sys.stderr); return 0


def cmd_qa(a):
    from . import qa
    plan = _load(a.plan) if a.plan else None
    reg = _assets(a, plan or {"stories": []}) if a.licenses else None
    rep = qa.run(a.master, a.props, plan, _load(a.script) if a.script else None, reg, a.out_dir)
    print(qa.to_markdown(rep))
    return 1 if rep["overall_auto"] == "FAIL" else 0


def cmd_costs(a):
    from . import costs
    chars = a.chars
    if a.script:
        chars = len(_load(a.script)["narration"]["paragraph"])
    e = costs.estimate(chars or 1214, a.duration, a.avatar_sec, a.images, a.episodes, not a.reuse_music, a.plan_credits,
                       elevenlabs_plan=a.elevenlabs_plan)
    print(costs.table(e)); return 0


def cmd_advance(a):
    from .orchestrator import Episode, GateError
    ep = Episode.load(a.episode, a.base)
    try:
        if a.approve:
            ep.approve(a.approve, a.approver or "", a.timestamp or "")
        if a.to:
            ep.transition(a.to, a.reason or "cli")
    except GateError as e:
        print(f"BLOCKED BY GATE: {e}", file=sys.stderr); return 3
    print(f"{a.episode}: {ep.current}"); return 0


def cmd_demo(a):
    """Full chain on fixtures. Team D steps run only if their modules import; every artefact is labelled DEMO."""
    from . import script, hooks, assets, episode, costs, qa
    from .orchestrator import Episode
    out = Path(a.out or tempfile.mkdtemp(prefix="e2aweekly_demo_")); out.mkdir(parents=True, exist_ok=True)
    log = []
    plan = _load(FIXTURE_PLAN)
    stories = plan["stories"]
    mods = {m: _team_d(m) for m in ("dedup", "taxonomy", "factcheck", "editorial")}
    if all(mods.values()) and (ROOT / "data/fixtures/ep001_items.json").exists():
        items = _load(ROOT / "data/fixtures/ep001_items.json"); claims = _load(ROOT / "data/fixtures/ep001_claims.json")
        groups = mods["dedup"].group(items); log.append(f"dedup: {len(items)} items → {len(groups)} groups")
        for it in items: it["category"] = it.get("category") or mods["taxonomy"].classify(it)
        by = {}
        for c in claims: by.setdefault(c["news_id"], []).append(c)
        gates = {it["news_id"]: mods["factcheck"].gate(it, claims=by.get(it["news_id"], []))[0] for it in items}
        log.append(f"factcheck gate: {sum(gates.values())}/{len(items)} selectable")
        p = mods["editorial"].plan(items, 8, by, window_end=plan["period"]["end"])
        order = p["order"]["order"]; log.append(f"editorial order: {len(order)} stories")
        S = {it["news_id"]: it for it in items}
        stories = [dict(S[n], story_id=n, claims=[c for c in by.get(n, []) if c["status"] == "CONFIRMED"],
                        league=S[n].get("competition")) for n in order]
    else:
        log.append("Team D modules/fixtures missing → using tests/fixtures/ep001_plan.json stories")
    sc = script.write(stories, "STANDARD", "ep901"); _dump(sc, out / "script.json")
    log.append(f"script: {sc['word_count']} words, ~{sc['est_duration_sec']} s, traceability {'OK' if sc['traceability']['ok'] else 'FAIL'}")
    opening = hooks.default_opening(stories, next((s["text"] for s in sc["segments"] if s["intent"] == "HOOK"), ""))
    var = hooks.ab_variants(opening, stories); _dump(var, out / "ab_variants.json")
    req = {s["story_id"]: assets.requirements(s) for s in stories}; _dump(req, out / "asset_requirements.json")
    src, rep = episode.build_src_with_report({"episode": {"number": "901", "period": "DEMO", "slug": "ep901"}, "stories": stories,
                                              "script": sc, "assets": []})
    _dump(src, out / "episode.src.json"); _dump(rep, out / "build_report.json")
    log.append(f"episode.src: {len(src['shots'])} shots, {len(src['sfx'])} SFX, pacing {rep['pacing']['status']}")
    ep = Episode("ep901", base=out / "episodes", jobs_log=out / "jobs.jsonl")
    for st in ["COLLECTING", "DEDUPLICATING", "VERIFYING", "READY_FOR_EDITORIAL"]: ep.transition(st, "demo")
    ep.approve("EDITORIAL_APPROVED", "DEMO (not a real approval)", now(), "demo-e2e fixture run")
    for st in ["EDITORIAL_APPROVED", "SCRIPTING", "SCRIPT_READY"]: ep.transition(st, "demo")
    log.append(f"orchestrator: {ep.current} (voice generation NOT run: needs VOICE_GENERATION approval + credits)")
    q = qa.run(None, None, {"stories": stories, "period": plan["period"]}, sc, None, out)
    log.append(f"QA (journalism only, no master): {q['overall_auto']}; human pending {q['human_pending']}")
    e = costs.estimate(sc["narration"]["characters"], sc["est_duration_sec"]); (out / "costs.md").write_text(costs.table(e))
    (out / "DEMO_README.txt").write_text("DEMO run on fixtures — not an episode, nothing generated, nothing published.\n" + "\n".join(log) + "\n")
    print("\n".join(log)); print(f"demo artefacts: {out}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="e2aweekly", description=__doc__)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("status"); p.add_argument("--base"); p.set_defaults(f=cmd_status)
    p = sp.add_parser("ingest"); p.add_argument("--file", required=True); p.add_argument("--source-id"); p.add_argument("--category", default="C"); p.add_argument("--out"); p.set_defaults(f=cmd_ingest)
    p = sp.add_parser("dedup"); p.add_argument("--items", required=True); p.add_argument("--out"); p.set_defaults(f=cmd_dedup)
    p = sp.add_parser("verify"); p.add_argument("--items", required=True); p.add_argument("--claims", required=True); p.add_argument("--out"); p.set_defaults(f=cmd_verify)
    p = sp.add_parser("rank"); p.add_argument("--items", required=True); p.add_argument("--claims"); p.add_argument("--n", type=int, default=8)
    p.add_argument("--window-end"); p.add_argument("--out"); p.set_defaults(f=cmd_rank)
    p = sp.add_parser("script"); p.add_argument("--plan", required=True); p.add_argument("--format", choices=["FAST", "STANDARD", "EXTENDED", "DEEP"]); p.add_argument("--out"); p.set_defaults(f=cmd_script)
    p = sp.add_parser("assets"); p.add_argument("--plan", required=True); p.add_argument("--licenses"); p.add_argument("--out"); p.set_defaults(f=cmd_assets)
    p = sp.add_parser("build-src"); p.add_argument("--plan", required=True); p.add_argument("--script", required=True); p.add_argument("--licenses")
    p.add_argument("--words"); p.add_argument("--out"); p.set_defaults(f=cmd_build_src)
    p = sp.add_parser("qa"); p.add_argument("--master"); p.add_argument("--props"); p.add_argument("--plan"); p.add_argument("--script"); p.add_argument("--licenses")
    p.add_argument("--out-dir"); p.set_defaults(f=cmd_qa)
    p = sp.add_parser("costs"); p.add_argument("--chars", type=int); p.add_argument("--script"); p.add_argument("--duration", type=float, default=77.5)
    p.add_argument("--avatar-sec", type=float, default=0.0); p.add_argument("--images", type=int, default=0); p.add_argument("--episodes", type=int, default=4)
    p.add_argument("--reuse-music", action="store_true"); p.add_argument("--plan-credits", type=int); p.add_argument("--elevenlabs-plan"); p.set_defaults(f=cmd_costs)
    p = sp.add_parser("advance"); p.add_argument("--episode", required=True); p.add_argument("--to"); p.add_argument("--approve"); p.add_argument("--approver")
    p.add_argument("--timestamp"); p.add_argument("--reason"); p.add_argument("--base"); p.set_defaults(f=cmd_advance)
    p = sp.add_parser("demo-e2e"); p.add_argument("--out"); p.set_defaults(f=cmd_demo)
    a = ap.parse_args(argv)
    return a.f(a)
