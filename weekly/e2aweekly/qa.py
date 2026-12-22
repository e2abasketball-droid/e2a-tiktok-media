"""Automated QA report (JSON + Markdown): JOURNALISM, RIGHTS, AUDIO, VISUAL, TECHNICAL, PUBLISH.

    run(master=None, props=None, plan=None, script=None, assets=None, out_dir=None) -> report dict
Each check: {id, area, level, status, evidence}. level ∈ auto | ai_review | journalistic_review | human_av_review |
publish_authorisation. status ∈ PASS | WARN | FAIL | NOT_RUN | PENDING (human items are ALWAYS PENDING: code never
signs off a human gate). Audio is analysed in ONE ffmpeg pass (ebur128 + silencedetect + astats) plus a 0.3 s tail read;
video in ONE low-res pass (scale=270, blackdetect + freezedetect).
"""
from __future__ import annotations
import datetime as dt, json, re, struct, subprocess
from pathlib import Path

from .models import ROOT, now
from .script import numbers_in, trace_check

REPO = ROOT.parent
SFX_ROOT = REPO / "template/public/sfx/e2a"
SAFE_TOP, SAFE_BOTTOM = 200, 1560
# text extents (px, top → bottom) per shot type, read from template/src/weekly/shots.tsx + kit.tsx (static layout table)
TEXT_Y = {"photo": (300, 1330), "counter": (640, 1100), "title": (300, 1100), "index": (520, 1400), "picks": (470, 1260),
          "rule": (600, 1180), "ladder": (470, 1300), "headline": (760, 1240), "statBig": (470, 1300), "streak": (470, 1200),
          "trio": (360, 1230), "stamp": (650, 1100), "score": (230, 1300), "passes": (400, 1200), "record": (430, 1300),
          "bigNum": (470, 1300), "map": (520, 1300), "montage": (520, 1300), "end": (520, 1450)}
CHROME_Y = {"captions": (1400, 1500), "credit": (1318, 1350), "story_header": (210, 330)}
BOUNCE_WORDS = ("bounce", "dribble", "ball_hit", "squeak", "crowd")


def _c(cid, area, level, status, evidence):
    return {"id": cid, "area": area, "level": level, "status": status, "evidence": evidence}


def _ff(args, timeout=600):
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout)


# ───────────────────────────── probes
def probe(path: str) -> dict:
    r = _ff(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate:format=duration,size,bit_rate",
             "-of", "json", path])
    return json.loads(r.stdout or "{}")


def audio_analysis(path: str) -> dict:
    err = _ff(["ffmpeg", "-nostats", "-hide_banner", "-i", path, "-vn", "-af",
               "ebur128=peak=true,silencedetect=noise=-50dB:d=2.9,astats=measure_perchannel=none", "-f", "null", "-"]).stderr
    s = err[err.rfind("Summary:"):]
    def f(pat, txt=s):
        m = re.search(pat, txt); return float(m.group(1)) if m else None
    sil = [(float(a), float(b)) for a, b in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", err)]
    tail = _ff(["ffmpeg", "-nostats", "-hide_banner", "-sseof", "-0.3", "-i", path, "-vn", "-af", "astats=measure_perchannel=none",
                "-f", "null", "-"]).stderr
    return {"integrated_lufs": f(r"I:\s+(-?[\d.]+) LUFS"), "true_peak_dbtp": f(r"Peak:\s+(-?[\d.]+) dBFS"), "lra": f(r"LRA:\s+([\d.]+) LU"),
            "sample_peak_db": f(r"Peak level dB: (-?[\d.]+|-inf)", err), "silences_over_2_9s": [{"end": e, "duration": d} for e, d in sil],
            "tail_rms_db": f(r"RMS level dB: (-?[\d.]+)", tail)}


def video_analysis(path: str) -> dict:
    err = _ff(["ffmpeg", "-nostats", "-hide_banner", "-i", path, "-an", "-vf",
               "scale=270:-2,blackdetect=d=0.1:pix_th=0.10,freezedetect=n=-50dB:d=1.5", "-f", "null", "-"]).stderr
    black = [{"start": float(a), "end": float(b)} for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", err)]
    fs = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", err)]
    fd = [float(x) for x in re.findall(r"freeze_duration: ([\d.]+)", err)]
    return {"black": black, "freezes": [{"start": a, "duration": d} for a, d in zip(fs, fd)]}


def faststart(path: str) -> dict:
    order = []
    with open(path, "rb") as fh:
        pos = 0
        while len(order) < 20:
            fh.seek(pos); h = fh.read(8)
            if len(h) < 8: break
            size, typ = struct.unpack(">I4s", h)
            if size == 1: size = struct.unpack(">Q", fh.read(8))[0]
            order.append(typ.decode("latin-1"))
            if size == 0: break
            pos += size
    ok = "moov" in order and "mdat" in order and order.index("moov") < order.index("mdat")
    return {"atoms": order, "faststart": ok}


# ───────────────────────────── sections
def journalism(plan, script) -> list[dict]:
    A = "JOURNALISM"
    if not plan:
        return [_c("J0", A, "auto", "NOT_RUN", "no episode plan (stories + claims) given")]
    stories = plan["stories"]; out = []
    used = {c for s in (script or {}).get("segments", []) for c in s.get("claim_ids", [])}
    claims = [c for s in stories for c in s.get("claims", []) if not used or c["claim_id"] in used]
    bad = [c["claim_id"] for c in claims if c["status"] != "CONFIRMED" and not (c["status"] == "RUMOR")]
    out.append(_c("J1", A, "auto", "FAIL" if bad else "PASS", f"{len(claims)} claims used; not CONFIRMED: {bad or 'none'}"))
    nosrc = [c["claim_id"] for c in claims if not (c.get("primary_source") or c.get("evidence"))]
    out.append(_c("J2", A, "auto", "FAIL" if nosrc else "PASS", f"claims without source: {nosrc or 'none'}"))
    p = plan.get("period") or {}
    try:
        a, b = dt.date.fromisoformat(p["start"]), dt.date.fromisoformat(p["end"])
        outw = [s["story_id"] for s in stories if s.get("event_date") and not (a <= dt.date.fromisoformat(s["event_date"][:10]) <= b)]
        nod = [s["story_id"] for s in stories if not s.get("event_date")]
        out.append(_c("J3", A, "auto", "FAIL" if outw else ("WARN" if nod else "PASS"),
                      f"window {a}..{b}; outside: {outw or 'none'}; no date: {nod or 'none'}"))
    except Exception as e:
        out.append(_c("J3", A, "auto", "NOT_RUN", f"period missing/invalid: {e}"))
    rum = [s["story_id"] for s in stories if any(c["status"] == "RUMOR" and (not used or c["claim_id"] in used) for c in s["claims"])
           and not s.get("rumor_label")]
    out.append(_c("J4", A, "auto", "FAIL" if rum else "PASS", f"rumour claims without on-screen RUMOR label: {rum or 'none'}"))
    hv = []
    for s in stories:
        hn = numbers_in(s.get("headline", "")) - {1}
        cn = set().union(*[numbers_in(c.get("spoken") or c["text"]) | numbers_in(c["text"]) | _vals(c.get("value")) for c in s["claims"]] or [set()])
        if hn - cn: hv.append({"story": s["story_id"], "headline": s.get("headline"), "unsupported": sorted(hn - cn)})
    out.append(_c("J5", A, "auto", "FAIL" if hv else "PASS", f"headline numbers ⊆ claim numbers; violations: {hv or 'none'}"))
    if script:
        tc = trace_check(script["segments"], stories)
        out.append(_c("J6", A, "ai_review", "PASS" if tc["ok"] else "FAIL", f"script traceability: {tc['violations'] or 'all numbers/names traced'}"))
    out.append(_c("J7", A, "journalistic_review", "PENDING", "editor re-reads every on-screen/voice fact against SOURCES.md"))
    return out


def _vals(v):
    out = set()
    if isinstance(v, bool) or v is None: return out
    if isinstance(v, (int, float)): return {v}
    if isinstance(v, str): return numbers_in(v)
    for x in (v.values() if isinstance(v, dict) else v if isinstance(v, list) else []): out |= _vals(x)
    return out


def rights(props, assets) -> list[dict]:
    A = "RIGHTS"; out = []
    if assets is None:
        out.append(_c("R1", A, "auto", "NOT_RUN", "no rights register given"))
    else:
        from .assets import gate_all
        vis = [a for a in assets if a.get("kind") in ("photo", "cutout", "video", "illustration", "logo")]
        g = gate_all(vis)
        flags = sorted({f for r in g["results"] for f in r["open_flags"]})
        handled = sorted({f for r in g["results"] for f in r["handled_flags"]})
        out.append(_c("R1", A, "auto", g["status"] if g["blocked"] or not flags else "WARN",
                      f"{g['publishable']}/{g['total']} visual assets publishable; blocked: {[b['file'] for b in g['blocked']] or 'none'}; open flags: {flags or 'none'}; handled by label/crop: {handled or 'none'}"))
        prov = {a["kind"]: a for a in assets if a.get("kind") in ("voice", "music", "sfx")}
        miss = [k for k in ("voice", "music") if k not in prov]
        need = [k for k, a in prov.items() if a.get("review_state") == "NEEDS_INFO"]
        out.append(_c("R3", A, "auto", "FAIL" if miss else ("WARN" if need else "PASS"),
                      f"provenance recorded for {sorted(prov)}; missing: {miss or 'none'}; needs owner confirmation: {need or 'none'}"))
    if props:
        noc = [f"{i}:{s['type']}" for i, s in enumerate(props["shots"]) if s.get("img") and not s.get("credit")]
        out.append(_c("R2", A, "auto", "FAIL" if noc else "PASS", f"shots showing a photo without burned-in credit: {noc or 'none'}"))
        ids = [e["id"] for e in props.get("sfx", [])]
        missing = [i for i in ids if not (SFX_ROOT / f"{i}.flac").exists()]
        bounce = [i for i in ids if any(w in i.lower() for w in BOUNCE_WORDS)]
        out.append(_c("R4", A, "auto", "FAIL" if (missing or bounce) else "PASS",
                      f"{len(ids)} SFX from E2A library; missing files: {missing or 'none'}; bounce-like ids: {bounce or 'none'}"))
    else:
        out.append(_c("R2", A, "auto", "NOT_RUN", "no props"))
    out.append(_c("R5", A, "human_av_review", "PENDING", "owner: personality rights / editorial use of athlete photos, CC BY-SA caption attribution"))
    return out


def audio(master, aa) -> list[dict]:
    A = "AUDIO"
    if not master: return [_c("A0", A, "auto", "NOT_RUN", "no master file")]
    i, tp = aa["integrated_lufs"], aa["true_peak_dbtp"]
    out = [_c("A1", A, "auto", "PASS" if i is not None and -15 <= i <= -13 else "FAIL", f"integrated {i} LUFS (gate −14 ±1)"),
           _c("A2", A, "auto", "PASS" if tp is not None and tp <= -1.0 else "FAIL", f"true peak {tp} dBTP (gate ≤ −1)")]
    sil = aa["silences_over_2_9s"]
    out.append(_c("A3", A, "auto", "FAIL" if sil else "PASS", f"silences > 2.9 s (−50 dB): {sil or 'none'}"))
    sp = aa["sample_peak_db"]
    out.append(_c("A4", A, "auto", "FAIL" if sp is not None and sp >= -0.1 else "PASS", f"sample peak {sp} dBFS (clipping if ≥ −0.1)"))
    tr = aa["tail_rms_db"]
    out.append(_c("A5", A, "auto", "WARN" if tr is not None and tr > -35 else "PASS", f"last 0.3 s RMS {tr} dBFS (abrupt end if > −35)"))
    out.append(_c("A6", A, "human_av_review", "PENDING", "listen to the full master on phone speakers: voice clarity, music ducking, NO ball-bounce"))
    return out


def visual(master, va, props) -> list[dict]:
    A = "VISUAL"; out = []
    if master:
        out.append(_c("V1", A, "auto", "FAIL" if va["black"] else "PASS", f"black segments ≥ 0.1 s: {va['black'] or 'none'}"))
        fr = va["freezes"]
        out.append(_c("V2", A, "auto", "WARN" if fr else "PASS",
                      f"static holds > 1.5 s (freezedetect @270 px): {fr or 'none'} — intended holds (end card) need human confirmation"))
    else:
        out.append(_c("V1", A, "auto", "NOT_RUN", "no master"))
    if props:
        bad, unknown = [], []
        for k, s in enumerate(props["shots"]):
            rng = TEXT_Y.get(s["type"])
            y = s.get("y") or s.get("textY")
            if rng is None: unknown.append(s["type"]); continue
            lo, hi = (y, y) if isinstance(y, (int, float)) else rng
            if lo < SAFE_TOP or hi > SAFE_BOTTOM: bad.append(f"{k}:{s['type']}")
        chrome_bad = [k for k, (lo, hi) in CHROME_Y.items() if lo < SAFE_TOP or hi > SAFE_BOTTOM]
        st = "FAIL" if bad or chrome_bad else ("WARN" if unknown else "PASS")
        out.append(_c("V3", A, "auto", st, f"text y within {SAFE_TOP}–{SAFE_BOTTOM} (layout table from shots.tsx): outside {bad or 'none'}; unknown types {unknown or 'none'}"))
        caps = props.get("captions", [])
        short = [round(c["end"] - c["start"], 2) for c in caps if c["end"] - c["start"] < 0.6]
        out.append(_c("V4", A, "auto", "WARN" if short else "PASS",
                      f"{len(caps)} captions; {len(short)} shorter than 0.6 s (min {min(short) if short else '-'} s)"))
        lens = [round(s["end"] - s["start"], 2) for s in props["shots"]]
        tooshort = [x for x in lens if x < 0.35]; long_ = [x for x in lens if x > 4.5]
        out.append(_c("V5", A, "auto", "FAIL" if tooshort else ("WARN" if long_ else "PASS"),
                      f"{len(lens)} shots, mean {sum(lens) / len(lens):.2f} s, min {min(lens)} s, max {max(lens)} s; <0.35 s: {len(tooshort)}; >4.5 s: {long_ or 'none'}"))
    else:
        out.append(_c("V3", A, "auto", "NOT_RUN", "no props"))
    out.append(_c("V6", A, "human_av_review", "PENDING", "contact sheet + phone-size review: doubled players, jerseys, legibility, file-photo labels"))
    return out


def technical(master, pr, props, fs) -> list[dict]:
    A = "TECHNICAL"
    if not master: return [_c("T0", A, "auto", "NOT_RUN", "no master")]
    v = next((s for s in pr.get("streams", []) if s["codec_type"] == "video"), {})
    a = next((s for s in pr.get("streams", []) if s["codec_type"] == "audio"), {})
    fps = v.get("r_frame_rate", "0/1"); n, d = (int(x) for x in fps.split("/")); fps_v = n / d if d else 0
    dur = float(pr.get("format", {}).get("duration", 0)); size = int(pr.get("format", {}).get("size", 0))
    out = [_c("T1", A, "auto", "PASS" if (v.get("width"), v.get("height")) == (1080, 1920) else "FAIL", f"{v.get('width')}×{v.get('height')}"),
           _c("T2", A, "auto", "PASS" if abs(fps_v - 30) < 0.01 else "FAIL", f"{fps_v:g} fps"),
           _c("T3", A, "auto", "PASS" if v.get("codec_name") == "h264" and a.get("codec_name") == "aac" else "FAIL",
              f"video {v.get('codec_name')} / audio {a.get('codec_name')}")]
    if props:
        diff = abs(dur - props["durationSec"])
        out.append(_c("T4", A, "auto", "PASS" if diff <= 0.2 else "WARN", f"file {dur:.3f} s vs props {props['durationSec']} s (Δ {diff:.3f})"))
    else:
        out.append(_c("T4", A, "auto", "NOT_RUN", f"file {dur:.3f} s; no props"))
    mb = size / 1e6
    out.append(_c("T5", A, "auto", "PASS" if mb <= 250 else "WARN", f"{mb:.1f} MB ({8 * size / max(dur, 0.001) / 1e6:.1f} Mb/s)"))
    out.append(_c("T6", A, "auto", "PASS" if fs["faststart"] else "WARN", f"top-level atoms {fs['atoms'][:6]} (moov before mdat = faststart)"))
    return out


def run(master: str | None = None, props: dict | str | None = None, plan: dict | None = None, script: dict | None = None,
        assets: list[dict] | None = None, out_dir: str | None = None) -> dict:
    if isinstance(props, (str, Path)): props = json.loads(Path(props).read_text())
    checks = []
    checks += journalism(plan, script)
    checks += rights(props, assets)
    aa = audio_analysis(master) if master else None
    checks += audio(master, aa)
    va = video_analysis(master) if master else None
    checks += visual(master, va, props)
    pr = probe(master) if master else {}
    checks += technical(master, pr, props, faststart(master) if master else {})
    checks.append(_c("P1", "PUBLISH", "publish_authorisation", "PENDING", "explicit owner order in the thread; trial version (same voice take) prepared"))
    auto = [c for c in checks if c["status"] in ("PASS", "WARN", "FAIL")]
    overall = "FAIL" if any(c["status"] == "FAIL" for c in auto) else ("WARN" if any(c["status"] == "WARN" for c in auto) else "PASS")
    rep = {"schema": "e2a-weekly/qa_report/v1", "generated_at": now(), "master": master, "overall_auto": overall,
           "human_pending": [c["id"] for c in checks if c["status"] == "PENDING"],
           "counts": {s: sum(c["status"] == s for c in checks) for s in ("PASS", "WARN", "FAIL", "NOT_RUN", "PENDING")},
           "measurements": {"audio": aa, "video": va}, "checks": checks,
           "verdict": "BLOCKED" if overall == "FAIL" else "AWAITING HUMAN REVIEW (never auto-approved)"}
    if out_dir:
        o = Path(out_dir); o.mkdir(parents=True, exist_ok=True)
        (o / "QA_REPORT.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False))
        (o / "QA_REPORT.md").write_text(to_markdown(rep))
    return rep


def to_markdown(rep: dict) -> str:
    L = [f"# QA report — {Path(rep['master']).name if rep.get('master') else 'episode'}", "",
         f"Generated {rep['generated_at']} · automatic result **{rep['overall_auto']}** · verdict: {rep['verdict']}",
         f"Counts: {rep['counts']}", "", "| id | area | level | status | evidence |", "|---|---|---|---|---|"]
    for c in rep["checks"]:
        L.append(f"| {c['id']} | {c['area']} | {c['level']} | {c['status']} | {str(c['evidence']).replace('|', '/')} |")
    L += ["", f"Human items pending: {', '.join(rep['human_pending'])}"]
    return "\n".join(L) + "\n"
