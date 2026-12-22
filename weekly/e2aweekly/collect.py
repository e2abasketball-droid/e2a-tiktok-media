"""Collection: RSS 2.0 / Atom / JSON Feed parsing, polite fetching, manual + wire intake, recycled-news check.

Safety: XML with a DOCTYPE/ENTITY declaration is rejected before parsing (no entity expansion, no XXE).
Dates: ``publication_date`` comes from the feed; ``event_date`` stays None unless an explicit date is found
in the text — it is never set to the collection date.
"""
from __future__ import annotations

import csv
import datetime as _dt
import email.utils
import html
import io
import json
import re
import time
import urllib.parse
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Callable, Iterable

from . import taxonomy
from .models import DATA, new_id, today, validate

SOURCES_PATH = DATA / "sources" / "sources.json"
AUTOMATABLE = {"yes", "rss_only"}
MAX_RETRIES = 2
DEFAULT_MIN_INTERVAL = 2.0          # seconds between two requests to the same host


class FeedError(ValueError):
    """Unparseable or unsafe feed."""


# ----------------------------------------------------------------------------------------- helpers
class _Stripper(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
        elif tag in ("br", "p", "div", "li", "tr", "h1", "h2", "h3", "h4"):
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.parts.append(data)


def strip_html(text: str | None) -> str:
    """Remove tags (and script/style content), unescape entities, collapse whitespace."""
    if not text:
        return ""
    p = _Stripper()
    p.feed(html.unescape(text) if "&lt;" in text else text)
    p.close()
    return re.sub(r"\s+", " ", html.unescape("".join(p.parts))).strip()


_TRACKING = re.compile(r"^(utm_\w+|fbclid|gclid|mc_cid|mc_eid|igshid|ref|ref_src|cmpid|ocid)$", re.I)


def canonical_url(url: str | None) -> str:
    """Lowercase scheme/host, drop www., fragment, tracking params and trailing slash."""
    if not url:
        return ""
    p = urllib.parse.urlsplit(url.strip())
    host = (p.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    if p.port and p.port not in (80, 443):
        host = f"{host}:{p.port}"
    q = [(k, v) for k, v in urllib.parse.parse_qsl(p.query, keep_blank_values=True) if not _TRACKING.match(k)]
    path = p.path.rstrip("/") or ""
    return urllib.parse.urlunsplit(((p.scheme or "https").lower(), host, path, urllib.parse.urlencode(sorted(q)), ""))


def domain(url: str | None) -> str:
    h = (urllib.parse.urlsplit(url or "").hostname or "").lower()
    return h[4:] if h.startswith("www.") else h


_MONTHS = {m: i + 1 for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}


def parse_date(value: str | None) -> str | None:
    """RFC 822 / ISO 8601 / 'Dec 19, 2026' / '19 December 2026' → 'YYYY-MM-DD' (UTC when a tz is given)."""
    if not value:
        return None
    s = str(value).strip()
    try:
        d = email.utils.parsedate_to_datetime(s)
        if d is not None:
            if d.tzinfo:
                d = d.astimezone(_dt.timezone.utc)
            return d.date().isoformat()
    except (TypeError, ValueError, IndexError):
        pass
    try:
        d = _dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        if d.tzinfo:
            d = d.astimezone(_dt.timezone.utc)
        return d.date().isoformat()
    except ValueError:
        pass
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    found = find_dates(s)
    return found[0][0].isoformat() if found and found[0][1] else None


_MON = r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?"
_D_MDY = re.compile(rf"\b{_MON}\s+(\d{{1,2}})(?:st|nd|rd|th)?(?:,?\s+(\d{{4}}))?\b", re.I)
_D_DMY = re.compile(rf"\b(\d{{1,2}})(?:st|nd|rd|th)?\s+{_MON}(?:,?\s+(\d{{4}}))?\b", re.I)
_D_ISO = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")


def find_dates(text: str, ref_year: int | None = None) -> list[tuple[_dt.date, bool]]:
    """Explicit calendar dates in text → [(date, had_year)]. Year-less dates use ref_year (if given)."""
    out = []
    for m in _D_ISO.finditer(text or ""):
        try:
            out.append((_dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3))), True, m.start()))
        except ValueError:
            pass
    for rx, mon_i, day_i, year_i in ((_D_MDY, 1, 2, 3), (_D_DMY, 2, 1, 3)):
        for m in rx.finditer(text or ""):
            mon = _MONTHS.get(m.group(mon_i)[:3].lower())
            year = m.group(year_i)
            if not year and ref_year is None:
                continue
            try:
                out.append((_dt.date(int(year or ref_year), mon, int(m.group(day_i))), bool(year), m.start()))
            except (ValueError, TypeError):
                pass
    out.sort(key=lambda r: r[2])
    return [(d, y) for d, y, _ in out]


def detect_event_date(text: str, publication_date: str | None) -> str | None:
    """First explicit date in the text that is not after the publication date (year-less → pub year)."""
    pub = _dt.date.fromisoformat(publication_date) if publication_date else None
    for d, had_year in find_dates(text, ref_year=pub.year if pub else None):
        if not had_year and pub and d > pub:
            try:
                d = d.replace(year=d.year - 1)
            except ValueError:
                continue
        if pub is None or d <= pub:
            return d.isoformat()
    return None


def make_news_id(url: str | None, source_id: str | None = None, title: str | None = None) -> str:
    """Deterministic id from canonical URL, else source + normalised title."""
    cu = canonical_url(url)
    if cu:
        return new_id("nw", cu)
    return new_id("nw", source_id or "unknown", taxonomy.fold(title))


def build_item(*, headline: str, url: str = "", summary: str = "", publication_date: str | None = None,
               source: dict | None = None, collection_date: str | None = None, **extra) -> dict:
    """Assemble a schema-valid NewsItem dict from parsed fields."""
    source = source or {}
    headline = strip_html(headline)
    summary = strip_html(summary)
    pub = parse_date(publication_date) if publication_date else None
    comps = source.get("competitions") or []
    competition = extra.pop("competition", None) or (comps[0] if len(comps) == 1 else None) \
        or taxonomy.detect_competition(f"{headline} {summary}") or (comps[0] if comps else "UNKNOWN")
    event = extra.pop("event_date", None)
    event = parse_date(event) if event else detect_event_date(f"{headline}. {summary}", pub)
    notes = extra.pop("notes", "")
    if not pub:
        notes = (notes + "; " if notes else "") + "publication_date missing in source"
    item = {
        "schema_version": 1,
        "news_id": make_news_id(url, source.get("source_id"), headline),
        "headline": headline,
        "summary": summary,
        "publication_date": pub or "",
        "event_date": event,
        "collection_date": collection_date or today(),
        "country": source.get("country"),
        "competition": competition,
        "region": taxonomy.region_for(competition),
        "teams": [], "players": [], "category": [], "key_facts": [], "statistics": [],
        "primary_source": canonical_url(url) if url else source.get("url", ""),
        "supporting_sources": [],
        "source_id": source.get("source_id"),
        "source_reliability": source.get("reliability"),
        "verification_status": "UNVERIFIED",
        "content_rights_status": "unknown",
        "available_visual_assets": [],
        "duplicate_group": None,
        "status": "NEW",
        "emotion": [],
        "sensitive_flags": [],
        "notes": notes,
    }
    if source.get("category"):
        item["source_category"] = source["category"]
    for k, v in extra.items():
        if v not in (None, "", []):
            item[k] = v
    return item


# ----------------------------------------------------------------------------------------- feed parsing
_ATOM = "{http://www.w3.org/2005/Atom}"
_CONTENT = "{http://purl.org/rss/1.0/modules/content/}encoded"
_DC_DATE = "{http://purl.org/dc/elements/1.1/}date"
_RSS1 = "{http://purl.org/rss/1.0/}"


def _check_xml_safe(data: bytes) -> None:
    head = data[:4096 * 4].lower()
    if b"<!doctype" in head or b"<!entity" in data.lower():
        raise FeedError("XML DOCTYPE/ENTITY declarations are not allowed (entity-expansion protection)")


def _text(el, tag) -> str:
    x = el.find(tag)
    return (x.text or "").strip() if x is not None and x.text else ""


def parse_feed(data: bytes | str, source: dict | None = None, collection_date: str | None = None) -> list[dict]:
    """Parse RSS 2.0 (and 1.0/RDF), Atom 1.0 or JSON Feed 1.x bytes into NewsItems (invalid entries skipped)."""
    if isinstance(data, str):
        data = data.encode("utf-8")
    stripped = data.lstrip(b"\xef\xbb\xbf \t\r\n")
    if stripped[:1] in (b"{", b"["):
        return _parse_json_feed(stripped, source, collection_date)
    _check_xml_safe(stripped)
    try:
        root = ET.fromstring(stripped)
    except ET.ParseError as e:
        raise FeedError(f"invalid XML: {e}") from e
    raw = []
    if root.tag == f"{_ATOM}feed":
        for e in root.findall(f"{_ATOM}entry"):
            link = ""
            for ln in e.findall(f"{_ATOM}link"):
                if ln.get("rel", "alternate") == "alternate" and ln.get("href"):
                    link = ln.get("href")
                    break
            raw.append({"headline": _text(e, f"{_ATOM}title"), "url": link or _text(e, f"{_ATOM}id"),
                        "summary": _text(e, f"{_ATOM}summary") or _text(e, f"{_ATOM}content"),
                        "publication_date": _text(e, f"{_ATOM}published") or _text(e, f"{_ATOM}updated")})
    elif root.tag == "rss" or root.tag.endswith("}RDF"):
        ns = _RSS1 if root.tag.endswith("}RDF") else ""          # RSS 1.0 (RDF) items are namespaced
        for e in root.iter(f"{ns}item"):
            guid = _text(e, "guid")
            link = _text(e, f"{ns}link") or (guid if guid.startswith("http") else "")
            raw.append({"headline": _text(e, f"{ns}title"), "url": link,
                        "summary": _text(e, f"{ns}description") or _text(e, _CONTENT),
                        "publication_date": _text(e, "pubDate") or _text(e, _DC_DATE)})
    else:
        raise FeedError(f"unknown feed root <{root.tag}>")
    return _finish(raw, source, collection_date)


def _parse_json_feed(data: bytes, source, collection_date) -> list[dict]:
    try:
        doc = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise FeedError(f"invalid JSON feed: {e}") from e
    if not isinstance(doc, dict) or not str(doc.get("version", "")).startswith("https://jsonfeed.org/version/"):
        raise FeedError("not a JSON Feed (missing jsonfeed.org version)")
    raw = [{"headline": it.get("title") or "", "url": it.get("url") or it.get("external_url") or "",
            "summary": it.get("summary") or it.get("content_text") or it.get("content_html") or "",
            "publication_date": it.get("date_published") or it.get("date_modified")}
           for it in doc.get("items", []) if isinstance(it, dict)]
    return _finish(raw, source, collection_date)


def _finish(raw: list[dict], source, collection_date) -> list[dict]:
    out, seen = [], set()
    for r in raw:
        if not strip_html(r.get("headline")):
            continue
        it = build_item(source=source, collection_date=collection_date, **r)
        if it["news_id"] in seen or validate("news_item", it):
            continue
        seen.add(it["news_id"])
        out.append(it)
    return out


# ----------------------------------------------------------------------------------------- fetching
@dataclass
class FetchResponse:
    status: int
    body: bytes = b""
    headers: dict = field(default_factory=dict)


def urllib_fetch(url: str, headers: dict, timeout: float = 20.0) -> FetchResponse:  # pragma: no cover (network)
    import urllib.error
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": "e2a-weekly-collector/0.1", **headers})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return FetchResponse(r.status, r.read(), {k.lower(): v for k, v in r.headers.items()})
    except urllib.error.HTTPError as e:
        return FetchResponse(e.code, b"", {k.lower(): v for k, v in (e.headers or {}).items()})


@dataclass
class CollectReport:
    items: list = field(default_factory=list)
    errors: list = field(default_factory=list)          # [(source_id, message)]
    skipped: list = field(default_factory=list)         # [(source_id, reason)]
    not_modified: list = field(default_factory=list)
    state: dict = field(default_factory=dict)           # source_id → {etag, last_modified, last_fetch}
    requests: int = 0


def collect(sources: Iterable[dict], fetch: Callable[[str, dict], FetchResponse] | None = None,
            state: dict | None = None, *, sleep: Callable[[float], None] = time.sleep,
            clock: Callable[[], float] = time.monotonic, min_interval: float = DEFAULT_MIN_INTERVAL,
            max_retries: int = MAX_RETRIES, collection_date: str | None = None) -> CollectReport:
    """Fetch every automatable source feed politely (per-host interval, ≤2 retries, conditional GET)."""
    fetch = fetch or urllib_fetch
    rep = CollectReport(state={k: dict(v) for k, v in (state or {}).items()})
    last_hit: dict[str, float] = {}
    for src in sources:
        sid = src.get("source_id", "?")
        feed = src.get("rss")
        if not feed:
            rep.skipped.append((sid, "no rss"))
            continue
        if src.get("automation_allowed") not in AUTOMATABLE:
            rep.skipped.append((sid, f"automation_allowed={src.get('automation_allowed')}"))
            continue
        st = rep.state.setdefault(sid, {})
        headers = {}
        if st.get("etag"):
            headers["If-None-Match"] = st["etag"]
        if st.get("last_modified"):
            headers["If-Modified-Since"] = st["last_modified"]
        host = domain(feed)
        interval = float(src.get("min_interval_s", min_interval))
        resp, err = None, None
        for attempt in range(max_retries + 1):
            wait = last_hit.get(host, -1e18) + interval - clock()
            if wait > 0:
                sleep(wait)
            last_hit[host] = clock()
            rep.requests += 1
            try:
                resp = fetch(feed, dict(headers))
            except Exception as e:  # network errors are retried
                resp, err = None, f"{type(e).__name__}: {e}"
            else:
                err = None
                if resp.status < 500 and resp.status != 429:
                    break
                err = f"HTTP {resp.status}"
            if attempt < max_retries:
                sleep(min(30.0, 2.0 * (2 ** attempt)))
        if resp is None or err:
            rep.errors.append((sid, err or "no response"))
            continue
        if resp.status == 304:
            rep.not_modified.append(sid)
            continue
        if resp.status >= 400:
            rep.errors.append((sid, f"HTTP {resp.status}"))
            continue
        h = {k.lower(): v for k, v in resp.headers.items()}
        if h.get("etag"):
            st["etag"] = h["etag"]
        if h.get("last-modified"):
            st["last_modified"] = h["last-modified"]
        st["last_fetch"] = collection_date or today()
        try:
            rep.items.extend(parse_feed(resp.body, src, collection_date))
        except FeedError as e:
            rep.errors.append((sid, str(e)))
    return rep


def load_sources(path: str | Path | None = None) -> list[dict]:
    """Source registry (list or {"sources": [...]}); a missing file returns []."""
    p = Path(path) if path else SOURCES_PATH
    if not p.exists():
        return []
    doc = json.loads(p.read_text(encoding="utf-8"))
    return doc.get("sources", []) if isinstance(doc, dict) else list(doc)


def sources_by_id(sources: Iterable[dict]) -> dict:
    return {s["source_id"]: s for s in sources if s.get("source_id")}


def source_for_url(url: str, sources: Iterable[dict]) -> dict | None:
    """Best registry match for a URL by domain (longest matching domain wins)."""
    d = domain(url)
    best = None
    for s in sources:
        for u in [s.get("url"), s.get("rss")]:
            sd = domain(u)
            if sd and (d == sd or d.endswith("." + sd)) and (best is None or len(sd) > len(domain(best.get("url")))):
                best = s
    return best


# ----------------------------------------------------------------------------------------- manual intake
_LIST_FIELDS = ("key_facts", "teams", "players", "supporting_sources", "category")


def _row_to_item(row: dict, collection_date: str | None, sources: list[dict] | None, origin: str) -> dict:
    row = {(k or "").strip().lower().replace(" ", "_"): (v.strip() if isinstance(v, str) else v) for k, v in row.items()}
    url = row.pop("url", "") or row.pop("link", "") or ""
    headline = row.pop("headline", "") or row.pop("title", "")
    if not headline:
        raise ValueError("manual intake row without headline")
    src = None
    reg = sources or []
    if row.get("source_id"):
        src = next((s for s in reg if s.get("source_id") == row["source_id"]), None)
    if src is None and url:
        src = source_for_url(url, reg)
    if src is None:
        src = {"source_id": row.get("source_id") or None, "category": row.get("source_category") or None,
               "competitions": [row["competition"]] if row.get("competition") else []}
    extra = {}
    for k in _LIST_FIELDS:
        v = row.pop(k, None)
        if isinstance(v, str):
            v = [x.strip() for x in re.split(r"\s*[;|]\s*", v) if x.strip()]
        if v:
            extra[k] = v
    for k in ("competition", "event_date", "notes", "country"):
        if row.get(k):
            extra[k] = row[k]
    item = build_item(headline=headline, url=url, summary=row.get("summary", ""),
                      publication_date=row.get("publication_date") or row.get("date"),
                      source=src, collection_date=collection_date, **extra)
    if row.get("source_category") and not item.get("source_category"):
        item["source_category"] = row["source_category"].upper()
    item["notes"] = "; ".join(x for x in [item.get("notes", ""), f"intake: {origin}"] if x)
    errs = validate("news_item", item)
    if errs:
        raise ValueError(f"invalid manual item {headline!r}: {errs}")
    return item


def intake_rows(rows: Iterable[dict], collection_date: str | None = None, sources: list[dict] | None = None,
                origin: str = "manual") -> list[dict]:
    return [_row_to_item(r, collection_date, sources, origin) for r in rows]


def intake_csv(text: str, collection_date: str | None = None, sources: list[dict] | None = None) -> list[dict]:
    return intake_rows(csv.DictReader(io.StringIO(text)), collection_date, sources, "manual_csv")


def intake_json(data, collection_date: str | None = None, sources: list[dict] | None = None) -> list[dict]:
    rows = json.loads(data) if isinstance(data, (str, bytes)) else data
    if isinstance(rows, dict):
        rows = rows.get("items", [])
    return intake_rows(rows, collection_date, sources, "manual_json")


def parse_markdown_table(text: str) -> list[dict]:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip().startswith("|")]
    if len(lines) < 2:
        return []
    cells = lambda ln: [c.strip() for c in ln.strip().strip("|").split("|")]
    header = cells(lines[0])
    rows = []
    for ln in lines[1:]:
        c = cells(ln)
        if all(re.fullmatch(r":?-{2,}:?", x or "--") for x in c):
            continue
        rows.append(dict(zip(header, c + [""] * (len(header) - len(c)))))
    return rows


def intake_markdown(text: str, collection_date: str | None = None, sources: list[dict] | None = None) -> list[dict]:
    return intake_rows(parse_markdown_table(text), collection_date, sources, "manual_markdown")


def intake_wire(notes: Iterable[dict], found_by: str, collection_date: str | None = None,
                sources: list[dict] | None = None, query: str | None = None) -> list[dict]:
    """Items found via WebSearch by a human/agent. Each note needs headline + url; never auto-verified."""
    out = []
    for n in notes:
        if not n.get("url") or not (n.get("headline") or n.get("title")):
            raise ValueError("wire note needs headline and url")
        row = dict(n)
        tag = f"wire: found via WebSearch by {found_by}" + (f" (query: {query})" if query else "") + "; not verified"
        row["notes"] = "; ".join(x for x in [row.get("notes", ""), tag] if x)
        item = _row_to_item(row, collection_date, sources, "wire")
        item["verification_status"] = "UNVERIFIED"
        out.append(item)
    return out


# ----------------------------------------------------------------------------------------- recycled news
_YEAR = re.compile(r"\b(19\d{2}|20\d{2})\b")


def detect_recycled(item: dict, window_start: str, window_end: str | None = None) -> dict:
    """Flag items whose event/publication date or explicit text dates fall before the editorial window.

    Returns {"recycled": bool, "reasons": [...]}. Historic mentions ("first since 1997") alone do not flag:
    year-only evidence counts only when no current/future year appears and no other date is known.
    """
    ws = _dt.date.fromisoformat(window_start)
    reasons = []
    ev = item.get("event_date")
    if ev and _dt.date.fromisoformat(ev[:10]) < ws:
        reasons.append(f"event_date {ev} before window start {window_start}")
    pub = item.get("publication_date")
    if pub and _dt.date.fromisoformat(pub[:10]) < ws:
        reasons.append(f"publication_date {pub} before window start {window_start}")
    text = " ".join([item.get("headline", ""), item.get("summary", "")])
    ref = _dt.date.fromisoformat(pub[:10]).year if pub else ws.year
    dates = find_dates(text, ref_year=ref)
    full = [d for d, had_year in dates if had_year]
    if full and all(d < ws for d in full):
        reasons.append("all explicit dates in text are before the window: " + ", ".join(d.isoformat() for d in full))
    if not ev and not pub and not dates:
        years = [int(y) for y in _YEAR.findall(text)]
        if years and max(years) < ws.year:
            reasons.append(f"only past years mentioned ({sorted(set(years))}) and no dates known")
    return {"recycled": bool(reasons), "reasons": reasons}


def flag_recycled(items: list[dict], window_start: str, window_end: str | None = None) -> list[dict]:
    """Copies with a '[recycled_suspect] …' note and 'recycled_suspect' flag for human review."""
    out = []
    for it in items:
        r = detect_recycled(it, window_start, window_end)
        it = dict(it)
        if r["recycled"]:
            it["sensitive_flags"] = sorted(set(it.get("sensitive_flags") or []) | {"recycled_suspect"})
            it["notes"] = "; ".join(x for x in [it.get("notes", ""), "[recycled_suspect] " + " | ".join(r["reasons"])] if x)
        out.append(it)
    return out
