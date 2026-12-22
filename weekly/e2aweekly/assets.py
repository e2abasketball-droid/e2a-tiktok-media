"""Visual requirements, search terms, rights register and the rights gate (ARCHITECTURE gate 2).

    requirements(story)                -> [{kind, priority, reason, queries:{commons, openverse}, rights_needed}]
    make_asset(**fields)               -> register entry (schema `asset`), validated
    rights_gate(asset, event_date=None)-> {publishable, licence_class, attribution_required, share_alike, flags, reasons}
    gate_all(assets, event_dates)      -> summary for QA
    parse_licenses_md(text, story_of)  -> register entries from an EP001-style LICENSES.md
    credit_line(asset)                 -> burned-in credit text ("Paris 2024 (file) · Author / CC BY-SA 4.0")
Publishable licences: CC0, Public Domain, CC BY, CC BY-SA (attribution + share-alike note), OWNED, LICENSED with proof.
Anything else (NC, ND, all rights reserved, unknown, "fair use", social-media embeds) is blocked.
"""
from __future__ import annotations
import datetime as dt, re

from .models import new_id, validate

KINDS = ["player", "team", "game", "coach", "arena", "trophy", "celebration", "history", "map", "stat", "real_video"]
GENERATED = {"stat", "map"}          # drawn by E2A in Remotion: no third-party rights


def _year(story: dict) -> str:
    d = story.get("event_date") or story.get("publication_date") or ""
    return d[:4] if re.match(r"\d{4}", d) else ""


def requirements(story: dict) -> list[dict]:
    y = _year(story); teams = story.get("teams", []); players = story.get("players", [])
    comp = story.get("competition") or story.get("league") or ""
    text = " ".join([story.get("headline", "")] + [c.get("text", "") for c in story.get("claims", [])]).lower()
    cats = {c.lower() for c in story.get("category", [])}
    out = []
    def add(kind, prio, reason, terms):
        q = [t for t in terms if t.strip()]
        out.append({"kind": kind, "priority": prio, "reason": reason, "rights_needed": kind not in GENERATED,
                    "queries": {"commons": [f'{t} filetype:bitmap' for t in q], "openverse": [f'{t}&license=cc0,by,by-sa' for t in q]}})
    team = teams[0] if teams else ""
    for p in players[:2]:
        add("player", 1, f"{p} is named in the story", [f'"{p}" {team}', f'"{p}" {y}', f'"{p}" basketball'])
    if team:
        add("team", 2, "team context (no logos: trademarks)", [f'"{team}" {y} game', f'"{team}" players'])
    if any(c.get("kind") == "score" for c in story.get("claims", [])) or re.search(r"\d+-\d+|beat|win\b", text):
        add("game", 2, "game result", [f'"{team}" {comp} {y}', f'{comp} {y} game'])
    if "coach" in text:
        add("coach", 3, "coach mentioned", [f'"{team}" coach {y}'])
    if team:
        add("arena", 3, "safe fallback (venue photos rarely raise personality/jersey issues)", [f'"{team}" arena', f'{team} home arena'])
    if cats & {"title", "champion", "trophy"} or re.search(r"champion|title|trophy", text):
        add("trophy", 2, "title story", [f'{comp} trophy', f'{comp} {y} champions'])
        add("celebration", 3, "title celebration", [f'"{team}" celebration {y}'])
    if "record" in cats or re.search(r"record|history|all-time", text):
        add("history", 3, "record/history context", [f'{comp} history', f'"{team}" history'])
    if story.get("map") or (story.get("region") not in (None, "NBA", "WOMEN")):
        add("map", 4, "geography (drawn by E2A)", [])
    if story.get("stats") or re.search(r"\d", text):
        add("stat", 1, "numbers on screen (drawn by E2A)", [])
    add("real_video", 9, "only with a licence/owned footage — never third-party highlights", [])
    return out


# ───────────────────────────── register + gate
def licence_class(lic: str) -> str:
    l = (lic or "").strip().upper().replace("_", " ").replace("-", " ")
    l = re.sub(r"\s+", " ", l)
    if l in ("CC0", "CC0 1.0", "CC ZERO") or l.startswith("CC0"): return "CC0"
    if l.startswith("PD") or "PUBLIC DOMAIN" in l: return "PD"
    if "NC" in l.split() or "ND" in l.split() or "NONCOMMERCIAL" in l or "NODERIVS" in l: return "BLOCKED_NC_ND"
    if re.match(r"CC BY SA\b", l): return "CC_BY_SA"
    if re.match(r"CC BY\b", l): return "CC_BY"
    if l.startswith("OWNED") or l == "E2A": return "OWNED"
    if l.startswith("LICENSED") or l.startswith("LICENCED"): return "LICENSED"
    return "UNKNOWN"


def make_asset(**f) -> dict:
    a = {"schema_version": 1, "asset_id": f.pop("asset_id", None) or new_id("as", f.get("file", ""), f.get("source", "")),
         "kind": f.pop("kind", "photo"), "source": f.pop("source", "unknown"), "licence": f.pop("licence", "UNKNOWN"),
         "review_state": f.pop("review_state", "PENDING"), "watermark": f.pop("watermark", "unknown"),
         "restrictions": f.pop("restrictions", []), "flags": f.pop("flags", [])}
    a["attribution_needed"] = f.pop("attribution_needed", licence_class(a["licence"]) in ("CC_BY", "CC_BY_SA"))
    a.update(f)
    errs = validate("asset", a)
    if errs: raise ValueError(f"asset invalid: {errs}")
    return a


def _date(s):
    try:
        return dt.date.fromisoformat(str(s)[:10])
    except Exception:
        return None


def rights_gate(a: dict, event_date: str | None = None) -> dict:
    cls = licence_class(a.get("licence", "")); reasons, flags = [], list(a.get("flags", []))
    ok = cls in ("CC0", "PD", "CC_BY", "CC_BY_SA", "OWNED", "LICENSED")
    if not ok: reasons.append(f"licence '{a.get('licence')}' not publishable")
    if cls == "LICENSED" and not a.get("authorisation"):
        ok = False; reasons.append("LICENSED without proof of authorisation")
    if cls == "OWNED" and not (a.get("authorisation") or a.get("source", "").upper().startswith("E2A")):
        ok = False; reasons.append("OWNED without owner reference")
    attr = cls in ("CC_BY", "CC_BY_SA")
    if attr and not a.get("author"):
        ok = False; reasons.append("attribution required but author missing")
    if a.get("review_state") == "REJECTED":
        ok = False; reasons.append("rejected in review")
    if a.get("watermark") == "present":
        ok = False; reasons.append("watermark present")
    ev = _date(event_date or a.get("event_date"))
    ad = _date(a.get("date"))
    if a.get("kind", "photo") in ("photo", "cutout") and ev and (not ad or abs((ev - ad).days) > 1):
        flags.append("file_photo_label_needed")
    pt, ct = (a.get("pictured_team") or "").lower(), (a.get("current_team") or "").lower()
    if pt and ct and pt != ct: flags.append("other_club_jersey_risk")
    w, h = a.get("width"), a.get("height")
    if w and h and min(w, h) < 1080: flags.append("low_resolution")
    if a.get("watermark", "unknown") == "unknown" and a.get("kind", "photo") in ("photo", "cutout", "video"):
        flags.append("watermark_unknown")
    restr = " ".join(a.get("restrictions", [])).lower()
    handled = [f for f in flags if (f == "file_photo_label_needed" and "file" in restr) or
               (f == "other_club_jersey_risk" and ("jersey" in restr or "face" in restr))]
    flags = sorted(set(flags))
    return {"asset_id": a.get("asset_id"), "file": a.get("file"), "publishable": ok,
            "open_flags": [f for f in flags if f not in handled], "handled_flags": sorted(set(handled)), "licence_class": cls,
            "attribution_required": attr, "share_alike": cls == "CC_BY_SA",
            "share_alike_note": "Adapted image (crop/cut-out) is CC BY-SA too: credit + licence link in caption" if cls == "CC_BY_SA" else None,
            "flags": flags, "reasons": reasons}


def gate_all(assets: list[dict], event_dates: dict | None = None) -> dict:
    res = [rights_gate(a, (event_dates or {}).get(a.get("story_id"))) for a in assets]
    return {"total": len(res), "publishable": sum(r["publishable"] for r in res),
            "blocked": [r for r in res if not r["publishable"]], "flagged": [r for r in res if r["flags"]], "results": res,
            "status": "PASS" if all(r["publishable"] for r in res) else "FAIL"}


def credit_line(a: dict, place: str | None = None) -> str:
    y = (a.get("date") or "")[:4]
    lic = a.get("licence", "")
    head = ", ".join(x for x in [place, y] if x)
    if a.get("event_date") and a.get("date") and a["date"][:10] != a["event_date"][:10]:
        head = f"{head} (file)" if head else "(file)"
    return f"{head} · {a.get('author') or a.get('source')} / {lic}".strip(" ·")


# ───────────────────────────── EP001 LICENSES.md parser
def parse_licenses_md(text: str, story_of=None, event_dates: dict | None = None) -> list[dict]:
    """Table rows `| file | source file | author | licence | date | note |` + the Audio bullet list."""
    out = []
    for line in text.splitlines():
        if not line.startswith("|") or line.startswith("|---"): continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 6 or cells[0].lower().startswith("file in") or cells[3] in ("—", "Licence"): continue
        files = re.findall(r"img/[\w\-]+\.\w+", cells[0])
        if not files: continue
        note = cells[5]; low = (note + " " + cells[0]).lower()
        for fpath in files:
            sid = story_of(fpath) if callable(story_of) else (story_of or {}).get(fpath)
            flags = []
            if re.search(r"other club|bucks kit|valencia kit|another club", low): flags.append("other_club_jersey_risk")
            restr = []
            if "(file)" in low or "file photo" in low or "labelled" in low: restr.append("label as file photo with year")
            if "face" in low or "jersey masked" in low: restr.append("face crop / jersey masked")
            if "+cut" in cells[0]: restr.append("cut-out = adaptation, same licence")
            out.append(make_asset(kind="photo", file=fpath, story_id=sid, source="Wikimedia Commons", source_url=None,
                                  author=cells[2], licence=cells[3], date=cells[4], note=f"{cells[1]} · {note}",
                                  event_date=(event_dates or {}).get(sid), attribution=f"{cells[2]} / {cells[3]}",
                                  restrictions=restr, flags=flags, review_state="APPROVED"))
    audio = re.search(r"^Audio:[ \t]*\n((?:[-*].*(?:\n|$))+)", text, re.M)
    for l in (audio.group(1).splitlines() if audio else []):
        l = l.strip("- ").strip()
        if l.startswith("Narration"):
            out.append(make_asset(kind="voice", file="voice", source="ElevenLabs", licence="LICENSED", author="ElevenLabs (Nathaniel)",
                                  authorisation="E2A ElevenLabs plan; owner approval Nov 2026", note=l, review_state="APPROVED", watermark="none"))
        elif l.startswith("Music"):
            out.append(make_asset(kind="music", file="music", source="ElevenLabs Music", licence="LICENSED", author="ElevenLabs",
                                  authorisation="ElevenLabs plan terms [ASSUME: owner to confirm tier]" if "[ASSUME]" in l else "ElevenLabs plan terms",
                                  note=l, review_state="NEEDS_INFO" if "ASSUME" in l else "APPROVED", watermark="none"))
        elif l.startswith("SFX"):
            out.append(make_asset(kind="sfx", file="sfx", source="E2A Sound Design Library", licence="OWNED", author="E2A",
                                  authorisation="in-repo library (owned)", note=l, review_state="APPROVED", watermark="none"))
    return out
