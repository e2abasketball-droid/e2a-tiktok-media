#!/usr/bin/env python3
"""E2A MDS v1 — editing profiles: load, validate, summarise.

Profiles live in motion-system/profiles/<id>.json (schema "mds-profile/1"). Other MDS tools (mds_select, mds_density,
mds_qc) read them through `load_profile()` so a rhythm change is one JSON edit.

Usage:
  python3 tools/mds/mds_profiles.py                 # validate all + one-line summary each
  python3 tools/mds/mds_profiles.py tactical        # detailed summary of one profile
  python3 tools/mds/mds_profiles.py --check         # exit 1 on any error (CI)
  python3 tools/mds/mds_profiles.py --json weekly   # dump resolved profile
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
PROFILE_DIR = ROOT / "motion-system" / "profiles"

TRANSITIONS = ["ball-wipe", "ball-match-cut", "through-player", "court-lines", "object-wipe", "shape-morph", "animated-mask",
               "speed-ramp", "whip-pan", "type-wipe", "real-to-3d", "photo-to-video", "tactical-to-real", "parallax",
               "layer-slide", "camera-3d", "seamless-zoom", "split-reveal", "light-reveal", "scoreboard-flip", "team-color",
               "logo-reveal", "silhouette", "map-to-place", "perspective-3d", "type-match-cut", "freeze-frame", "light-sweep",
               "texture-wipe", "loop-circle"]
TRANSITION_IDS = {f"tr.{t}" for t in TRANSITIONS}
SUBTITLE_STYLES = {"sports-minimal", "documentary-cinematic", "educational", "weekly-report", "kinetic-impact", "interview",
                   "commercial-premium", "emotional-storytelling"}
PERSONALITIES = {"calm", "standard", "punch"}
EASES = {"enter", "exit", "move", "calm", "punch", "settle", "linear"}  # = keys of EASE in template/src/mds/core/tokens.ts
DURS = {"micro", "quick", "std", "slow", "dramatic"}  # = keys of DUR in tokens.ts
ASPECTS = {"9:16", "16:9", "1:1", "4:5"}
MODULE_PREFIXES = {"tr", "ty", "sp", "ph", "3d", "sb", "au", "tc"}
INTENSITY = {"low", "medium", "high"}
REQUIRED = ["id", "name", "description", "aspects", "duration_s", "pacing", "motion", "density", "transitions", "subtitles",
            "typography", "photo", "three_d", "music", "sfx", "colour", "components", "never", "sources"]
# Owner hard limits that no profile may relax (CLAUDE.md).
MAX_SILENCE_S = 2.9
MAX_TACTICAL_OVERLAYS = 2


def profile_ids() -> list[str]:
    return sorted(p.stem for p in PROFILE_DIR.glob("*.json"))


def load_profile(pid_or_path: str) -> dict:
    p = pathlib.Path(pid_or_path)
    if not p.suffix:
        p = PROFILE_DIR / f"{pid_or_path}.json"
    if not p.exists():
        raise SystemExit(f"unknown profile '{pid_or_path}' (have: {', '.join(profile_ids())})")
    return json.loads(p.read_text())


def validate(p: dict, known_components: set[str] | None = None) -> tuple[list[str], list[str]]:
    """Return (errors, warnings). `known_components` = ids from motion-system/catalog/index.json when available."""
    E: list[str] = []
    W: list[str] = []
    pid = p.get("id", "?")
    for k in REQUIRED:
        if k not in p:
            E.append(f"{pid}: missing '{k}'")
    if E:
        return E, W
    if not set(p["aspects"]) <= ASPECTS:
        E.append(f"{pid}: unknown aspect in {p['aspects']}")
    lo, hi = p["duration_s"]
    if not 0 < lo <= hi:
        E.append(f"{pid}: duration_s must be [lo<=hi]")
    pac = p["pacing"]
    a, b = pac.get("avg_shot_s", [0, 0])
    if not 0 < a <= b:
        E.append(f"{pid}: pacing.avg_shot_s must be [lo<=hi] > 0")
    if pac.get("max_silence_s", 99) > MAX_SILENCE_S:
        E.append(f"{pid}: pacing.max_silence_s > {MAX_SILENCE_S} (owner rule)")
    m = p["motion"]
    if m.get("personality") not in PERSONALITIES:
        E.append(f"{pid}: motion.personality must be one of {sorted(PERSONALITIES)}")
    for role, e in m.get("ease", {}).items():
        if e not in EASES:
            E.append(f"{pid}: motion.ease.{role}='{e}' is not an EASE token")
    for d in m.get("durations", []):
        if d not in DURS:
            E.append(f"{pid}: motion.durations '{d}' is not a DUR token")
    if len(m.get("durations", [])) != 3:
        W.append(f"{pid}: motion.durations should list exactly 3 DUR tokens (3-durations rule)")
    if not 0.5 <= m.get("dur_scale", 1) <= 2:
        E.append(f"{pid}: motion.dur_scale out of 0.5..2")
    d = p["density"]
    if d.get("max_tactical_overlays", 0) > MAX_TACTICAL_OVERLAYS:
        E.append(f"{pid}: density.max_tactical_overlays > {MAX_TACTICAL_OVERLAYS} (owner rule)")
    if d.get("max_simultaneous_animated", 0) > 3:
        E.append(f"{pid}: density.max_simultaneous_animated > 3 (1/3 rule)")
    if d.get("max_elements_complex", 9) > d.get("max_simultaneous_animated", 0):
        E.append(f"{pid}: density.max_elements_complex must be <= max_simultaneous_animated")
    t = p["transitions"]
    al, fb = set(t.get("allowed", [])), set(t.get("forbidden", []))
    for x in al | fb | set(t.get("discouraged", [])):
        if x not in TRANSITION_IDS:
            E.append(f"{pid}: unknown transition id '{x}'")
    if al & fb:
        E.append(f"{pid}: transitions both allowed and forbidden: {sorted(al & fb)}")
    if not isinstance(t.get("per_minute_max"), (int, float)) or t["per_minute_max"] <= 0:
        E.append(f"{pid}: transitions.per_minute_max must be > 0")
    if p["subtitles"].get("style") not in SUBTITLE_STYLES:
        E.append(f"{pid}: subtitles.style '{p['subtitles'].get('style')}' unknown")
    if p["subtitles"].get("fallback") and p["subtitles"]["fallback"] not in SUBTITLE_STYLES:
        E.append(f"{pid}: subtitles.fallback unknown")
    if p["typography"].get("intensity") not in INTENSITY:
        E.append(f"{pid}: typography.intensity must be low|medium|high")
    sfx = p["sfx"]
    lo, hi = sfx.get("events_per_40s", [0, 0])
    if hi > 10:
        E.append(f"{pid}: sfx.events_per_40s max > 10 (Sound Design Standard ceiling)")
    if sfx.get("strong_impacts_max", 0) > 2:
        E.append(f"{pid}: sfx.strong_impacts_max > 2")
    if "sfx/e2a" not in sfx.get("library", ""):
        E.append(f"{pid}: sfx.library must be template/public/sfx/e2a/")
    for mod, ids in p["components"].items():
        if mod not in MODULE_PREFIXES:
            E.append(f"{pid}: components key '{mod}' not a module prefix")
        for c in ids:
            if not c.startswith(mod + "."):
                E.append(f"{pid}: component '{c}' listed under '{mod}'")
            if mod == "tr" and c not in TRANSITION_IDS:
                E.append(f"{pid}: component '{c}' not a known transition")
            if mod == "tr" and c in fb:
                E.append(f"{pid}: recommended transition '{c}' is forbidden")
            if known_components is not None and c not in known_components and mod != "tr":
                W.append(f"{pid}: component '{c}' not (yet) in the catalog")
    never = " ".join(p["never"]).lower()
    for must in ("bounce", "red", "silence"):
        if must not in never:
            E.append(f"{pid}: never-list must mention '{must}' (owner rule)")
    return E, W


def known_catalog_ids() -> set[str] | None:
    idx = ROOT / "motion-system" / "catalog" / "index.json"
    if not idx.exists():
        return None
    try:
        data = json.loads(idx.read_text())
        return {e["id"] for e in data.get("components", data if isinstance(data, list) else [])}
    except Exception:
        return None


def summary_line(p: dict) -> str:
    t, d, m = p["transitions"], p["density"], p["motion"]
    return (f"{p['id']:<16} {'/'.join(p['aspects']):<14} shot {p['pacing']['avg_shot_s'][0]}-{p['pacing']['avg_shot_s'][1]}s  "
            f"{m['personality']:<8} x{m['dur_scale']:<4} max{d['max_simultaneous_animated']} anim/{d['max_tactical_overlays']} tac  "
            f"tr {len(t['allowed'])} ok/{len(t['forbidden'])} no <= {t['per_minute_max']}/min  subs {p['subtitles']['style']}")


def detail(p: dict) -> str:
    L = [f"# {p['name']} ({p['id']})", p["description"], "",
         f"aspects {', '.join(p['aspects'])} · duration {p['duration_s'][0]}-{p['duration_s'][1]} s · framework {p.get('framework', '-')}",
         f"pacing: shots {p['pacing']['avg_shot_s']} s, max silence {p['pacing']['max_silence_s']} s",
         f"motion: {p['motion']['personality']} (ease {p['motion']['ease']}, DUR x{p['motion']['dur_scale']}, {p['motion']['durations']})",
         f"density: {p['density']}",
         f"transitions allowed: {', '.join(p['transitions']['allowed'])}",
         f"transitions forbidden: {', '.join(p['transitions']['forbidden'])}",
         f"budget: {p['transitions']['per_minute_max']}/min · subtitles {p['subtitles']['style']} · type {p['typography']['intensity']}",
         f"music: ducking {p['music']['ducking_db']} dB, swells <= {p['music']['swells_max']} · sfx {p['sfx']['events_per_40s']} per 40 s",
         "components: " + "; ".join(f"{k}: {', '.join(v)}" for k, v in p["components"].items() if v),
         "never: " + " | ".join(p["never"])]
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("profile", nargs="?")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    known = known_catalog_ids()
    ids = [a.profile] if a.profile else profile_ids()
    errs_all = 0
    for pid in ids:
        p = load_profile(pid)
        E, W = validate(p, known)
        errs_all += len(E)
        if a.json:
            print(json.dumps(p, indent=2))
            continue
        print(detail(p) if a.profile else summary_line(p))
        for e in E:
            print("  ERROR", e)
        for w in W:
            print("  warn ", w)
    if not a.json:
        print(f"{len(ids)} profile(s), {errs_all} error(s)")
    return 1 if errs_all else 0


if __name__ == "__main__":
    sys.exit(main())
