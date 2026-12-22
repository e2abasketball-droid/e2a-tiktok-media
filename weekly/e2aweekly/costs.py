"""Cost estimator (credits / money). Every number is labelled measured | estimate | unknown — nothing is invented.

Calibration (EP001, measured, template/weekly/episodes/ep001/LICENSES.md + QC_REPORT.md):
    voice 606 credits for a 1,214-character narration (tag included) → 0.4992 credits/char (eleven_v4, 1 take)
    music 615 credits for a 77 s instrumental bed → 7.99 credits/s
    STT (Scribe) 55 credits for 77.5 s
Prices (avatar $/s, image $, plan $/month) come from data/pricing.json (Team F) when present; otherwise "unknown".
Note: pricing.json lists eleven_v4 at 1 credit/char (public docs) but EP001 was billed 606 cr for ~1,214 chars; the measured
rate is used and the public rate is reported as `public_voice_credits_per_char` for comparison.
"""
from __future__ import annotations
import json
from pathlib import Path

from .models import DATA, ROOT

REPO = ROOT.parent
EP001 = {"voice_credits": 606, "music_credits": 615, "music_sec": 77.0, "stt_credits": 55, "stt_sec": 77.5}


def _ep001_chars() -> int:
    try:
        s = json.loads((REPO / "template/weekly/episodes/ep001/script.json").read_text())["lines"]
        tag = s[0][0].split(":", 1)[1].strip()
        return len(f"[{tag}] " + " ".join(l[1] for l in s))
    except Exception:
        return 1214


def calibration() -> dict:
    ch = _ep001_chars()
    return {"voice_credits_per_char": {"value": round(EP001["voice_credits"] / ch, 4), "basis": "measured", "from": f"EP001 606 cr / {ch} chars"},
            "music_credits_per_sec": {"value": round(EP001["music_credits"] / EP001["music_sec"], 3), "basis": "measured", "from": "EP001 615 cr / 77 s"},
            "stt_credits_per_sec": {"value": round(EP001["stt_credits"] / EP001["stt_sec"], 3), "basis": "measured", "from": "EP001 55 cr / 77.5 s"}}


def pricing() -> dict:
    p = DATA / "pricing.json"
    try:
        return json.loads(p.read_text()) if p.exists() else {}
    except Exception:
        return {}


def _records() -> list[dict]:
    pr = pricing()
    if isinstance(pr, dict): pr = pr.get("items") or pr.get("prices") or []
    return [r for r in pr if isinstance(r, dict)]


def _price(tool_contains: str, unit: str, plan: str | None = None) -> tuple[float | None, str]:
    """USD unit price from data/pricing.json records {tool, unit, unit_price_usd, plan, source_url, is_estimate}."""
    for r in _records():
        if tool_contains in str(r.get("tool", "")) and r.get("unit") == unit and (plan is None or r.get("plan") == plan):
            if isinstance(r.get("unit_price_usd"), (int, float)):
                return float(r["unit_price_usd"]), f"data/pricing.json {r.get('tool')} {r.get('plan', '')} ({r.get('checked_date', '?')})"
            return None, f"price unknown ({r.get('tool')}: {r.get('note') or 'not public'})"
    return None, "price unknown (not in data/pricing.json)"


def plan_record(plan: str) -> dict | None:
    return next((r for r in _records() if r.get("tool") == "elevenlabs" and r.get("unit") == "plan_month" and r.get("plan") == plan), None)


def V(value, basis, note=""):
    return {"value": value, "basis": basis if value is not None else "unknown", "note": note}


def estimate(narration_chars: int, duration_sec: float, avatar_sec: float = 0.0, images: int = 0, episodes_per_month: int = 4,
             new_music_per_episode: bool = True, plan_credit_budget: int | None = None, trial_hook_chars: int = 0,
             elevenlabs_plan: str | None = None, avatar_tool: str = "elevenlabs_avatar") -> dict:
    cal = calibration()
    voice = round(narration_chars * cal["voice_credits_per_char"]["value"])
    music = round(duration_sec * cal["music_credits_per_sec"]["value"]) if new_music_per_episode else 0
    stt = round(duration_sec * cal["stt_credits_per_sec"]["value"])
    trial = round(trial_hook_chars * cal["voice_credits_per_char"]["value"])
    credits_ep = voice + music + stt + trial
    av_price, av_src = _price(avatar_tool, "second")
    img_price, img_src = _price("image", "image")
    plan_eur, plan_src = _price("elevenlabs", "plan_month", elevenlabs_plan) if elevenlabs_plan else (None, "plan not given (user input)")
    rec = plan_record(elevenlabs_plan) if elevenlabs_plan else None
    if plan_credit_budget is None and rec and rec.get("credits_per_unit"):
        plan_credit_budget = int(rec["credits_per_unit"]); budget_src = f"{elevenlabs_plan} credits per data/pricing.json"
    else:
        budget_src = "user input"
    avatar_eur = round(avatar_sec * av_price, 2) if (av_price is not None and avatar_sec) else (0.0 if not avatar_sec else None)
    img_eur = round(images * img_price, 2) if (img_price is not None and images) else (0.0 if not images else None)
    per_ep = {
        "voice_credits": V(voice, "estimate", "chars × measured EP001 rate (one take; re-edits reuse it)"),
        "music_credits": V(music, "estimate", "seconds × measured EP001 rate" if new_music_per_episode else "bed reused"),
        "stt_credits": V(stt, "estimate", "Scribe connected to the TTS node can be 0 cr (EP001 note); upper bound"),
        "trial_hook_credits": V(trial, "estimate", "only if the trial uses a new hook line"),
        "total_credits": V(credits_ep, "estimate"),
        "avatar_usd": V(avatar_eur, "estimate" if avatar_eur is not None else "unknown", av_src if avatar_sec else "no avatar (series rule: no AI avatar)"),
        "images_usd": V(img_eur, "estimate" if img_eur is not None else "unknown", img_src if images else "free-licence photos"),
    }
    month = credits_ep * episodes_per_month
    pub = next((r.get("credits_per_unit") for r in _records() if r.get("tool") == "elevenlabs_tts_eleven_v4" and r.get("unit") == "character"), None)
    out = {"calibration": cal, "public_voice_credits_per_char": V(pub, "estimate", "data/pricing.json (public docs)"), "per_episode": per_ep,
           "per_month": {"episodes": episodes_per_month, "credits": V(month, "estimate"),
                         "plan_usd": V(plan_eur, "estimate" if plan_eur is not None else "unknown", plan_src)},
           "per_year": {"credits": V(month * 12, "estimate"), "plan_usd": V(round(plan_eur * 12, 2) if plan_eur is not None else None, "estimate")}}
    if plan_credit_budget is None:
        out["capacity"] = V(None, "unknown", "monthly ElevenLabs credit budget not given (user input: --plan-credits)")
    else:
        left = plan_credit_budget - month
        out["capacity"] = {"plan_credits_month": V(plan_credit_budget, "estimate", budget_src),
                           "remaining_after_weekly": V(left, "estimate"),
                           "episodes_affordable_per_month": V(plan_credit_budget // max(credits_ep, 1), "estimate")}
    return out


def table(est: dict) -> str:
    rows = [("item", "value", "basis", "note")]
    for k, v in est["per_episode"].items(): rows.append((f"episode.{k}", v["value"], v["basis"], v["note"]))
    rows.append(("month.credits", est["per_month"]["credits"]["value"], est["per_month"]["credits"]["basis"], f"{est['per_month']['episodes']} episodes"))
    rows.append(("month.plan_usd", est["per_month"]["plan_usd"]["value"], est["per_month"]["plan_usd"]["basis"], est["per_month"]["plan_usd"]["note"]))
    rows.append(("year.credits", est["per_year"]["credits"]["value"], est["per_year"]["credits"]["basis"], ""))
    cap = est["capacity"]
    if "value" in cap: rows.append(("capacity", cap["value"], cap["basis"], cap["note"]))
    else:
        for k, v in cap.items(): rows.append((f"capacity.{k}", v["value"], v["basis"], v["note"]))
    return "\n".join(["| " + " | ".join(str(x) for x in rows[0]) + " |", "|---|---|---|---|"] +
                     ["| " + " | ".join("unknown" if x is None else str(x) for x in r) + " |" for r in rows[1:]])
