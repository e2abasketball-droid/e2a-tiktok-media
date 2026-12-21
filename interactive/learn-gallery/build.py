#!/usr/bin/env python3
"""E2A Learn V005 gallery: one private, self-contained HTML page of everything the V005 session produced.

    python3 interactive/learn-gallery/build.py [--out DIR] [--quality 72] [--max-mb 12]

Data are read from the real files (repo docs + the private project folder). Images are embedded as JPEG (quality ~72,
max ~1000 px wide). No video is embedded. The output contains stills from masters and private paths: it is a PRIVATE
build, never committed to this public repo (dist/ is git-ignored) and never published.
Status labels and "who reviewed" are shown on every card; nothing simulated is presented as finished.
"""
from __future__ import annotations

import argparse
import base64
import html
import io
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
DOCS = REPO / "docs" / "e2a-learn"
PF = Path("/mnt/project-files/E2A_LEARN")
V5 = PF / "V005"
PUBLIC = Path("/home/user/e2a-tiktok-media/template/public")

STATUSES = ["VALIDATED_AUTO", "PENDING_HUMAN_REVIEW", "READY_FOR_REVIEW", "PRODUCTION_CANDIDATE",
            "FUNCTIONAL_PROTOTYPE", "EXPERIMENT", "BLOCKED"]
AUTO, AI, NOHUMAN = "automatic", "AI review", "human: none yet"

esc = html.escape


# ----------------------------------------------------------------------------------------------------------------- io
def jload(p: Path):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def md_table(text: str, after: str | None = None, first_cell: str | None = None) -> list[list[str]]:
    """Rows of the first markdown table after the heading/line containing `after` (header and separator skipped)."""
    lines = text.splitlines()
    i = 0
    if after:
        i = next((k for k, l in enumerate(lines) if after in l), len(lines))
    while i < len(lines) and not lines[i].lstrip().startswith("|"):
        i += 1
    rows = []
    hdr = True
    while i < len(lines) and lines[i].lstrip().startswith("|"):
        cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
        if hdr:
            hdr = False
        elif not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            if first_cell is None or cells[0].startswith(first_cell):
                rows.append(cells)
        i += 1
    return rows


def md_inline(s: str) -> str:
    s = esc(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
    return s


class Images:
    def __init__(self, quality: int, scale: float = 1.0):
        self.q = quality
        self.scale = scale
        self.items: list[tuple[str, int]] = []
        self.missing: list[str] = []

    def uri(self, path: Path, w: int = 1000, maxh: int = 1600) -> str | None:
        path = Path(path)
        if not path.is_file():
            self.missing.append(str(path))
            return None
        im = Image.open(path)
        im.load()
        if im.mode in ("RGBA", "LA", "P"):
            im = im.convert("RGBA")
            bg = Image.new("RGB", im.size, (11, 28, 61))
            bg.paste(im, mask=im.split()[-1])
            im = bg
        else:
            im = im.convert("RGB")
        w = int(w * self.scale)
        maxh = int(maxh * self.scale)
        r = min(1.0, w / im.width, maxh / im.height)
        if r < 1.0:
            im = im.resize((max(1, round(im.width * r)), max(1, round(im.height * r))), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=self.q, optimize=True, progressive=True)
        data = buf.getvalue()
        self.items.append((str(path), len(data)))
        return "data:image/jpeg;base64," + base64.b64encode(data).decode()

    def tag(self, path: Path, alt: str, w: int = 1000, maxh: int = 1600, cls: str = "") -> str:
        u = self.uri(path, w, maxh)
        if not u:
            return f'<div class="missing">image not found: <code>{esc(str(path))}</code></div>'
        return f'<img loading="lazy" class="{cls}" src="{u}" alt="{esc(alt)}" title="{esc(str(path))}">'


def font_b64(p: Path) -> str | None:
    return base64.b64encode(p.read_bytes()).decode() if p.is_file() else None


def logo_uri() -> str | None:
    p = PUBLIC / "brand" / "e2a-logo-2026.png"
    if not p.is_file():
        return None
    im = Image.open(p).convert("RGBA")
    im.thumbnail((220, 220), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


# ------------------------------------------------------------------------------------------------------------- pieces
def badge(status: str) -> str:
    assert status in STATUSES, status
    return f'<span class="badge b-{status.lower()}">{status}</span>'


def card(title: str, statuses: list[str], reviewed: list[str], body: str, note: str = "", cls: str = "") -> str:
    rv = " · ".join(esc(r) for r in reviewed)
    st = "".join(badge(s) for s in statuses)
    nt = f'<p class="note">{note}</p>' if note else ""
    return (f'<article class="card {cls}"><div class="status-row">{st}</div><h3>{title}</h3>'
            f'<p class="rev">Reviewed by: {rv}</p>{nt}{body}</article>')


def kpi(value, label: str, sub: str = "") -> str:
    return (f'<div class="kpi"><div class="kv">{esc(str(value))}</div><div class="kl">{esc(label)}</div>'
            f'{f"<div class=ks>{esc(sub)}</div>" if sub else ""}</div>')


def table(head: list[str], rows: list[list[str]], raw: bool = False) -> str:
    th = "".join(f"<th>{esc(h)}</th>" for h in head)
    tr = "".join("<tr>" + "".join(f"<td>{c if raw else md_inline(c)}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tw"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def path_line(p) -> str:
    return f'<p class="path">Private path: <code>{esc(str(p))}</code></p>'


def section(sid: str, num: int, title: str, lead: str, body: str) -> str:
    return (f'<section id="{sid}" data-section="{sid}"><div class="sec-h"><span class="sec-n">{num:02d}</span>'
            f'<h2>{esc(title)}</h2></div><p class="lead">{lead}</p>{body}</section>')


def bars(counter: dict, total: int | None = None) -> str:
    total = total or max(counter.values() or [1])
    out = []
    for k, v in sorted(counter.items(), key=lambda kv: -kv[1]):
        pct = 100 * v / total
        out.append(f'<div class="bar"><span class="bl">{esc(str(k))}</span><span class="bt"><span class="bf" '
                   f'style="width:{pct:.1f}%"></span></span><span class="bv">{v}</span></div>')
    return '<div class="bars">' + "".join(out) + "</div>"


def mmss(s: float) -> str:
    return f"{int(s // 60)}:{s % 60:04.1f}"


# ----------------------------------------------------------------------------------------------------------- sections
def s1_summary(D) -> str:
    inv = D["inv"]
    vids = inv["videos"]
    sev = {"P0": 0, "P1": 0, "P2": 0, "P3": 0}
    vsev = {"P0": 0, "P1": 0, "P2": 0, "P3": 0}
    for v in vids:
        s = {k["severity"] for k in v["known_issues"]}
        for k in v["known_issues"]:
            sev[k["severity"]] = sev.get(k["severity"], 0) + 1
        for p in s:
            vsev[p] = vsev.get(p, 0) + 1
    versions = sum(len(v["extra"]["versions"]) for v in vids)
    hours = sum(v["duration_s"] or 0 for v in vids) / 3600
    in_cloud = sum(1 for v in vids if v["master_location"].startswith("project-folder"))
    changed = sum(1 for v in vids if v["extra"].get("changed_20dec"))
    qa = D["qa_all"]
    acad = D["academy"]
    bank = D["bank"]["counts"]
    kc = D["kindex"]["counts"]
    D["summary_numbers"] = {"videos": len(vids), "p0_videos": vsev["P0"], "p1_videos": vsev["P1"]}
    groups = [
        ("Library inventory", "inventory.json", [
            kpi(len(vids), "videos", f"E2AL-001..060 · {hours:.1f} h"),
            kpi(versions, "version folders", f"{changed} changed on 20 Dec"),
            kpi(vsev["P0"], "videos with a P0", f"{sev['P0']} P0 issues"),
            kpi(vsev["P1"], "videos with a P1", f"{sev['P1']} P1 issues"),
            kpi(in_cloud, "masters in project folder", f"{len(vids) - in_cloud} only on owner PC"),
        ], ["VALIDATED_AUTO", "PENDING_HUMAN_REVIEW"], [AUTO, NOHUMAN]),
        ("QC V005 on current versions", "qa/V005/", [
            kpi(qa["n_warn"], "warn + error findings", f"{qa['n_videos']} videos scanned"),
            kpi(16, "fixed on 20 Dec", "gone vs V004 (diff csv)"),
            kpi(9, "videos: double dribble TRUE", "11 plays"),
        ], ["VALIDATED_AUTO", "PENDING_HUMAN_REVIEW"], [AUTO, NOHUMAN]),
        ("Fixes", "fixes/V005/", [
            kpi(19, "A-DROPOUT audio candidates", "built in V005"),
            kpi(3, "SYS-7 caption candidates", "055 V5 · 056 V5 · 058 V6"),
            kpi(9, "P0 double-dribble lessons fixed", "data + props"),
            kpi(4, "P0 rendered candidates", "056 V6 · 060 V6 · 050 V5 · 059 V5"),
            kpi(5, "P0 BLOCKED", "masters on owner PC"),
        ], ["PRODUCTION_CANDIDATE", "PENDING_HUMAN_REVIEW"], [AUTO, AI + " (3 of 19 audio)", NOHUMAN]),
        ("New lessons", "E2AL-N01 / N02 / N03-N06", [
            kpi(2, "narrated pilots", "N01 3:45.7 · N02 4:39.3"),
            kpi(3, "ready for voice", "N03 · N05 · N06 (animatics)"),
            kpi(21, "new lessons planned", "19 PLANNED + 2 CANDIDATE"),
        ], ["PRODUCTION_CANDIDATE", "PENDING_HUMAN_REVIEW"], [AUTO, AI, NOHUMAN]),
        ("Academy", "academy/academy.json", [
            kpi(len(acad["levels"]), "levels", "Foundation · Intermediate · Advanced"),
            kpi(sum(len(l["modules"]) for l in acad["levels"]), "modules"),
            kpi(len(acad["lessons"]), "lessons placed", "60 masters + 21 new"),
            kpi(len(acad["gaps"]), "gaps documented"),
        ], ["READY_FOR_REVIEW"], [AUTO, AI, NOHUMAN]),
        ("Question bank & exams", "assessments/", [
            kpi(bank["total"], "questions", f"{len(bank['by_type'])} types"),
            kpi(bank["by_review"].get("AUTO_VALIDATED", 0), "AUTO_VALIDATED", "answer checked on play data"),
            kpi(bank["by_review"].get("COACH_REVIEW", 0), "COACH_REVIEW"),
            kpi(len(D["exams"]["exams"]), "exam blueprints", "L1 30 · L2 40 · L3 50 items"),
        ], ["VALIDATED_AUTO", "PENDING_HUMAN_REVIEW"], [AUTO, AI + " (60 sampled)", NOHUMAN]),
        ("Situations · learning system · platform · launch · review", "", [
            kpi(len(D["situations"]["situations"]), "interactive situations", "26 outcome plays"),
            kpi(kc["errors"], "errors in the library", f"{kc['errors_with_test']} with regression tests"),
            kpi(len(D["pipeline"]), "pipeline stages", "concept → human review"),
            kpi(len(D["platform_screens"]), "platform screens", "desktop + mobile"),
            kpi(6, "launch reel candidates", "12 fragments · 10 stories"),
            kpi(len(D["findings"]["findings"]), "independent review findings", "AI review, 0 P0"),
        ], ["FUNCTIONAL_PROTOTYPE", "READY_FOR_REVIEW"], [AUTO, AI, NOHUMAN]),
    ]
    out = []
    for title, src, ks, st, rv in groups:
        out.append(card(esc(title), st, rv, f'<div class="kpis">{"".join(ks)}</div>'
                        + (f'<p class="src">Source: <code>{esc(src)}</code></p>' if src else ""), cls="wide"))
    return '<div class="stack">' + "".join(out) + "</div>"


def lesson_meta(folder: Path) -> dict:
    m = {}
    try:
        m["dur"] = float(jload(folder / "qc" / "probe.json")["format"]["duration"])
    except Exception:
        m["dur"] = None
    try:
        t = (folder / "qc" / "loudness.txt").read_text()
        m["lufs"] = re.search(r"I:\s+(-?[\d.]+) LUFS", t).group(1)
        m["tp"] = re.search(r"Peak:\s+(-?[\d.]+) dBFS", t).group(1)
    except Exception:
        m["lufs"] = m["tp"] = "?"
    return m


def s2_lessons(D, I: Images) -> str:
    out = []
    specs = [
        ("E2AL-N01", "Give and Go: Pass and Cut", PF / "E2AL-N01_GIVE_AND_GO" / "V1", "E2AL-N01_Give_and_Go_V1",
         ["PRODUCTION_CANDIDATE", "READY_FOR_REVIEW"],
         "AI review verdict: <b>READY FOR OWNER REVIEW</b> (0 P0, 0 P1; P2 polish: the “HE STAYS BETWEEN” title covers the "
         "corner fill at 121.5–125 s, summary card dims the subtitles). 52 cues. 1,210 credits (owner-approved pilot).",
         ["N01_t122.5.jpg", "N01_t124.5.jpg"]),
        ("E2AL-N02", "Drive and Kick: Create and Use the Advantage", PF / "E2AL-N02_DRIVE_AND_KICK" / "V1",
         "E2AL-N02_Drive_and_Kick_V1", ["PRODUCTION_CANDIDATE", "PENDING_HUMAN_REVIEW"],
         "AI review verdict: <b class=red>NEEDS FIX (1 P1)</b>: at the quick check 259–266 s the “BASELINE OR MIDDLE?” title "
         "covers the weak-side corner player, the subject of the question. Fix = move the title / camera, re-render only "
         "that span, reuse the voice take, 0 credits. 69 cues.",
         ["N02_t261.0.jpg", "N02_t264.0.jpg"]),
    ]
    for lid, title, folder, stem, st, verdict, stills in specs:
        m = lesson_meta(folder)
        dur = mmss(m["dur"]) if m["dur"] else "?"
        body = (f'<div class="g2">{I.tag(folder / (stem + "_thumbnail.jpg"), lid + " thumbnail", 900)}'
                f'{I.tag(folder / "qc" / "contact_sheet.jpg", lid + " contact sheet", 1000)}</div>'
                f'<ul class="facts"><li>Duration <b>{dur}</b> (probe)</li><li>Loudness <b>{m["lufs"]} LUFS</b>, true peak '
                f'<b>{m["tp"]} dBTP</b> (target −14 ±1, ≤ −1)</li><li>Automated QC: plays validators PASS, learn_qa 0 error/high, '
                f'black 0, lane 3 s 0</li><li>{verdict}</li></ul>'
                f'<p class="cap">Review stills at the flagged moment:</p><div class="g2">'
                + "".join(I.tag(V5 / "REVIEW" / "lessons" / s, s, 700) for s in stills) + "</div>"
                + path_line(folder / (stem + ".mp4")))
        out.append(card(f"{lid} · {esc(title)}", st, [AUTO, AI, NOHUMAN + " (nobody has listened)"], body, cls="wide"))
    anim = []
    for n, t in (("N03", "Reading the Game: Space, Time and Advantage"), ("N05", "Triple Threat and the Catch"),
                 ("N06", "Guarding the Ball: Stance, Cushion and Containment")):
        f = V5 / "NEW_LESSONS" / "N03-N05" / n
        anim.append(card(f"E2AL-{n} · {esc(t)}", ["EXPERIMENT", "BLOCKED"], [AUTO, NOHUMAN],
                         I.tag(f / f"{n}_animatic_contact_sheet.jpg", n + " animatic", 900)
                         + '<p class="note">Animatic with placeholder timing (132 wpm). Final script READY_FOR_REVIEW, plays '
                           'VALIDATED_AUTO. Lesson BLOCKED: voice credits not approved (≈4,677 cr for the three).</p>'
                         + path_line(f)))
    return '<div class="stack">' + "".join(out) + '</div><h3 class="sub">Wave 2 · animatics (no voice)</h3><div class="grid">' + "".join(anim) + "</div>"


def s3_fixes(D, I: Images) -> str:
    out = ['<h3 class="sub">P0 · double dribble (FIBA 2024 Art. 24.1.3) · 9 lessons, 11 plays</h3>']
    p0 = (DOCS / "fixes/V005/P0/P0_DOUBLE_DRIBBLE.md").read_text()
    rows = md_table(p0, "## 2. Fix")
    out.append(table(["Lesson", "Play", "Player", "Held (play s)", "Merged live dribble", "Crossover", "Narration check"], rows))
    cands = [("056", "V6", "E2AL-056_DEFENDING_DHO/V6", "before_after_crops_159.6_337.4.jpg", ""),
             ("060", "V6", "E2AL-060_SCRAM_SWITCH_MISMATCH_DEFENSE/V6", "before_after_crops_190.9_192.6.jpg", ""),
             ("050", "V5", "E2AL-050_HORNS_OFFENSE/V5", "before_after_crops_181.1_182.8.jpg",
              "Coach point: the two-hand handoff 'present' is replaced by a fake with the dribble alive."),
             ("059", "V5", "E2AL-059_PRESS_INTO_HALFCOURT/V5", None,
              "Delivery INCOMPLETE: the 5 parts + .sha256 are in the folder, but JOIN_PARTS.txt, qc/, props and ENTREGA are only "
              "in /tmp/p0fix/deliver059_V5/ (project folder full).")]
    cc = []
    for n, v, rel, img, note in cands:
        body = (I.tag(PF / rel / "qc" / img, f"{n} before/after", 1000) if img
                else I.tag(V5 / "FIXES" / "P0" / "verify_050_059_master_crops.jpg", "059 master crops (before)", 1000))
        cc.append(card(f"E2AL-{n} {v} candidate", ["PRODUCTION_CANDIDATE", "PENDING_HUMAN_REVIEW"], [AUTO, NOHUMAN],
                       body + path_line(PF / rel), note=esc(note) if note else
                       "Changed GOPs only; frames outside the windows decode-identical; audio md5 identical."))
    out.append('<div class="grid">' + "".join(cc) + "</div>")
    blk = []
    for f, lab in (("E2AL-038_c9-drag_09-drag_pt3.25_before_after.jpg", "038 V2 · c9-drag"),
                   ("E2AL-031_screenmm_06-smm_pt2.05_before_after.jpg", "031 V2 · screenmm"),
                   ("E2AL-040_bscreen_07-ball_pt4.30_before_after.jpg", "040 V2 · bscreen"),
                   ("E2AL-025_reverse_09-contain_pt9.93_before_after.jpg", "025 V2 · reverse"),
                   ("E2AL-007_bl-empty_05-empty_pt2.74_before_after.jpg", "007 V4 · bl-empty")):
        blk.append(card(f"E2AL-{esc(lab)}", ["BLOCKED"], [AUTO, NOHUMAN],
                        I.tag(V5 / "FIXES" / "P0" / "stills_before_after" / f, lab, 900),
                        note="Data + props fixed and validated; master only on the owner PC → re-render recipe in "
                             "<code>fixes/V005/P0/RECIPES.md</code>. Still = same engine, before vs after props."))
    out.append('<h3 class="sub">P0 · BLOCKED (5): before/after stills from the data</h3><div class="grid">' + "".join(blk) + "</div>")
    out.append(path_line(V5 / "FIXES" / "P0" / "stills_before_after"))

    sys7 = (DOCS / "fixes/V005/SYS7_SHORT_TEXT_PROPOSALS.md").read_text()
    srows = md_table(sys7, "## Rendered candidates")
    out.append('<h3 class="sub">SYS-7 · short captions rewritten (3 rendered candidates; 37 proposals OK, 2 RETIME_REQUIRED)</h3>')
    out.append(table(["Video", "Base → candidate", "Captions changed", "Splice verify", "Outside windows different",
                      "Loudness", "Folder"], srows))
    sc = []
    for rel, n in (("E2AL-055_PRESS_BREAK_INBOUNDER/V5", "055 V5"), ("E2AL-056_DEFENDING_DHO/V5", "056 V5"),
                   ("E2AL-058_212_THREE_QUARTER_PRESS/V6", "058 V6")):
        q = PF / rel / "qc"
        imgs = sorted(q.glob("caption_*_before_top_after_bottom.jpg"),
                      key=lambda p: float(re.search(r"caption_([\d.]+)s", p.name).group(1)))[:2] if q.is_dir() else []
        sc.append(card(f"E2AL-{n} · captions", ["PRODUCTION_CANDIDATE", "PENDING_HUMAN_REVIEW"], [AUTO, NOHUMAN],
                       '<p class="cap">Before (top) / after (bottom)</p>'
                       + "".join(I.tag(p, p.name, 800) for p in imgs) + path_line(q),
                       note="Wordings are editorial: coach must confirm rule accuracy."))
    out.append('<div class="grid">' + "".join(sc) + "</div>")

    af = (DOCS / "fixes/V005/AUDIO_FIXES.md").read_text()
    arows = md_table(af, "## 2. All candidates built in V005")
    trows = [[r[0], r[1], r[2].replace("`", ""), r[3], r[5], r[6], r[7], r[11]] for r in arows if len(r) >= 12]
    out.append(f'<h3 class="sub">Audio · A-DROPOUT candidates ({len(trows)})</h3>')
    out.append(card("Music-bed holes filled under the narration (voice untouched)", ["PRODUCTION_CANDIDATE", "PENDING_HUMAN_REVIEW"],
                    [AUTO, AI + " (3 of 19: 004, 052, 060)", NOHUMAN + " (each folder has a 19 s before/after MP3)"],
                    table(["Video", "Base", "New folder", "Mode", "Dropouts", "LUFS", "TP", "Re-audit"], trows), cls="wide"))
    D["audio_count"] = len(trows)
    return "".join(out)


def s4_structure(D) -> str:
    a = D["academy"]
    les = {l["id"]: l for l in a["lessons"]}
    out = []
    lv = []
    for L in a["levels"]:
        mods = []
        for m in L["modules"]:
            chips = "".join(
                f'<span class="chip {"new" if les.get(x, {}).get("status") != "MASTER" else ""}" title="{esc(les.get(x, {}).get("title", ""))}">'
                f'{esc(x)}</span>' for x in m["lessons"])
            mods.append(f'<div class="mod"><div class="mn">{esc(m["id"])} · {esc(m["name"])}</div><div class="chips">{chips}</div></div>')
        lv.append(card(f'{esc(L["id"])} · {esc(L["name"])}', ["READY_FOR_REVIEW"], [AUTO, AI, NOHUMAN + " (coach)"],
                       f'<p class="note">{esc(L["objective"])}</p><p class="small">{L["masters"]} masters + {L["new_lessons"]} new · '
                       f'≈ {L["est_hours"]} h · final evaluation {esc(str(L["final_assessment"]))}</p>' + "".join(mods)))
    out.append('<div class="grid g3">' + "".join(lv) + "</div>")
    out.append('<p class="small legend"><span class="chip">E2AL-0NN</span> existing master · <span class="chip new">E2AL-NNN</span> new lesson (planned / candidate)</p>')
    svg = (DOCS / "academy/academy_graph.svg").read_text()
    svg = re.sub(r'<svg([^>]*?)\swidth="\d+"\s+height="\d+"', r'<svg\1 class="graph" preserveAspectRatio="xMinYMin meet"', svg, count=1)
    out.append(card("Prerequisite graph (academy_graph.svg)", ["READY_FOR_REVIEW"], [AUTO, AI, NOHUMAN],
                    f'<div class="svgwrap">{svg}</div><p class="small">Scroll sideways on a phone.</p>', cls="wide"))
    pl = [[p["id"], p["name"], p["audience"], str(len(p["steps"])), p.get("status", "")] for p in D["paths"]["paths"]]
    out.append(card(f"Learning paths ({len(pl)})", ["READY_FOR_REVIEW"], [AUTO, NOHUMAN],
                    table(["Id", "Path", "Audience", "Steps", "Status"], pl), cls="wide"))
    new = [[l["id"], l["title"], l["level"], l["category"], l["status"], l["module"]] for l in a["lessons"] if l["status"] != "MASTER"]
    out.append(card(f"The {len(new)} new lessons planned", ["READY_FOR_REVIEW"], [AUTO, AI + " (5 scripts read)", NOHUMAN],
                    table(["Id", "Title", "Level", "Cat.", "Status", "Module"], new)
                    + '<p class="note">AI review: N21 spec has a P1 rules point (FIBA Art. 29.2.2 shot clock after a late '
                      'frontcourt throw-in) to fix before narration.</p>', cls="wide"))
    gaps = [[g["level"], g["topic"], g["category"], g.get("proposed_lesson") or g.get("status", "—"), g["why"]] for g in a["gaps"]]
    out.append(card(f"Gaps ({len(gaps)})", ["READY_FOR_REVIEW"], [AUTO, NOHUMAN],
                    table(["Level", "Topic", "Cat.", "Lesson / status", "Why"], gaps), cls="wide"))
    return "".join(out)


def s5_situations(D, I: Images) -> str:
    out = []
    for s in D["situations"]["situations"]:
        ch = "".join(f'<li><span class="q q-{esc(c.get("quality", ""))}">{esc(c.get("quality", ""))}</span> {esc(c["label"])}</li>'
                     for c in s["choices"])
        lessons = sorted({x["lesson"] for x in s["lessons"]})
        st = ["FUNCTIONAL_PROTOTYPE", "PENDING_HUMAN_REVIEW"]
        note = ("AI review P1: at the decision frame (2.2 s) the cue in the prompt is not yet on screen; re-author at ≈2.5 s."
                if s["id"] == "pnr-blitz" else "Plays VALIDATED_AUTO; grades REVIEW_REQUIRED (coach).")
        out.append(card(f'{esc(s["title"])}', st, [AUTO, AI, NOHUMAN + " (coach)"],
                        I.tag(V5 / "INTERACTIVE" / "contact-sheets" / f'sheet-{s["id"]}.png', s["id"], 900)
                        + f'<p class="small">{esc(s["id"])} · {esc(s["level"])} · pause {s["pause_t"]} s · lessons {esc(", ".join(lessons))}</p>'
                        f'<p class="prompt">{esc(s["prompt"])}</p><ul class="choices">{ch}</ul>', note=esc(note)))
    shots = [("desktop-pnr-drop-decision.png", "Decision"), ("desktop-pnr-drop-outcome.png", "Outcome"),
             ("desktop-pnr-drop-compare.png", "Compare all"), ("mobile-pnr-drop-decision.png", "Mobile decision")]
    sh = "".join(f'<figure>{I.tag(V5 / "INTERACTIVE" / "screenshots" / f, c, 900, 1100)}<figcaption>{c}</figcaption></figure>'
                 for f, c in shots)
    return ('<div class="grid">' + "".join(out) + "</div>"
            + card("App screenshots (single-file player)", ["FUNCTIONAL_PROTOTYPE"], [AUTO + " (Playwright, 26 outcomes, 0 page errors)", AI, NOHUMAN],
                   f'<div class="g4">{sh}</div>' + path_line(V5 / "INTERACTIVE" / "e2a-learn-situations.html"), cls="wide"))


def s6_cert(D, I: Images) -> str:
    bank = D["bank"]
    qs = bank["questions"]
    picks = []
    for t in ["decision", "hotspot", "error_spot", "order", "multi", "diagram", "animation", "mcq"]:
        pool = [q for q in qs if q["type"] == t]
        if t == "mcq":
            pool = [q for q in pool if "rules" in (q.get("origin") or "") or q.get("competency") == "CMP-RULES"] or pool
        pool = sorted(pool, key=lambda q: (q.get("review") != "AUTO_VALIDATED", not (q.get("media") or {}).get("svg"), q["id"]))
        if pool:
            picks.append(pool[0])
    cards = []
    for q in picks:
        svg = (q.get("media") or {}).get("svg")
        media = ""
        if svg and (DOCS / "assessments" / svg).is_file():
            b = base64.b64encode((DOCS / "assessments" / svg).read_bytes()).decode()
            media = f'<img class="qsvg" loading="lazy" src="data:image/svg+xml;base64,{b}" alt="{esc(q["id"])}">'
        opts = []
        for o in q["options"]:
            mark = "✓" if o.get("correct") else "·"
            pos = f' <span class="small">(step {o["position"]})</span>' if q["type"] == "order" and o.get("position") else ""
            opts.append(f'<li class="{"ok" if o.get("correct") else ""}"><b>{mark}</b> {esc(o["text"])}{pos}</li>')
        st = ["VALIDATED_AUTO", "PENDING_HUMAN_REVIEW"] if q.get("review") == "AUTO_VALIDATED" else ["PENDING_HUMAN_REVIEW"]
        cards.append(card(f'<span class="qt">{esc(q["type"])}</span> {esc(q["stem"])}', st,
                          [AUTO + f' ({esc(q.get("review", ""))})', NOHUMAN + " (coach)"],
                          media + (f'<p class="small">{esc(q.get("context") or "")}</p>' if q.get("context") else "")
                          + f'<ol class="opts">{"".join(opts)}</ol><p class="small">{esc(q["id"])} · {esc(q["level"])} · '
                            f'{esc(q["competency"])} · difficulty {q["difficulty"]}</p>'
                          + (f'<p class="expl">{esc(q.get("explanation") or "")}</p>' if q.get("explanation") else "")))
    out = [f'<p class="disclaimer">{esc(bank["disclaimer"])}</p>',
           '<h3 class="sub">Sample questions, one per type</h3><div class="grid">' + "".join(cards) + "</div>"]
    ex = D["exams"]
    erows = []
    for e in ex["exams"]:
        p = e["pass"]
        cond = f'{p["overall_pct"]} % overall · each competency ≥ {p["competency_min_pct"]} %' + (
            f' · hard items ≥ {p["hard_items_min_pct"]} %' if p.get("hard_items_min_pct") else "")
        mix = " / ".join(f"{k} {int(v * 100)} %" for k, v in e["difficulty_mix"].items())
        erows.append([esc(e["id"]), esc(e["name"]), str(e["items"]), str(e["minutes"]), esc(mix), esc(cond),
                      esc(e.get("prerequisite") or "—")])
    out.append(card("The 3 exam blueprints (exams.json)", ["FUNCTIONAL_PROTOTYPE"], [AUTO, NOHUMAN],
                    table(["Id", "Name", "Items", "Min", "Difficulty mix", "Pass (PROPOSAL)", "Requires"], erows, raw=True)
                    + f'<p class="note">{esc(ex["status"])}</p>', cls="wide"))
    certs = "".join(f'<figure>{I.tag(V5 / "CERTIFICATIONS" / "certificates_demo" / L / "certificate.png", "DEMO certificate " + L, 900)}'
                    f'<figcaption>{L} · DEMO – NOT VALID · fictitious name</figcaption></figure>' for L in ("L1", "L2", "L3"))
    out.append(card("DEMO certificates", ["FUNCTIONAL_PROTOTYPE"], [AUTO, NOHUMAN],
                    f'<div class="g3i">{certs}</div><p class="note">Internal E2A evaluation; not an official title, federation '
                    f'licence or accreditation. Paying never guarantees a certificate.</p>'
                    + path_line(V5 / "CERTIFICATIONS" / "certificates_demo"), cls="wide"))
    scr = [("desktop_01_home.jpg", "Home"), ("desktop_03_question.jpg", "Question"), ("desktop_05_results.jpg", "Results"),
           ("desktop_07_verify.jpg", "Verify"), ("mobile_03_question.jpg", "Mobile question"),
           ("mobile_06_certificate.jpg", "Mobile certificate")]
    sh = "".join(f'<figure>{I.tag(V5 / "CERTIFICATIONS" / "screenshots" / f, c, 800, 1100)}<figcaption>{c}</figcaption></figure>'
                 for f, c in scr)
    out.append(card("Certify app screenshots", ["FUNCTIONAL_PROTOTYPE"], [AUTO + " (Playwright)", NOHUMAN],
                    f'<div class="g3i">{sh}</div>' + path_line(V5 / "CERTIFICATIONS" / "e2a-learn-certify.html"), cls="wide"))
    return "".join(out)


def s7_platform(D, I: Images) -> str:
    sc = V5 / "PLATFORM" / "screens"
    pick = [("integrated-desktop-01-home.png", "Home"), ("integrated-desktop-02-learn.png", "Learn"),
            ("integrated-desktop-03-level.png", "Level"), ("integrated-desktop-05-lesson-video.png", "Lesson (private-master placeholder)"),
            ("integrated-desktop-06-lesson-resources.png", "Lesson resources"), ("integrated-desktop-08-certifications.png", "Certifications"),
            ("integrated-desktop-09-exam.png", "Exam"), ("integrated-desktop-11-certificate.png", "DEMO certificate"),
            ("integrated-desktop-12-progress.png", "Progress"), ("integrated-mobile-01-home.png", "Mobile home"),
            ("integrated-mobile-05-lesson-video.png", "Mobile lesson"), ("integrated-mobile-09-exam.png", "Mobile exam")]
    sh = "".join(f'<figure>{I.tag(sc / f, c, 800, 1000)}<figcaption>{esc(c)}</figcaption></figure>' for f, c in pick)
    out = [card(f"Platform prototype · {len(pick)} of {len(D['platform_screens'])} screens", ["FUNCTIONAL_PROTOTYPE"],
                [AUTO + " (site build + UI tests)", NOHUMAN],
                f'<div class="g3i">{sh}</div><p class="note">DEMO data, fictitious user, no payments, video player shows a labelled '
                f'placeholder (masters are private).</p>' + path_line(sc), cls="wide")]
    mp = (DOCS / "platform/MEDIA_PREPARATION_9_2.md").read_text()
    host = md_table(mp, "## 3. Hosting")
    hrows = [[r[0], r[2], r[5]] for r in host]
    cost = md_table(mp, "## 4. Estimated")
    rec = mp.split("## 5. Recommendation", 1)[1].split("## Sources", 1)[0]
    recl = [md_inline(re.sub(r"^\d+\.\s*", "", l.strip())) for l in rec.splitlines() if re.match(r"^\d+\.", l.strip())]
    out.append(card("Media & hosting (MEDIA_PREPARATION_9_2.md)", ["READY_FOR_REVIEW"], [AUTO + " (ffprobe measurements)", NOHUMAN],
                    '<ul class="facts"><li>25 / 60 current masters in the project folder; <b>35 must be re-supplied from the owner PC</b> '
                    'before any upload.</li><li>Masters: H.264 High 1080p30, mean 8.3 Mbps, AAC mono; 21/25 full-range yuvj420p → '
                    'convert to tv-range BT.709.</li><li>Proposed HLS ladder 1080p/720p/480p ≈ 2.9 GB per hour of content.</li></ul>'
                    '<ol class="rec">' + "".join(f"<li>{l}</li>" for l in recl) + "</ol>"
                    + table(["Option", "Access control", "Verdict"], hrows)
                    + '<p class="cap">Estimated monthly cost (assumptions labelled in the doc)</p>'
                    + table(["Members", "Viewing", "Cloudflare Stream", "Bunny", "Mux", "S3+CloudFront", "R2+Worker"], cost), cls="wide"))
    cs = (DOCS / "platform/COMMERCIAL_STRUCTURE_9_4.md").read_text()
    tiers = md_table(cs, "## 2. Tiers")
    prods = md_table(cs, "## 1. Products")
    out.append(card("Commercial structure · prices TBD (owner decision)", ["FUNCTIONAL_PROTOTYPE", "READY_FOR_REVIEW"], [NOHUMAN],
                    table(["Product", "What it is", "Not included"], prods)
                    + table(["Tier", "Price", "Learn", "Practice", "Certification attempts", "Notes"], tiers)
                    + '<p class="note">A payment only creates LEARN / PRACTICE / CERT_ATTEMPT entitlements; it never buys a pass. '
                      'No payment provider, no published plans.</p>', cls="wide"))
    return "".join(out)


def s8_launch(D, I: Images) -> str:
    L = V5 / "LAUNCH"
    fr = {f["id"]: f for f in D["fragments"]["fragments"]}
    reels = []
    for d in sorted((L / "reels").glob("F*")):
        f = fr.get(d.name, {})
        qc = {}
        try:
            qc = jload(d / "qc.json")
        except Exception:
            pass
        verdict = qc.get("verdict") or qc.get("status") or ("PASS" if qc.get("pass") else "")
        reels.append(card(esc(d.name), ["PRODUCTION_CANDIDATE", "PENDING_HUMAN_REVIEW"], [AUTO + (f" (QC {esc(str(verdict))})" if verdict else ""), AI, NOHUMAN],
                          I.tag(d / "contact-sheet.png", d.name, 900)
                          + (f'<p class="small">{esc(str(f.get("lesson", "")))} · {esc(str(f.get("idea", f.get("title", ""))))}</p>' if f else "")
                          + path_line(d / (d.name + ".mp4"))))
    stories = "".join(f'<figure>{I.tag(p, p.stem, 360, 640)}<figcaption>{esc(p.stem)}</figcaption></figure>'
                      for p in sorted((L / "stories").glob("S*.png")))
    boards = "".join(f'<figure>{I.tag(p, p.stem, 1000)}<figcaption>{esc(p.stem)}</figcaption></figure>'
                     for p in sorted((L / "comparisons").glob("*_board.png")))
    cta = D["cta"]["groups"]
    ctah = "".join(f'<div class="ctag"><div class="mn">{esc(k.replace("_", " "))}</div><ul>'
                   + "".join(f"<li>{esc(' / '.join(x) if isinstance(x, list) else x)}</li>" for x in v) + "</ul></div>"
                   for k, v in cta.items())
    return ('<p class="disclaimer">Nothing here is published, scheduled or sent. All reel audio is existing master audio (0 credits).</p>'
            '<div class="grid">' + "".join(reels) + "</div>"
            + card("Story frames (10, 1080×1920)", ["READY_FOR_REVIEW"], [AUTO, NOHUMAN], f'<div class="g5">{stories}</div>' + path_line(L / "stories"), cls="wide")
            + card("Intro vs advanced comparison boards (3)", ["READY_FOR_REVIEW"], [AUTO, NOHUMAN], f'<div class="g3i">{boards}</div>' + path_line(L / "comparisons"), cls="wide")
            + card(f"CTA lines ({sum(len(v) for v in cta.values())})", ["READY_FOR_REVIEW"], [AI, NOHUMAN],
                   f'<p class="note">Positioning: {esc(D["cta"]["positioning"])} · AI review P2: the CTA implies the platform exists; '
                   f'owner must confirm before any use.</p><div class="ctas">{ctah}</div>', cls="wide"))


def s9_learning(D) -> str:
    errs = D["errors"]["errors"]
    from collections import Counter
    cat = Counter(e["category"] for e in errs)
    sev = Counter(e["severity"] for e in errs)
    kc = D["kindex"]["counts"]
    files = [[k, str(v["entries"]), v["schema"]] for k, v in D["kindex"]["files"].items()]
    pipe = [[r[0], re.sub(r"\*\*", "", r[1]), r[3], r[4]] for r in D["pipeline"]]
    return ('<div class="grid g2c">'
            + card(f"Error library · {kc['errors']} errors, {kc['errors_with_test']} with regression tests", ["VALIDATED_AUTO"],
                   [AUTO + " (knowledge suite)", NOHUMAN],
                   '<p class="cap">By category</p>' + bars(dict(cat)) + '<p class="cap">By severity</p>' + bars(dict(sev))
                   + f'<p class="small">{kc["errors_without_test"]} errors without a test yet.</p>')
            + card(f"Knowledge base · {kc['knowledge_entries']} entries + errors", ["VALIDATED_AUTO"], [AUTO, NOHUMAN],
                   table(["File", "Entries", "Schema"], files)
                   + '<p class="note">Every entry cites its source. Nothing here is an approval.</p>')
            + "</div>"
            + card(f"Lesson pipeline · {len(pipe)} stages (PIPELINE.md)", ["FUNCTIONAL_PROTOTYPE"], [AUTO, NOHUMAN],
                   table(["#", "Stage", "Kind", "Manual part"], pipe), cls="wide"))


def s10_quality(D) -> str:
    tests = [("template/learn/tools (QC, masters, regression)", "268"), ("tools/learn_assess (question bank)", "46"),
             ("tools/learn_situations", "29"), ("playbook", "66"), ("tools/learn_reels", "21"), ("tools/learn_launch", "6"),
             ("knowledge suite (learn_knowledge.py suite)", "194"), ("learn-site build", "29"), ("learn-site UI (Playwright)", "568"),
             ("learn-certify parity", "57"), ("learn-certify UI (Playwright)", "46"), ("learn-situations UI (Playwright)", "OK"),
             ("TypeScript tsc", "0 errors")]
    rv = md_table(D["review_md"], "## Summary")
    return (card("Test counts at integration", ["VALIDATED_AUTO"], [AUTO],
                 table(["Suite", "Passed"], [[a, b] for a, b in tests])
                 + '<p class="note">Counts reported by the coordinator at V005 integration (not re-run by this gallery build). '
                   'Tests passing is not coach or owner approval.</p>', cls="wide")
            + card("Independent review (REVIEW_REPORT.md, agent review)", ["READY_FOR_REVIEW"], [AI, NOHUMAN + " (nobody listened)"],
                   table(["Area", "Items reviewed", "P0", "P1", "P2", "P3", "Verdict"], rv)
                   + f'<p class="small">{len(D["findings"]["findings"])} findings with evidence in <code>review/V005/findings.json</code>.</p>', cls="wide"))


def s11_decisions(D) -> str:
    items = [
        ("Watch + listen to E2AL-N01 Give and Go V1", "READY_FOR_REVIEW", "AI review: ready for owner review (P2 polish only)."),
        ("Approve the N02 fix at 259–266 s", "PENDING_HUMAN_REVIEW", "Re-render only that span, reuse the voice take, 0 credits."),
        ("Voice credits for N03 / N05 / N06", "BLOCKED", "≈4,677 credits (estimate). Only the 2 pilots were approved."),
        ("Listen to the 19 A-DROPOUT audio candidates", "PENDING_HUMAN_REVIEW", "Each folder has a 19 s before/after MP3. Also 056 intro (C-056-2)."),
        ("Review the 4 P0 double-dribble candidates", "PRODUCTION_CANDIDATE", "056 V6, 060 V6, 050 V5 (coach: handoff fake), 059 V5."),
        ("Re-supply masters from the owner PC", "BLOCKED", "5 P0 re-renders (038, 031, 040, 025, 007) and 35 current masters needed for hosting."),
        ("Free space in the project folder", "BLOCKED", "Writes fail since 21:03Z; 059 V5 delivery incomplete."),
        ("SYS-7 caption wordings (055 V5, 056 V5, 058 V6) + 2 retimes in 054", "PENDING_HUMAN_REVIEW", "Coach confirms rule texts (055 throw-in)."),
        ("Prices, tiers, attempt policy, refunds, certificate validity", "READY_FOR_REVIEW", "All prices TBD; pass marks 75 % / 60 % are proposals."),
        ("Hosting provider", "READY_FOR_REVIEW", "Recommendation: Cloudflare Stream at launch; masters archived privately; never LFS."),
        ("Free demo lessons and launch material", "READY_FOR_REVIEW", "Primary demos 015 + 020; 6 reels, CTA lines: nothing published."),
        ("Coach review", "PENDING_HUMAN_REVIEW", "38 COACH_REVIEW bank items, 9 situation grades (pnr-blitz fix), N21 rules spec, academy placements."),
    ]
    li = "".join(f'<li class="dec">{badge(s)}<div><b>{esc(t)}</b><p class="small">{esc(n)}</p></div></li>' for t, s, n in items)
    return f'<ol class="decisions">{li}</ol>'


# ------------------------------------------------------------------------------------------------------------- page
CSS = r"""
:root{--navy:#0B1C3D;--navy2:#13284f;--gold:#C9A24D;--dgold:#A9842F;--white:#fff;--ink:#0B1C3D;--muted:#5b6780;--line:#e4e7ee;--bg:#f5f6f9;--red:#c0392b}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 Inter,"Inter",system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;overflow-x:hidden}
h1,h2,h3,.kv,.sec-n{font-family:Anton,"Anton",Impact,"Arial Narrow Bold","Helvetica Neue",sans-serif;font-weight:400;letter-spacing:.02em}
code{font:12px/1.4 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:#eef0f5;padding:1px 4px;border-radius:4px;word-break:break-all}
header.hero{background:var(--navy);color:#fff;padding:28px 20px 22px;border-bottom:4px solid var(--gold)}
.hero-in{max-width:1240px;margin:0 auto;display:flex;gap:20px;align-items:center;flex-wrap:wrap}
.hero img.logo{width:84px;height:auto}
.hero h1{margin:0;font-size:clamp(28px,5vw,48px);line-height:1.05;text-transform:uppercase}
.hero p{margin:6px 0 0;color:#d6dbe6;max-width:760px}
.hero .gold{color:var(--gold)}
.private{display:inline-block;margin-top:10px;background:var(--gold);color:var(--navy);font-weight:700;font-size:12px;padding:3px 10px;border-radius:999px;letter-spacing:.04em}
nav.toc{position:sticky;top:0;z-index:5;background:#fff;border-bottom:1px solid var(--line);overflow-x:auto;white-space:nowrap;-webkit-overflow-scrolling:touch}
nav.toc a{display:inline-block;padding:11px 12px;color:var(--navy);text-decoration:none;font-size:13px;font-weight:600}
nav.toc a:hover{color:var(--dgold)}
main{max-width:1240px;margin:0 auto;padding:8px 16px 60px}
section{padding:34px 0 10px;border-bottom:1px solid var(--line)}
.sec-h{display:flex;align-items:baseline;gap:12px}
.sec-n{color:var(--gold);font-size:28px}
h2{margin:0;font-size:clamp(24px,3.4vw,34px);text-transform:uppercase;color:var(--navy)}
h3{margin:4px 0 6px;font-size:19px;line-height:1.2;color:var(--navy)}
h3.sub{margin:26px 0 10px;font-size:20px;text-transform:uppercase}
.lead{color:var(--muted);max-width:900px;margin:6px 0 16px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,330px),1fr));gap:16px}
.grid.g3{grid-template-columns:repeat(auto-fill,minmax(min(100%,360px),1fr))}
.grid.g2c{grid-template-columns:repeat(auto-fill,minmax(min(100%,460px),1fr))}
.stack{display:grid;gap:16px}
.card{background:#fff;border:1px solid var(--line);border-radius:14px;padding:16px;min-width:0;box-shadow:0 1px 2px rgba(11,28,61,.05)}
.card.wide{margin:16px 0}
.card img{display:block;width:100%;height:auto;border-radius:8px;background:var(--navy);cursor:zoom-in;margin:6px 0}
.status-row{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:6px}
.badge{display:inline-block;font:700 10.5px/1 Inter,system-ui,sans-serif;letter-spacing:.05em;padding:5px 8px;border-radius:999px;border:1px solid transparent;white-space:nowrap}
.b-validated_auto{background:#e8f1ea;color:#1d5b2f;border-color:#bcd8c3}
.b-pending_human_review{background:#fff4dc;color:#7a5a12;border-color:#e9cf8f}
.b-ready_for_review{background:#e7ecf7;color:var(--navy);border-color:#c4cfe8}
.b-production_candidate{background:var(--navy);color:var(--gold)}
.b-functional_prototype{background:#eef0f5;color:#38445e;border-color:#d4d9e4}
.b-experiment{background:#f3ecfb;color:#5a3a86;border-color:#dccbef}
.b-blocked{background:#fbe9e7;color:var(--red);border-color:#f0c3bd}
.rev{margin:0 0 8px;font-size:12px;color:var(--muted)}
.note{font-size:13px;color:#38445e;background:#f7f4ea;border-left:3px solid var(--gold);padding:6px 10px;border-radius:4px}
.small{font-size:12.5px;color:var(--muted);margin:4px 0}
.cap{font-size:12px;font-weight:700;color:var(--dgold);text-transform:uppercase;letter-spacing:.06em;margin:10px 0 2px}
.path{font-size:12px;color:var(--muted);margin:8px 0 0}
.src{font-size:12px;color:var(--muted);margin:8px 0 0}
.red{color:var(--red)}
.kpis{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,170px),1fr));gap:10px}
.kpi{background:var(--navy);color:#fff;border-radius:12px;padding:12px 14px}
.kv{font-size:34px;line-height:1;color:var(--gold)}
.kl{font-weight:700;font-size:13px;margin-top:4px}
.ks{font-size:11.5px;color:#c9d0de;margin-top:2px}
.g2{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:10px}
.g3i{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,260px),1fr));gap:12px}
.g4{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,240px),1fr));gap:12px}
.g5{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(46%,170px),1fr));gap:10px}
figure{margin:0;min-width:0}figcaption{font-size:12px;color:var(--muted)}
.facts{padding-left:18px;margin:8px 0}.facts li{margin:3px 0}
.tw{overflow-x:auto;margin:8px 0;-webkit-overflow-scrolling:touch;max-width:100%}
table{border-collapse:collapse;width:100%;font-size:12.5px}
th{background:var(--navy);color:#fff;text-align:left;font-weight:600;padding:7px 8px;white-space:nowrap}
td{border-bottom:1px solid var(--line);padding:6px 8px;vertical-align:top;min-width:70px}
tr:nth-child(even) td{background:#fafbfd}
.mod{margin:8px 0}.mn{font-weight:700;font-size:13px;margin-bottom:4px}
.chips{display:flex;flex-wrap:wrap;gap:4px}
.chip{display:inline-block;font-size:11px;padding:2px 7px;border-radius:6px;background:#eef0f5;color:var(--navy);border:1px solid #d9deea}
.chip.new{background:#f7efd9;border-color:var(--gold);color:#6b5118}
.svgwrap{overflow-x:auto;max-width:100%;border-radius:8px;-webkit-overflow-scrolling:touch}
.svgwrap svg.graph{display:block;width:100%;min-width:1100px;height:auto}
.prompt{font-weight:600;margin:6px 0}
.choices,.opts{padding-left:18px;margin:6px 0;font-size:13.5px}
.q{display:inline-block;font-size:10.5px;font-weight:700;text-transform:uppercase;padding:1px 6px;border-radius:4px;background:#eef0f5}
.q-best{background:#e8f1ea;color:#1d5b2f}.q-good{background:#e7ecf7}.q-poor{background:#fbe9e7;color:var(--red)}
.opts li.ok{color:#1d5b2f}
.qt{display:inline-block;font:700 11px Inter,system-ui,sans-serif;background:var(--gold);color:var(--navy);padding:2px 7px;border-radius:4px;vertical-align:middle;text-transform:uppercase}
.qsvg{background:#fff!important;cursor:default!important}
.expl{font-size:13px;color:#38445e}
.disclaimer{background:var(--navy);color:#fff;padding:10px 14px;border-radius:10px;font-size:13.5px;border-left:4px solid var(--gold)}
.bars{display:grid;gap:5px;margin:6px 0}
.bar{display:grid;grid-template-columns:92px 1fr 34px;align-items:center;gap:8px;font-size:12.5px}
.bt{background:#eef0f5;border-radius:4px;height:12px;overflow:hidden}.bf{display:block;height:100%;background:var(--gold)}
.bv{text-align:right;font-weight:700}
.ctas{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,260px),1fr));gap:12px}
.ctag ul{padding-left:18px;margin:4px 0;font-size:13.5px}
.rec li{margin:4px 0}
.decisions{list-style:none;padding:0;display:grid;gap:10px;counter-reset:d}
.dec{display:flex;gap:12px;align-items:flex-start;background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px 14px}
.dec .badge{flex:0 0 auto;margin-top:2px}.dec p{margin:2px 0 0}
.missing{font-size:12px;color:var(--red);background:#fbe9e7;padding:8px;border-radius:6px}
.legend{margin:10px 0}
footer{background:var(--navy);color:#c9d0de;font-size:12.5px;padding:22px 16px}
footer .in{max-width:1240px;margin:0 auto}
#lb{position:fixed;inset:0;background:rgba(5,12,28,.92);display:none;align-items:center;justify-content:center;z-index:50;padding:14px;cursor:zoom-out}
#lb.on{display:flex}#lb img{max-width:100%;max-height:100%;border-radius:6px}
@media (max-width:600px){body{font-size:14px}.card{padding:13px}.kv{font-size:28px}.dec{flex-direction:column}}
"""

JS = r"""
document.addEventListener('click',function(e){var lb=document.getElementById('lb');
 if(e.target.matches('.card img:not(.qsvg)')){lb.querySelector('img').src=e.target.src;lb.classList.add('on');}
 else if(e.target.closest('#lb')){lb.classList.remove('on');lb.querySelector('img').src='';}});
"""

SECTIONS = [
    ("summary", "Summary", "The V005 session in numbers, read from the real inventory, QC, fixes and build files."),
    ("lessons", "New lessons", "Two narrated pilot lessons (owner-approved credits) and three wave-2 lessons ready for voice."),
    ("fixes", "Corrected videos", "Before/after evidence for the P0 double-dribble fixes, SYS-7 captions and the A-DROPOUT audio candidates."),
    ("structure", "Library structure", "The academy: levels, modules, prerequisites, learning paths, the 21 planned lessons and the gaps."),
    ("interactive", "Interactive situations", "Decision training: the play stops, the learner chooses, the chosen outcome plays as a real animated branch."),
    ("certifications", "Certifications", "Internal E2A Basketball IQ evaluations: question bank samples, exam blueprints, DEMO certificates."),
    ("platform", "Platform", "Prototype screens, media/hosting recommendation and the commercial structure (prices TBD)."),
    ("launch", "Launch kit", "Free acquisition material: 9:16 reel candidates, story frames, comparison boards, CTA lines."),
    ("learning", "Continuous learning", "The error library, the knowledge base and the lesson pipeline that keeps past mistakes from coming back."),
    ("quality", "Quality & tests", "Automated test counts at integration and the independent AI review."),
    ("decisions", "Pending decisions", "What only the owner (or a coach) can decide. Nothing is approved or published until then."),
]


def load_data() -> dict:
    D = {
        "inv": jload(DOCS / "inventory/inventory.json"),
        "qa_all": jload(DOCS / "qa/V005/_ALL_FINDINGS.json"),
        "academy": jload(DOCS / "academy/academy.json"),
        "paths": jload(DOCS / "content/paths.json"),
        "bank": jload(DOCS / "assessments/bank.json"),
        "exams": jload(DOCS / "assessments/exams.json"),
        "situations": jload(REPO / "interactive/learn-situations/situations.json"),
        "errors": jload(DOCS / "knowledge/errors.json"),
        "kindex": jload(DOCS / "knowledge/index.json"),
        "findings": jload(DOCS / "review/V005/findings.json"),
        "review_md": (DOCS / "review/V005/REVIEW_REPORT.md").read_text(),
        "cta": jload(DOCS / "launch/cta_bank.json"),
        "fragments": jload(DOCS / "launch/fragments.json"),
    }
    D["pipeline"] = md_table((DOCS / "automation/PIPELINE.md").read_text(), "| # | Stage")
    if not D["pipeline"]:
        D["pipeline"] = md_table((DOCS / "automation/PIPELINE.md").read_text())
    sc = V5 / "PLATFORM" / "screens"
    D["platform_screens"] = sorted(sc.glob("*.png")) if sc.is_dir() else []
    return D


def build(quality: int, scale: float) -> tuple[str, Images]:
    D = load_data()
    I = Images(quality, scale)
    body = {
        "summary": s1_summary(D), "lessons": s2_lessons(D, I), "fixes": s3_fixes(D, I), "structure": s4_structure(D),
        "interactive": s5_situations(D, I), "certifications": s6_cert(D, I), "platform": s7_platform(D, I),
        "launch": s8_launch(D, I), "learning": s9_learning(D), "quality": s10_quality(D), "decisions": s11_decisions(D),
    }
    try:
        commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    except Exception:
        commit = "?"
    fonts = ""
    for fam, f in (("Anton", PUBLIC / "anton.woff2"), ("Inter", PUBLIC / "inter.woff2")):
        b = font_b64(f)
        if b:
            fonts += f"@font-face{{font-family:'{fam}';src:url(data:font/woff2;base64,{b}) format('woff2');font-display:swap}}"
    logo = logo_uri()
    toc = "".join(f'<a href="#{sid}">{i + 1:02d} {esc(t)}</a>' for i, (sid, t, _) in enumerate(SECTIONS))
    secs = "".join(section(sid, i + 1, t, esc(lead), body[sid]) for i, (sid, t, lead) in enumerate(SECTIONS))
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%MZ")
    legend = " ".join(badge(s) for s in STATUSES)
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>E2A Learn V005 · session gallery (private)</title>
<style>{fonts}{CSS}</style></head><body>
<header class="hero"><div class="hero-in">{f'<img class="logo" src="{logo}" alt="E2A Sports Academy logo">' if logo else ''}
<div><h1>E2A Learn <span class="gold">V005</span> · session gallery</h1>
<p>Everything the 21 Dec 2026 session produced for the two products, <b>LEARN</b> and <b>CERTIFICATIONS</b>.
Develop your Basketball IQ. Understand the game. Make better decisions.</p>
<span class="private">PRIVATE · NOT PUBLISHED · NO VIDEO IS OWNER-APPROVED</span></div></div></header>
<nav class="toc" aria-label="Sections">{toc}</nav>
<main>
<p class="small legend" style="margin-top:16px">Status labels: {legend}<br>“Reviewed by” says what checked each item: <b>automatic</b>
(validators, tests, QC scripts), <b>AI review</b> (Claude reading stills/data), <b>human</b> (owner/coach listening and viewing:
none yet anywhere). Automatic or AI review is never owner or coach approval.</p>
{secs}
</main>
<footer><div class="in">Built {now} from branch v005/gallery @ {esc(commit)} by <code>interactive/learn-gallery/build.py</code> ·
{len(I.items)} embedded images ({sum(b for _, b in I.items) / 1e6:.1f} MB JPEG) · 0 credits.
Private build: contains stills from unpublished masters and private paths. Do not publish or commit to the public repo.
{f'<br>Missing images: {len(I.missing)}' if I.missing else ''}</div></footer>
<div id="lb" role="dialog" aria-label="Image preview"><img alt=""></div>
<script>{JS}</script></body></html>"""
    return page, I


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE / "dist"))
    ap.add_argument("--quality", type=int, default=72)
    ap.add_argument("--max-mb", type=float, default=12.0)
    a = ap.parse_args(argv)
    q, scale = a.quality, 1.0
    for _ in range(6):
        page, I = build(q, scale)
        size = len(page.encode())
        if size <= a.max_mb * 1e6:
            break
        q, scale = max(55, q - 6), scale * 0.88
        print(f"  {size / 1e6:.2f} MB > {a.max_mb} MB: retry quality {q}, scale {scale:.2f}")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    f = out / "e2a-learn-v005-gallery.html"
    f.write_text(page, encoding="utf-8")
    manifest = {"file": str(f), "bytes": size, "quality": q, "scale": round(scale, 3), "images": len(I.items),
                "image_bytes": sum(b for _, b in I.items), "missing": I.missing,
                "sections": [s for s, _, _ in SECTIONS]}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1))
    print(f"wrote {f} · {size / 1e6:.2f} MB · {len(I.items)} images · quality {q} · missing {len(I.missing)}")
    for m in I.missing:
        print("  MISSING", m)
    return 0 if size <= a.max_mb * 1e6 else 1


if __name__ == "__main__":
    sys.exit(main())
