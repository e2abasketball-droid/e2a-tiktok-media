"""Fact-checking: atomic claims, evidence linking, status rules, the verification gate and second review.

Status rules (see docs/FACT_CHECKING_POLICY.md):
* no evidence                                   → PENDING
* RETRACTED / OUTDATED set by a human           → kept (terminal)
* contradictions recorded                       → DISPUTED
* strict kinds (score, stat, record, transaction, injury, legal) and every sensitive claim
  (injury, legal, contract, minors, quote)      → CONFIRMED only with ≥1 category A/B evidence
* quotes                                        → additionally the verbatim text must appear in an A/B evidence quote
* other kinds                                   → CONFIRMED with ≥1 A/B, or ≥2 independent (different domain) C
* only D–F evidence                             → RUMOR;  C/D evidence that is not enough → PENDING
"""
from __future__ import annotations

import re
from typing import Iterable

from . import dedup, taxonomy
from .collect import domain
from .models import new_id, now

STRICT_KINDS = {"score", "stat", "record", "transaction", "injury", "legal"}
SENSITIVE_KINDS = {"injury", "legal", "quote"}
TERMINAL = {"RETRACTED", "OUTDATED"}
AB = {"A", "B"}
CAT_CONF = {"A": 0.95, "B": 0.9}

_KIND_RULES: list[tuple[str, re.Pattern]] = [
    ("quote", re.compile(r"[“”\"]\s*\w[^“”\"]{3,}[“”\"]|\b(said|says|told|quoted|according to)\b", re.I)),
    ("legal", re.compile(r"\b(fined?|fines|penalt(y|ies)|suspend(ed|s|sion)?|violat(ed|ion|ing)|lawsuit|court|arrest(ed)?|"
                         r"charged|investigat\w*|sanction\w*|forfeit\w*|banned|circumvention|disciplin\w*)\b", re.I)),
    ("injury", re.compile(r"\b(injur\w*|surgery|torn|sprain\w*|fracture\w*|acl|achilles|hamstring|concussion|"
                          r"sidelined|ruled out|day-to-day)\b", re.I)),
    ("schedule", re.compile(r"\b(schedule[ds]?|tip[s]?[- ]off|tips off|opener|opening night|will (host|play|face))\b", re.I)),
    ("transaction", re.compile(r"\b(trade[ds]?|signs?|signed|signing|waived|released by|contract|extension|"
                               r"acquired?|free agen\w*|two-way|buyout)\b", re.I)),
    ("record", re.compile(r"\b(record|all-time|all time|history|historic|career[- ]high|first ever|"
                          r"most ever|highest|biggest|back-to-back|scoring list)\b", re.I)),
    ("score", re.compile(r"\b\d{2,3}\s*[-–]\s*\d{2,3}\b")),
    ("stat", re.compile(r"\b\d+(\.\d+)?\s*(pts|points|reb|rebounds|ast|assists|blk|blocks|stl|steals|threes|"
                        r"3-pointers|minutes|min|%|percent)\b|\b\d+(st|nd|rd|th)?\s+straight\b|\bstraight\b", re.I)),
    ("date", re.compile(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.? \d{1,2}\b|\b\d{4}-\d{2}-\d{2}\b", re.I)),
    ("opponent", re.compile(r"\b(vs\.?|versus|against|faces?)\b", re.I)),
    ("competition", re.compile(r"\b(league|cup|euroleague|nba|wnba|fiba|championship|tournament)\b", re.I)),
]
_MINORS = re.compile(r"\b(1[0-7]-year-old|under-1[0-8]|u1[0-8]|minor|high school|middle school|schoolboy|schoolgirl)\b", re.I)
_CONTRACT = re.compile(r"\b(contract|salary|extension|buyout|agent|representatives?)\b", re.I)


def claim_kind(text: str) -> str:
    """Classify an atomic fact sentence into a claim kind (first matching rule wins)."""
    for kind, rx in _KIND_RULES:
        if rx.search(text or ""):
            return kind
    return "identity" if re.search(r"\b[A-Z][a-z]+ [A-Z][a-z]+\b", text or "") else "other"


def sensitivity(text: str, kind: str) -> list[str]:
    """Sensitive reasons for a claim: injury, legal, quote, contract, minors."""
    out = []
    if kind in SENSITIVE_KINDS:
        out.append(kind)
    if _CONTRACT.search(text or ""):
        out.append("contract")
    if _MINORS.search(text or ""):
        out.append("minors")
    return out


def _split_fact(fact: str) -> list[str]:
    return [p.strip(" .") for p in re.split(r"\s*;\s*|\s+\|\s+", fact or "") if p.strip(" .")]


def _stat_text(s: dict) -> str:
    if s.get("text"):
        return str(s["text"])
    who = s.get("player") or s.get("team") or ""
    label = s.get("stat") or s.get("label") or ""
    ctx = ", ".join(str(s[k]) for k in ("game", "date") if s.get(k))
    return f"{who}: {s.get('value')} {label}".strip() + (f" ({ctx})" if ctx else "")


def make_claim(news_id: str, text: str, kind: str | None = None, value=None, **extra) -> dict:
    kind = kind or claim_kind(text)
    sens = sensitivity(text, kind)
    c = {"schema_version": 1, "claim_id": new_id("cl", news_id, text), "news_id": news_id, "text": text,
         "kind": kind, "value": value, "primary_source": None, "supporting_sources": [], "evidence": [],
         "status": "PENDING", "confidence": 0.3, "contradictions": [], "sensitive": bool(sens), "on_screen": True}
    if sens:
        c["sensitive_reasons"] = sens
    c.update(extra)
    return c


def claims_for(item: dict) -> list[dict]:
    """Split a NewsItem into atomic claims from key_facts (split on ';') and statistics objects."""
    nid = item["news_id"]
    out, seen = [], set()
    for fact in item.get("key_facts") or []:
        for part in _split_fact(fact):
            if part not in seen:
                seen.add(part)
                out.append(make_claim(nid, part))
    for s in item.get("statistics") or []:
        t = _stat_text(s)
        if t not in seen:
            seen.add(t)
            out.append(make_claim(nid, t, kind=s.get("kind") or ("score" if dedup.scores_in(t) and not s.get("player")
                                                                  else "stat"), value=s.get("value")))
    return out


# ----------------------------------------------------------------------------------------- evidence
def evidence(url: str, source_category: str, quote: str | None = None, checked_by: str = "editor",
             checked_at: str | None = None) -> dict:
    e = {"url": url, "source_category": source_category, "checked_at": checked_at or now(), "checked_by": checked_by}
    if quote:
        e["quote"] = quote
    return e


def attach(claim: dict, ev: dict) -> dict:
    """Return a copy of claim with evidence added (deduplicated by URL) and primary/supporting sources set."""
    c = dict(claim)
    evs = [e for e in c.get("evidence") or [] if e["url"] != ev["url"]] + [ev]
    evs.sort(key=lambda e: ("ABCDEF".index(e["source_category"]), e["url"]))
    c["evidence"] = evs
    c["primary_source"] = evs[0]["url"]
    c["supporting_sources"] = [e["url"] for e in evs[1:]]
    return c


def link_evidence(claims: list[dict], records: Iterable[dict]) -> list[dict]:
    """Attach evidence records to claims. A record links by explicit ``claim_ids`` / ``claim_id``; otherwise by
    ``news_id`` plus every number of the claim (dates excluded) appearing in the record's quote (numbers words → digits)."""
    out = [dict(c) for c in claims]
    for rec in records:
        ev = {k: rec[k] for k in ("url", "source_category", "quote", "checked_at", "checked_by") if k in rec}
        ev.setdefault("checked_at", now())
        explicit = set(rec.get("claim_ids") or ([rec["claim_id"]] if rec.get("claim_id") else []))
        for i, c in enumerate(out):
            if explicit:
                hit = c["claim_id"] in explicit
            else:
                nums = set(dedup.parse_numbers(c["text"], small_ordinals=False, drop_dates=True))
                qnums = set(dedup.parse_numbers(rec.get("quote", ""), small_ordinals=False))
                hit = rec.get("news_id") == c["news_id"] and bool(nums) and nums <= qnums
            if hit:
                out[i] = attach(c, ev)
    return out


# ----------------------------------------------------------------------------------------- status
def _norm_quote(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[“”\"‘’']", "", s or "")).strip().lower()


def _quoted_text(text: str) -> str:
    m = re.search(r"[“\"]([^“”\"]+)[”\"]", text or "")
    return m.group(1) if m else ""


def evaluate(claim: dict) -> tuple[str, float, list[str]]:
    """Apply the status rules. Returns (status, confidence, reasons)."""
    if claim.get("status") in TERMINAL:
        return claim["status"], claim.get("confidence", 0.0), [f"{claim['status']} set by editor (terminal)"]
    if claim.get("contradictions"):
        return "DISPUTED", 0.2, ["contradictions recorded: " + "; ".join(claim["contradictions"])]
    evs = claim.get("evidence") or []
    if not evs:
        return "PENDING", 0.3, ["no evidence linked"]
    cats = [e["source_category"] for e in evs]
    best = min(cats, key="ABCDEF".index)
    kind = claim.get("kind", "other")
    sens = sensitivity(claim.get("text", ""), kind) or (["flagged"] if claim.get("sensitive") else [])
    ab = [e for e in evs if e["source_category"] in AB]
    if kind == "quote":
        q = _norm_quote(_quoted_text(claim.get("text", "")) or claim.get("value") or "")
        if not ab:
            return ("RUMOR" if best in "DEF" else "PENDING"), 0.2, ["quote without A/B (primary) source"]
        if not q or not any(q and q in _norm_quote(e.get("quote", "")) for e in ab):
            return "PENDING", 0.4, ["quote not found verbatim in the primary source text"]
        return "CONFIRMED", CAT_CONF[min((e["source_category"] for e in ab), key="AB".index)], \
            ["verbatim quote matched in A/B source"]
    if ab:
        return "CONFIRMED", CAT_CONF[best], [f"category {best} evidence"]
    if kind in STRICT_KINDS or sens:
        why = f"{kind}{' (sensitive: ' + ','.join(sens) + ')' if sens else ''} needs category A/B evidence"
        return ("RUMOR" if best in "DEF" else "PENDING"), (0.2 if best in "DEF" else 0.45), [why]
    c_domains = {domain(e["url"]) for e in evs if e["source_category"] == "C"}
    if len(c_domains) >= 2:
        return "CONFIRMED", 0.8, [f"{len(c_domains)} independent category C sources"]
    if best == "C":
        return "PENDING", 0.5, ["single category C source; need a second independent C or an A/B"]
    return "RUMOR", 0.2, [f"only category {''.join(sorted(set(cats)))} evidence"]


def check(claim: dict) -> dict:
    """Copy of claim with status/confidence recomputed and ``status_reasons`` recorded."""
    st, conf, reasons = evaluate(claim)
    c = dict(claim)
    c.update(status=st, confidence=round(conf, 2), status_reasons=reasons)
    if sensitivity(c.get("text", ""), c.get("kind", "")):
        c["sensitive"] = True
    return c


def check_all(claims: Iterable[dict]) -> list[dict]:
    return [check(c) for c in claims]


def item_verification_status(claims: list[dict]) -> str:
    """NewsItem.verification_status from its claims (used on-screen claims only)."""
    used = [c for c in claims if c.get("on_screen", True)]
    if not used:
        return "UNVERIFIED"
    sts = {c["status"] for c in used}
    if sts == {"CONFIRMED"}:
        return "VERIFIED"
    if sts & {"DISPUTED", "RETRACTED"}:
        return "FAILED"
    return "PARTIAL" if "CONFIRMED" in sts else "UNVERIFIED"


# ----------------------------------------------------------------------------------------- gate
def _rumor_backing_ok(evs: list[dict]) -> bool:
    """A labelled rumour needs an A/B source or ≥2 independent (different domain) C/D sources (SOURCE_POLICY §2)."""
    if any(e["source_category"] in AB for e in evs):
        return True
    return len({domain(e["url"]) for e in evs if e["source_category"] in ("C", "D")}) >= 2


def gate(item: dict, used_claim_ids: Iterable[str] | None = None, claims: list[dict] | None = None,
         require_event_date: bool = True) -> tuple[bool, list[str]]:
    """Hard verification gate for a story. Every used claim must be CONFIRMED; sensitive claims need A/B;
    RUMOR is allowed only when labelled on screen (``rumor_label: true``), non-sensitive, and backed by an A/B
    source or ≥2 independent C/D sources. The item needs an established event_date (no recycled news).
    Claims default to ``item['claims']``; used claims default to those with ``on_screen`` true."""
    claims = claims if claims is not None else item.get("claims")
    reasons = []
    if require_event_date and not item.get("event_date"):
        reasons.append("event_date not established (SOURCE_POLICY §3: drop or establish it)")
    if item.get("status") in ("REJECTED", "EXPIRED"):
        reasons.append(f"item status {item['status']}")
    if "recycled_suspect" in (item.get("sensitive_flags") or []):
        reasons.append("recycled news suspected (needs human clearance)")
    if not claims:
        return False, reasons + ["no claims extracted/linked for this item"]
    by_id = {c["claim_id"]: c for c in claims}
    ids = list(used_claim_ids) if used_claim_ids is not None else [c["claim_id"] for c in claims if c.get("on_screen", True)]
    if not ids:
        reasons.append("no claims used")
    for cid in ids:
        c = by_id.get(cid)
        if c is None:
            reasons.append(f"{cid}: unknown claim")
            continue
        st = c.get("status")
        cats = {e["source_category"] for e in c.get("evidence") or []}
        label = f"{cid} [{c.get('kind')}] '{c.get('text', '')[:60]}'"
        if st == "CONFIRMED":
            if (c.get("sensitive") or sensitivity(c.get("text", ""), c.get("kind", ""))) and not cats & AB:
                reasons.append(f"{label}: sensitive claim without A/B evidence")
        elif st == "RUMOR":
            if not (c.get("rumor_label") or item.get("rumor_label")):
                reasons.append(f"{label}: RUMOR not labelled as rumour on screen")
            elif not _rumor_backing_ok(c.get("evidence") or []):
                reasons.append(f"{label}: RUMOR needs an A/B source or 2 independent C/D sources")
            elif c.get("sensitive") or sensitivity(c.get("text", ""), c.get("kind", "")):
                reasons.append(f"{label}: sensitive information cannot run as rumour")
        else:
            reasons.append(f"{label}: status {st}")
    return not reasons, reasons


# ----------------------------------------------------------------------------------------- second review
COMMON_CAPITALISED = set("""a an the and but so or in on at of to for from by with just good here here's that that's
this these those it it's he she they we you i follow now after before what who why how when where meanwhile plus also
then still not no yes all next last finally over up down out back there there's let's don't watch look remember
imagine guess wow big huge oh one two three four five six seven eight nine ten eleven twelve fifteen twenty first
second third and his her their its our your my is are was were be has have had did do does can will""".split())
DEFAULT_ALLOWED_NAMES = {"e2a", "e2a basketball", "e2a sports", "e2a weekly"}
_ENUM = re.compile(r"(?:^|(?<=[.!?:]))\s*(?:and\s+)?(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
                   r"\d{1,2})\s*[.:]", re.I)


def _derived_numbers(texts: Iterable[str]) -> set:
    out = set()
    for t in texts:
        for pair in dedup.scores_in(t):
            a, b = sorted(pair)
            out.add(b - a)
    return out


def _support_tokens(claims: list[dict], items: list[dict] | None) -> set[str]:
    corpus = [c.get("text", "") for c in claims]
    for it in items or []:
        corpus += [it.get("headline", ""), it.get("competition", ""), " ".join(it.get("teams") or []),
                   " ".join(it.get("players") or []), it.get("country") or "",
                   taxonomy.region_label(it.get("region") or "OTHER")]
    toks = set(taxonomy.tokens(" ".join(corpus)))
    for ent in taxonomy.find_entities(" ".join(corpus)):
        toks |= set(taxonomy.tokens(ent))
    return toks


def _token_supported(tok: str, support: set[str]) -> bool:
    if tok in support:
        return True
    for s in support:
        short, long_ = sorted((tok, s), key=len)
        if len(short) >= 5 and long_.startswith(short):
            return True
    return False


_WORDTOK = re.compile(r"[A-Za-z0-9À-ɏ][\wÀ-ɏ’'\-]*|[.!?,;:()—–]")
_CONNECTORS = {"de", "del", "da", "van", "von", "der", "la", "le"}


def extract_names(text: str) -> list[str]:
    """Capitalised word sequences (proper-noun candidates), dropping common sentence starters."""
    toks = _WORDTOK.findall(text or "")
    seqs, cur = [], []
    for i, t in enumerate(toks):
        is_cap = t[0].isupper() or (t[0].isdigit() and any(ch.isupper() for ch in t))
        nxt = toks[i + 1] if i + 1 < len(toks) else ""
        if is_cap:
            cur.append(t)
        elif cur and t in _CONNECTORS and nxt[:1].isupper():
            cur.append(t)
        else:
            if cur:
                seqs.append(cur)
            cur = []
    if cur:
        seqs.append(cur)
    names = []
    for words in seqs:
        words = [re.sub(r"['’]s$", "", w).strip("'’-") for w in words]
        while words and (words[0].lower() in COMMON_CAPITALISED or words[0] in _CONNECTORS):
            words = words[1:]
        if words:
            names.append(" ".join(words))
    return names


def second_review(script_text: str, claims: list[dict], items: list[dict] | None = None,
                  allowed_names: Iterable[str] = (), allowed_numbers: Iterable = ()) -> dict:
    """Re-check a final script against CONFIRMED claims: every number (digits or words) and every proper noun
    must be supported. Story enumerators ('One.', 'And eight.') are ignored; score margins (113-73 → 40) count
    as supported. Returns {ok, unsupported_numbers, unsupported_names, checked_numbers, checked_names}."""
    confirmed = [c for c in claims if c.get("status") == "CONFIRMED"]
    texts = [c.get("text", "") for c in confirmed]
    support_nums = set()
    for c in confirmed:
        support_nums |= set(dedup.parse_numbers(c.get("text", ""), small_ordinals=False))
        if isinstance(c.get("value"), (int, float)):
            support_nums.add(c["value"])
    support_nums |= _derived_numbers(texts) | set(allowed_numbers)
    body = _ENUM.sub(" ", script_text or "")
    nums = dedup.parse_numbers(body, small_ordinals=False)
    unsupported_numbers = sorted({n for n in nums if n not in support_nums})
    support = _support_tokens(confirmed, items)
    allowed = {taxonomy.fold(a) for a in set(allowed_names) | DEFAULT_ALLOWED_NAMES}
    names = extract_names(body)
    unsupported_names = []
    for name in names:
        f = taxonomy.fold(name)
        if not f or f in allowed:
            continue
        canon = taxonomy.canonical_entity(name)
        toks = taxonomy.tokens(canon) if canon else f.split()
        if canon and all(_token_supported(t, support) for t in toks):
            continue
        if all(_token_supported(t, support) for t in f.split()):
            continue
        if name not in unsupported_names:
            unsupported_names.append(name)
    return {"ok": not unsupported_numbers and not unsupported_names, "unsupported_numbers": unsupported_numbers,
            "unsupported_names": unsupported_names, "checked_numbers": sorted(set(nums)), "checked_names": names}
