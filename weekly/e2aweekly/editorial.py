"""Editorial engine: factor scoring (0–100), verification hard gate, diversity-aware selection, narrative order.

Weights live in ``data/editorial_weights.json`` and are HYPOTHESES until analytics validate them.
The verification gate is absolute: a story that fails ``factcheck.gate`` is never selectable, whatever its score.
"""
from __future__ import annotations

import datetime as _dt
import itertools
import json
from functools import lru_cache
from pathlib import Path

from . import dedup, factcheck, taxonomy
from .models import DATA

WEIGHTS_PATH = DATA / "editorial_weights.json"
BUCKETS = ("NBA", "EUROPE", "INTERNATIONAL_WOMEN", "CURIOSITIES_TACTICAL")
_CURIO_TACT = {"curiosities", "tactical", "surprising_plays", "innovation", "rule_changes"}
_CAT_Q = {"A": 1.0, "B": 0.9, "C": 0.7, "D": 0.5, "E": 0.3, "F": 0.1}
_RIGHTS = {"owned_assets": 1.0, "licensed": 1.0, "free_assets_found": 0.8, "unknown": 0.4, "no_assets": 0.1}


@lru_cache(None)
def _load(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_config(path: str | Path | None = None) -> dict:
    return json.loads(json.dumps(_load(str(path or WEIGHTS_PATH))))   # deep copy


# ----------------------------------------------------------------------------------------- helpers
def _cats(item: dict) -> list[str]:
    return item.get("category") or taxonomy.classify(item)


def _emos(item: dict) -> list[str]:
    return item.get("emotion") or taxonomy.emotions(item, _cats(item))


def _region(item: dict) -> str:
    r = item.get("region")
    return r if r and r != "OTHER" else taxonomy.region_for(item.get("competition"))


def bucket(item: dict) -> str:
    """Diversity bucket. Curiosity/tactical-led stories count as CURIOSITIES_TACTICAL; NCAA counts as NBA
    (North American pathway); WOMEN, INTERNATIONAL and OTHER share INTERNATIONAL_WOMEN."""
    cats = _cats(item)
    if cats and cats[0] in _CURIO_TACT:
        return "CURIOSITIES_TACTICAL"
    r = _region(item)
    return {"NBA": "NBA", "NCAA": "NBA", "EUROPE": "EUROPE"}.get(r, "INTERNATIONAL_WOMEN")


def _cat_max(cats: list[str], table: dict) -> float:
    return max([table.get(c, 0.0) for c in cats] or [0.0])


def _day(s):
    try:
        return _dt.date.fromisoformat(str(s)[:10]) if s else None
    except ValueError:
        return None


def _unit(v) -> float | None:
    if v is None:
        return None
    v = float(v)
    return max(0.0, min(1.0, v / 100.0 if v > 1 else v))


# ----------------------------------------------------------------------------------------- factors
def factors(item: dict, claims: list[dict] | None = None, window_end: str | None = None) -> dict[str, float]:
    """Factor values in [0, 1]. Explicit ``item['editorial_factors'][name]`` overrides the heuristic."""
    cats, emos, region = _cats(item), _emos(item), _region(item)
    text = taxonomy.fold(taxonomy.item_text(item))
    ents = dedup.item_entities(item)
    info = [taxonomy.entity_info(e) for e in ents]
    stars = sum(1 for i in info if i.get("type") == "player" and i.get("star"))
    known_teams = sum(1 for i in info if i.get("type") == "team")
    f: dict[str, float] = {}
    f["audience_relevance"] = _unit(item.get("audience_relevance")) if item.get("audience_relevance") is not None else \
        {"NBA": 0.85, "EUROPE": 0.8, "WOMEN": 0.6, "INTERNATIONAL": 0.55, "NCAA": 0.4}.get(region, 0.3)
    f["notoriety"] = min(1.0, 0.45 * stars + 0.15 * min(known_teams, 3) + (0.2 if region == "NBA" else 0.0))
    f["surprise"] = max(_cat_max(cats, {"surprising_results": 1.0, "records": 0.8, "curiosities": 0.8,
                                        "controversies": 0.75, "incredible_stats": 0.6, "surprising_plays": 0.8}),
                        0.6 if "surprise" in emos else 0.0)
    f["originality"] = _unit(item.get("novelty_score")) if item.get("novelty_score") is not None else \
        {"EUROPE": 0.8, "WOMEN": 0.8, "INTERNATIONAL": 0.9, "NCAA": 0.5}.get(region, 0.3)
    end, d = _day(window_end), _day(item.get("event_date")) or _day(item.get("publication_date"))
    f["recency"] = 0.3 if not (end and d) else max(0.0, min(1.0, 1 - max(0, (end - d).days) / 10))
    nums = dedup.item_numbers(item)
    has_assets = bool(item.get("available_visual_assets")) or item.get("content_rights_status") in (
        "owned_assets", "licensed", "free_assets_found")
    f["visual_potential"] = min(1.0, 0.6 * min(1.0, 0.2 * len(nums)) + (0.4 if has_assets else 0.0))
    f["educational_interest"] = _cat_max(cats, {"rule_changes": 1.0, "tactical": 1.0, "institutional_decisions": 0.8,
                                                "great_coaches": 0.5, "history": 0.5, "innovation": 0.6})
    f["conversation_potential"] = _cat_max(cats, {"controversies": 1.0, "rivalries": 0.9, "trades": 0.9, "rumours": 0.7,
                                                  "surprising_results": 0.7, "records": 0.6, "institutional_decisions": 0.6,
                                                  "comebacks": 0.5, "individual_performances": 0.5})
    f["share_potential"] = _cat_max(cats, {"human_stories": 0.9, "surprising_plays": 0.9, "records": 0.8,
                                           "incredible_stats": 0.8, "curiosities": 0.8, "history": 0.5})
    imp = _cat_max(cats, {"records": 0.8, "institutional_decisions": 0.8, "big_games": 0.6, "trades": 0.7,
                          "individual_performances": 0.5})
    if any(k in f" {text} " for k in (" champion", " champions ", " title ", " titles ", " final ", " finals ")):
        imp = 1.0
    f["sporting_importance"] = imp
    f["europe_link"] = 1.0 if region == "EUROPE" else 0.7 if any(i.get("european") for i in info) else 0.0
    if claims:
        best = min((e["source_category"] for c in claims for e in c.get("evidence") or []),
                   key="ABCDEF".index, default=None)
        f["source_quality"] = _CAT_Q.get(best, 0.0) if best else 0.0
    elif item.get("source_category"):
        f["source_quality"] = _CAT_Q.get(item["source_category"], 0.1)
    else:
        f["source_quality"] = (item.get("source_reliability") or 1) / 5
    f["asset_availability"] = 1.0 if item.get("available_visual_assets") else _RIGHTS.get(
        item.get("content_rights_status", "unknown"), 0.4)
    f["fit"] = 0.5
    for k, v in (item.get("editorial_factors") or {}).items():
        if k in f and v is not None:
            f[k] = _unit(v)
    return {k: round(v, 4) for k, v in f.items()}


def score(item: dict, claims: list[dict] | None = None, cfg: dict | None = None,
          window_end: str | None = None, fit: float | None = None) -> dict:
    """{'score': 0–100, 'factors': {...}, 'contributions': {...}} (weighted mean of factors)."""
    cfg = cfg or load_config()
    fv = factors(item, claims, window_end)
    if fit is not None:
        fv["fit"] = fit
    ws = {k: float(v["weight"]) for k, v in cfg["factors"].items()}
    tot = sum(ws.values()) or 1.0
    contrib = {k: round(100 * ws[k] * fv.get(k, 0.0) / tot, 2) for k in ws}
    return {"score": round(sum(contrib.values()), 2), "factors": fv, "contributions": contrib}


def rank(items: list[dict], claims_by_item: dict | None = None, cfg: dict | None = None,
         window_end: str | None = None) -> list[dict]:
    """Score + gate every item. Ineligible (gate failed) items sort last whatever their score."""
    cfg = cfg or load_config()
    out = []
    for it in items:
        claims = (claims_by_item or {}).get(it["news_id"], it.get("claims"))
        ok, reasons = factcheck.gate(it, it.get("used_claim_ids"), claims)
        s = score(it, claims, cfg, window_end)
        out.append({"news_id": it["news_id"], "item": it, "score": s["score"], "eligible": ok,
                    "gate_reasons": reasons, "breakdown": s, "bucket": bucket(it), "emotions": _emos(it)})
    out.sort(key=lambda r: (not r["eligible"], -r["score"], r["news_id"]))
    return out


# ----------------------------------------------------------------------------------------- selection
def select(ranked: list[dict], n: int, cfg: dict | None = None) -> dict:
    """Greedy selection of n eligible stories with soft diversity toward target_mix and emotion variety.

    Returns {'selected': [ranked rows], 'log': [per-pick explanation], 'mix': {...}, 'rejected': [...]}.
    """
    cfg = cfg or load_config()
    sel_cfg = cfg["selection"]
    shares = cfg["target_mix"]["shares"]
    pool = [r for r in ranked if r["eligible"]]
    rejected = [{"news_id": r["news_id"], "reasons": r["gate_reasons"]} for r in ranked if not r["eligible"]]
    chosen, log = [], []
    counts = {b: 0 for b in BUCKETS}
    emos_seen: set[str] = set()
    team_count: dict[str, int] = {}
    groups: dict[str, int] = {}
    while pool and len(chosen) < n:
        best, best_val, best_why = None, None, None
        k = len(chosen)
        for r in pool:
            it = r["item"]
            g = it.get("duplicate_group")
            if g and groups.get(g, 0) >= sel_cfg.get("max_per_duplicate_group", 1):
                continue
            teams = [t for t in dedup.item_entities(it) if taxonomy.entity_info(t).get("type") == "team"]
            if any(team_count.get(t, 0) >= sel_cfg.get("max_same_team", 2) for t in teams):
                continue
            b = r["bucket"]
            cur_share = counts[b] / k if k else 0.0
            div = sel_cfg["diversity_strength"] * (shares.get(b, 0.0) - cur_share)
            exceptional = r["score"] >= sel_cfg["exceptional_score"]
            if exceptional:
                div = max(div, 0.0)
            emo = sel_cfg["emotion_strength"] if r["emotions"] and r["emotions"][0] not in emos_seen else 0.0
            val = r["score"] + div + emo
            if best_val is None or val > best_val:
                best, best_val = r, val
                best_why = {"score": r["score"], "diversity": round(div, 2), "emotion": emo,
                            "exceptional": exceptional, "bucket": b}
        if best is None:
            break
        chosen.append(best)
        pool.remove(best)
        counts[best["bucket"]] += 1
        emos_seen.update(best["emotions"][:1])
        for t in dedup.item_entities(best["item"]):
            if taxonomy.entity_info(t).get("type") == "team":
                team_count[t] = team_count.get(t, 0) + 1
        if best["item"].get("duplicate_group"):
            groups[best["item"]["duplicate_group"]] = groups.get(best["item"]["duplicate_group"], 0) + 1
        log.append({"pick": len(chosen), "news_id": best["news_id"], "value": round(best_val, 2), **best_why})
    total = len(chosen) or 1
    mix = {b: {"count": counts[b], "share": round(counts[b] / total, 3), "target": shares.get(b, 0.0)} for b in BUCKETS}
    return {"selected": chosen, "log": log, "mix": mix, "rejected": rejected}


# ----------------------------------------------------------------------------------------- ordering
def linked(a: dict, b: dict) -> bool:
    """Stories are linked if they share a team/player or are explicitly linked (``linked_with``)."""
    if b["news_id"] in (a.get("linked_with") or []) or a["news_id"] in (b.get("linked_with") or []):
        return True
    return bool(dedup.item_entities(a) & dedup.item_entities(b))


def _competition(item: dict) -> str:
    return taxonomy.canonical_competition(item.get("competition")) or (item.get("competition") or "").strip().lower()


def order(rows: list[dict], cfg: dict | None = None) -> dict:
    """Narrative order of selected stories (rows from rank/select, or plain items with 'score').

    Objective = opener·w + closer·w + density·w + Σ transition terms (see editorial_weights.json → order).
    Exact search over permutations for n ≤ exact_search_max_n, beam search above. Returns the order and an
    explainable breakdown of every term."""
    cfg = cfg or load_config()
    oc = cfg["order"]
    w = oc["weights"]
    rows = [r if "item" in r else {"news_id": r["news_id"], "item": r, "score": r.get("score", 50.0),
                                   "emotions": _emos(r), "bucket": bucket(r)} for r in rows]
    n = len(rows)
    if n == 0:
        return {"order": [], "objective": 0.0, "breakdown": {}, "method": "empty"}
    s = [r["score"] / 100.0 for r in rows]
    emos = [r.get("emotions") or _emos(r["item"]) for r in rows]
    open_v = [s[i] + (0.25 if set(emos[i][:2]) & set(oc["opener_emotions"]) else 0.0) for i in range(n)]
    importance = [(r.get("breakdown") or {}).get("factors", {}).get("sporting_importance")
                  if r.get("breakdown") else factors(r["item"]).get("sporting_importance", 0.0) for r in rows]
    close_v = [0.7 * s[i] + (0.3 if set(emos[i][:2]) & set(oc["closer_emotions"]) else 0.0)
               + (0.15 if "pride" in emos[i][:2] or "human" in emos[i][:2] else 0.0)
               + (0.2 if (importance[i] or 0.0) >= 0.9 else 0.0) for i in range(n)]
    trans = [[0.0] * n for _ in range(n)]
    why = [[{} for _ in range(n)] for _ in range(n)]
    comps = [_competition(r["item"]) for r in rows]
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            terms = {}
            lk = linked(rows[i]["item"], rows[j]["item"])
            if lk:
                terms["linked_adjacent"] = w["linked_adjacent"]
            elif comps[i] and comps[i] == comps[j]:
                terms["same_competition_adjacent"] = w["same_competition_adjacent"]
            if emos[i][:1] and emos[i][:1] == emos[j][:1]:
                terms["same_emotion_adjacent"] = w["same_emotion_adjacent"]
            if rows[i]["bucket"] == rows[j]["bucket"] and not lk:
                terms["same_bucket_adjacent"] = w["same_bucket_adjacent"]
            trans[i][j] = sum(terms.values())
            why[i][j] = terms
    pos_w = [((n - 1 - p) / (n - 1) if n > 1 else 1.0) for p in range(n)]
    pos_w[-1] = 0.0 if n > 1 else 1.0                                     # closer judged by closer term

    def objective(perm) -> float:
        v = w["opener"] * open_v[perm[0]] + (w["closer"] * close_v[perm[-1]] if n > 1 else 0.0)
        v += w["density"] * sum(s[perm[p]] * pos_w[p] for p in range(n))
        v += sum(trans[perm[p]][perm[p + 1]] for p in range(n - 1))
        return v

    base = sorted(range(n), key=lambda i: (-s[i], rows[i]["news_id"]))
    if n <= oc.get("exact_search_max_n", 8):
        method = "exact"
        best, best_v = None, None
        for perm in itertools.permutations(base):
            v = objective(perm)
            if best_v is None or v > best_v + 1e-9:
                best, best_v = perm, v
    else:
        method = "beam"
        beam = [((), 0.0)]
        width = oc.get("beam_width", 64)
        for _ in range(n):
            cand = []
            for seq, _v in beam:
                for i in base:
                    if i in seq:
                        continue
                    ns = seq + (i,)
                    partial = w["density"] * sum(s[ns[p]] * pos_w[p] for p in range(len(ns)))
                    partial += w["opener"] * open_v[ns[0]]
                    partial += sum(trans[ns[p]][ns[p + 1]] for p in range(len(ns) - 1))
                    if len(ns) == n:
                        partial += w["closer"] * close_v[ns[-1]]
                    cand.append((ns, partial))
            cand.sort(key=lambda c: -c[1])
            beam = cand[:width]
        best, best_v = beam[0][0], objective(beam[0][0])
    ids = [rows[i]["news_id"] for i in best]
    breakdown = {
        "opener": {"news_id": ids[0], "value": round(w["opener"] * open_v[best[0]], 3)},
        "closer": {"news_id": ids[-1], "value": round(w["closer"] * close_v[best[-1]], 3) if n > 1 else 0.0},
        "density": round(w["density"] * sum(s[best[p]] * pos_w[p] for p in range(n)), 3),
        "transitions": [{"from": ids[p], "to": ids[p + 1], "value": round(trans[best[p]][best[p + 1]], 3),
                         "terms": why[best[p]][best[p + 1]]} for p in range(n - 1)],
    }
    return {"order": ids, "objective": round(best_v, 3), "breakdown": breakdown, "method": method}


def explain(order_result: dict, rows: list[dict] | None = None) -> str:
    """Human-readable explanation of an order() result."""
    names = {r["news_id"]: (r.get("item") or r).get("headline", r["news_id"]) for r in rows or []}
    b = order_result["breakdown"]
    lines = [f"method={order_result['method']} objective={order_result['objective']}",
             f"opener: {names.get(b['opener']['news_id'], b['opener']['news_id'])} (+{b['opener']['value']})",
             f"closer: {names.get(b['closer']['news_id'], b['closer']['news_id'])} (+{b['closer']['value']})",
             f"density: +{b['density']}"]
    for t in b["transitions"]:
        terms = ", ".join(f"{k} {v:+}" for k, v in t["terms"].items()) or "neutral"
        lines.append(f"  {names.get(t['from'], t['from'])[:40]} → {names.get(t['to'], t['to'])[:40]}: {terms}")
    return "\n".join(lines)


def plan(items: list[dict], n: int, claims_by_item: dict | None = None, cfg: dict | None = None,
         window_end: str | None = None) -> dict:
    """rank → select → order in one call."""
    cfg = cfg or load_config()
    ranked = rank(items, claims_by_item, cfg, window_end)
    sel = select(ranked, n, cfg)
    return {"ranked": ranked, "selection": sel, "order": order(sel["selected"], cfg)}
