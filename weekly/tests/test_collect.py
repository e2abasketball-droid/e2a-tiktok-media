import json

import pytest

from e2aweekly import collect as c
from e2aweekly.models import DATA, validate

FX = DATA / "fixtures"
FEEDS = FX / "feeds"


@pytest.fixture(scope="module")
def sources():
    return c.load_sources(FX / "sources_sample.json")


def _feed(name):
    return (FEEDS / name).read_bytes()


def test_strip_html_and_canonical_url():
    assert c.strip_html("<p>Red <b>Star</b> &amp; Milan</p><script>evil()</script>") == "Red Star & Milan"
    assert c.strip_html("&lt;p&gt;escaped &lt;i&gt;html&lt;/i&gt;&lt;/p&gt;") == "escaped html"
    assert c.canonical_url("HTTPS://WWW.Example.test/a/b/?utm_source=x&b=2&a=1#frag") == "https://example.test/a/b?a=1&b=2"
    assert c.canonical_url("") == ""


@pytest.mark.parametrize("raw,iso", [
    ("Fri, 19 Dec 2026 14:00:00 GMT", "2026-12-19"), ("Sat, 20 Dec 2026 01:30:00 +1100", "2026-12-19"),
    ("2026-12-19T23:30:00-05:00", "2026-12-20"), ("2026-12-19T10:00:00Z", "2026-12-19"), ("2026-12-19", "2026-12-19"),
    ("Dec 19, 2026", "2026-12-19"), ("19 December 2026", "2026-12-19"), ("not a date", None), (None, None)])
def test_parse_date(raw, iso):
    assert c.parse_date(raw) == iso


def test_detect_event_date_never_collection_date():
    assert c.detect_event_date("Red Star won on Dec 18 in Belgrade", "2026-12-19") == "2026-12-18"
    assert c.detect_event_date("Comets host the Liberty on May 7", "2026-12-14") == "2026-05-07"   # past occurrence
    assert c.detect_event_date("No date mentioned", "2026-12-19") is None


def test_parse_rss(sources):
    items = c.parse_feed(_feed("sample_rss.xml"), sources[0], collection_date="2026-12-21")
    assert len(items) == 3                                         # empty-title item skipped
    z = items[0]
    assert not validate("news_item", z)
    assert z["publication_date"] == "2026-12-19" and z["event_date"] == "2026-12-18"
    assert z["collection_date"] == "2026-12-21"
    assert z["summary"] == "Red Star won by 40 on Dec 18, 2026 in Belgrade."
    assert "utm_" not in z["primary_source"]
    assert z["competition"] == "EuroLeague" and z["region"] == "EUROPE" and z["source_category"] == "A"
    m = items[1]
    assert m["publication_date"] == "2026-12-19" and m["event_date"] is None   # content:encoded + dc:date
    assert m["summary"] == "Milan won 77-72 in Istanbul & are now 8-10."


def test_parse_atom_and_json_feed(sources):
    atom = c.parse_feed(_feed("sample_atom.xml"), sources[1], "2026-12-21")
    assert [a["primary_source"] for a in atom] == ["https://wire-c1.test/al-ahly-wbla", "https://wire-c1.test/wnba-2027"]
    assert atom[0]["publication_date"] == "2026-12-20" and atom[0]["region"] == "WOMEN"
    assert atom[1]["competition"] == "WNBA"
    js = c.parse_feed(_feed("sample_feed.json"), sources[2], "2026-12-21")
    assert len(js) == 2 and js[0]["summary"] == "Miami won 119-107."
    # item without url → id from source + title; still valid
    assert js[1]["news_id"] == c.make_news_id("", "src_test_stats", "Item without url")
    for it in atom + js:
        assert not validate("news_item", it)


def test_ids_are_deterministic(sources):
    a = c.parse_feed(_feed("sample_rss.xml"), sources[0], "2026-12-21")
    b = c.parse_feed(_feed("sample_rss.xml"), sources[0], "2026-12-28")
    assert [x["news_id"] for x in a] == [x["news_id"] for x in b]
    assert c.make_news_id("https://x.test/a?utm_source=1") == c.make_news_id("https://www.x.test/a/")


def test_rejects_doctype_and_garbage():
    with pytest.raises(c.FeedError):
        c.parse_feed(_feed("evil_doctype.xml"))
    with pytest.raises(c.FeedError):
        c.parse_feed(b"<rss><channel><item>")
    with pytest.raises(c.FeedError):
        c.parse_feed(b'{"items": []}')
    with pytest.raises(c.FeedError):
        c.parse_feed(b"<html><body>not a feed</body></html>")


class FakeNet:
    def __init__(self, script):
        self.script = {k: list(v) for k, v in script.items()}
        self.calls = []

    def __call__(self, url, headers):
        self.calls.append((url, headers))
        r = self.script[url].pop(0)
        if isinstance(r, Exception):
            raise r
        return r


class FakeClock:
    def __init__(self):
        self.t = 0.0
        self.sleeps = []

    def clock(self):
        return self.t

    def sleep(self, s):
        self.sleeps.append(round(s, 3))
        self.t += s


def test_collect_retry_ratelimit_conditional(sources):
    rss, atom, js = sources[0]["rss"], sources[1]["rss"], sources[2]["rss"]
    net = FakeNet({
        rss: [c.FetchResponse(503), c.FetchResponse(200, _feed("sample_rss.xml"),
                                                    {"ETag": '"v1"', "Last-Modified": "Sat, 20 Dec 2026 10:00:00 GMT"})],
        atom: [ConnectionError("reset"), c.FetchResponse(500), c.FetchResponse(500)],
        js: [c.FetchResponse(200, _feed("sample_feed.json"))],
    })
    clk = FakeClock()
    rep = c.collect(sources, fetch=net, sleep=clk.sleep, clock=clk.clock, collection_date="2026-12-21")
    assert len(rep.items) == 3 + 2
    assert rep.errors == [("src_test_wire", "HTTP 500")]           # 1 try + 2 retries, then give up
    assert sum(1 for u, _ in net.calls if u == atom) == 3
    assert ("src_test_manual", "automation_allowed=manual_only") in rep.skipped
    assert ("src_nba_com", "no rss") in rep.skipped
    assert rep.state["src_test_league"]["etag"] == '"v1"'
    assert rep.requests == 2 + 3 + 1
    assert clk.sleeps                                              # backoff happened

    net2 = FakeNet({rss: [c.FetchResponse(304)], atom: [c.FetchResponse(404)], js: [c.FetchResponse(304)]})
    rep2 = c.collect(sources, fetch=net2, state=rep.state, sleep=clk.sleep, clock=clk.clock)
    assert rep2.not_modified == ["src_test_league", "src_test_stats"]
    assert net2.calls[0][1] == {"If-None-Match": '"v1"', "If-Modified-Since": "Sat, 20 Dec 2026 10:00:00 GMT"}
    assert rep2.errors == [("src_test_wire", "HTTP 404")] and len(net2.calls) == 3  # 4xx not retried


def test_per_host_rate_limit():
    srcs = [{"source_id": f"src_{i}", "rss": f"https://same.test/feed{i}", "automation_allowed": "yes"} for i in range(3)]
    net = FakeNet({s["rss"]: [c.FetchResponse(304)] for s in srcs})
    clk = FakeClock()
    c.collect(srcs, fetch=net, sleep=clk.sleep, clock=clk.clock, min_interval=2.0)
    assert clk.sleeps == [2.0, 2.0]


def test_load_sources_missing_file_and_real_registry(tmp_path):
    assert c.load_sources(tmp_path / "nope.json") == []
    real = c.load_sources()
    assert isinstance(real, list)                                  # may be [] if Team A's file is absent


def test_manual_intake_csv_md_json(sources):
    csv_items = c.intake_csv((FX / "manual_intake.csv").read_text(), "2026-12-21", sources)
    assert len(csv_items) == 2
    t = csv_items[0]
    assert t["key_facts"] == ["Boston beat Detroit 118-115", "Jayson Tatum scored 35 points"]
    assert t["teams"] == ["Boston Celtics", "Detroit Pistons"] and t["event_date"] == "2026-12-20"
    assert t["source_id"] == "src_nba_com" and "intake: manual_csv" in t["notes"]
    assert csv_items[1]["region"] == "WOMEN"
    md = c.intake_markdown((FX / "manual_intake.md").read_text(), "2026-12-21", sources)
    assert [m["publication_date"] for m in md] == ["2026-12-14", "2026-12-19"]
    assert md[0]["key_facts"] == ["15 teams", "record 50 games per team"] and md[0]["source_category"] == "A"
    js = c.intake_json(json.dumps([{"headline": "Test", "url": "https://x.test/1", "date": "2026-12-20"}]))
    assert js[0]["publication_date"] == "2026-12-20"
    with pytest.raises(ValueError):
        c.intake_json([{"url": "https://x.test/no-headline"}])


def test_wire_intake(sources):
    items = c.intake_wire([{"headline": "Al Ahly retain African title", "url": "https://wire-c1.test/al-ahly-x",
                            "publication_date": "2026-12-21"}], found_by="agent:D", sources=sources,
                          query="Al Ahly WBLA final")
    it = items[0]
    assert it["verification_status"] == "UNVERIFIED" and it["source_id"] == "src_test_wire"
    assert "wire: found via WebSearch by agent:D (query: Al Ahly WBLA final); not verified" in it["notes"]
    with pytest.raises(ValueError):
        c.intake_wire([{"headline": "no url"}], found_by="x")


def test_recycled_detector(sources):
    items = c.parse_feed(_feed("sample_rss.xml"), sources[0], "2026-12-21")
    throwback = items[2]
    r = c.detect_recycled(throwback, "2026-12-14", "2026-12-20")
    assert r["recycled"] and any("event_date 2019-05-19" in x for x in r["reasons"])
    assert not c.detect_recycled(items[0], "2026-12-14")["recycled"]
    old = {"headline": "Giannis 50-point game", "publication_date": "2025-07-20", "event_date": None}
    assert c.detect_recycled(old, "2026-12-14")["recycled"]
    historic = {"headline": "First title since 1997 for the Comets", "summary": "", "publication_date": "2026-12-15",
                "event_date": None}
    assert not c.detect_recycled(historic, "2026-12-14")["recycled"]        # historic mention ≠ recycled
    undated = {"headline": "Remember the 2019 Final Four?", "summary": "", "publication_date": "", "event_date": None}
    assert c.detect_recycled(undated, "2026-12-14")["recycled"]
    flagged = c.flag_recycled(items, "2026-12-14")
    assert "recycled_suspect" in flagged[2]["sensitive_flags"] and "[recycled_suspect]" in flagged[2]["notes"]
    assert "recycled_suspect" not in flagged[0]["sensitive_flags"]
