import json
from pathlib import Path

import pytest

from e2aweekly import assets
from e2aweekly.models import validate

HERE = Path(__file__).parent
LIC = (HERE.parent.parent / "template/weekly/episodes/ep001/LICENSES.md").read_text()
PLAN = json.loads((HERE / "fixtures/ep001_plan.json").read_text())
PREFIX = {"mil_fiserv": "nw_ep001s1", "curry": "nw_ep001s2", "tatum": "nw_ep001s3", "giannis": "nw_ep001s4", "mia_": "nw_ep001s4",
          "czv": "nw_ep001s5", "mil_olimpia": "nw_ep001s6", "wnba": "nw_ep001s7", "hou": "nw_ep001s7", "mpm": "nw_ep001s8"}


def story_of(f):
    return next((v for k, v in PREFIX.items() if k in f), None)


@pytest.fixture(scope="module")
def reg():
    ev = {s["story_id"]: s["event_date"] for s in PLAN["stories"]}
    return assets.parse_licenses_md(LIC, story_of, ev)


def test_parse_ep001_register(reg):
    photos = [a for a in reg if a["kind"] == "photo"]
    assert len(photos) == 15 and all(a["story_id"] for a in photos)
    assert {a["kind"] for a in reg} == {"photo", "voice", "music", "sfx"}
    assert all(validate("asset", a) == [] for a in reg)
    jones = next(a for a in photos if a["file"] == "img/czv_jones.jpg")
    assert jones["licence"] == "CC0" and "other_club_jersey_risk" in jones["flags"]
    assert next(a for a in reg if a["kind"] == "music")["review_state"] == "NEEDS_INFO"     # [ASSUME] in LICENSES.md


def test_ep001_photos_pass_gate_with_flags(reg):
    ev = {s["story_id"]: s["event_date"] for s in PLAN["stories"]}
    g = assets.gate_all([a for a in reg if a["kind"] == "photo"], ev)
    assert g["status"] == "PASS" and g["publishable"] == 15
    curry = next(r for r in g["results"] if r["file"] == "img/curry_oly.jpg")
    assert curry["share_alike"] and curry["attribution_required"]
    assert "file_photo_label_needed" in curry["flags"] and "file_photo_label_needed" in curry["handled_flags"]
    assert "watermark_unknown" in curry["open_flags"]


@pytest.mark.parametrize("lic,ok,cls", [("CC0", True, "CC0"), ("Public domain", True, "PD"), ("CC BY 2.0", True, "CC_BY"),
                                        ("CC BY-SA 4.0", True, "CC_BY_SA"), ("CC BY-NC 2.0", False, "BLOCKED_NC_ND"),
                                        ("CC BY-ND 4.0", False, "BLOCKED_NC_ND"), ("All rights reserved", False, "UNKNOWN"),
                                        ("UNKNOWN", False, "UNKNOWN")])
def test_licence_classes(lic, ok, cls):
    a = assets.make_asset(file="x.jpg", licence=lic, author="A. Author", source="Wikimedia Commons", watermark="none")
    r = assets.rights_gate(a)
    assert r["publishable"] is ok and r["licence_class"] == cls


def test_gate_rules():
    base = dict(file="x.jpg", source="Commons", author="A", watermark="none")
    assert not assets.rights_gate(assets.make_asset(licence="LICENSED", **base))["publishable"]          # no proof
    assert assets.rights_gate(assets.make_asset(licence="LICENSED", authorisation="contract #12", **base))["publishable"]
    assert not assets.rights_gate(assets.make_asset(file="y.jpg", source="Commons", licence="CC BY 4.0"))["publishable"]  # no author
    assert not assets.rights_gate(assets.make_asset(licence="CC0", **dict(base, watermark="present")))["publishable"]
    r = assets.rights_gate(assets.make_asset(licence="CC0", width=800, height=600, date="2022-01-01", pictured_team="Bucks",
                                             current_team="Heat", **base), event_date="2026-12-20")
    assert {"low_resolution", "file_photo_label_needed", "other_club_jersey_risk"} <= set(r["flags"])
    assert r["publishable"]          # flags are warnings for the editor, not blocks


def test_requirements_and_queries():
    s = PLAN["stories"][1]
    req = assets.requirements(s)
    kinds = [r["kind"] for r in req]
    assert "player" in kinds and "stat" in kinds and "real_video" in kinds
    p = next(r for r in req if r["kind"] == "player")
    assert any('"Steph Curry"' in q and "2026" in q for q in p["queries"]["commons"])
    assert all("license=cc0,by,by-sa" in q for q in p["queries"]["openverse"])
    assert next(r for r in req if r["kind"] == "stat")["rights_needed"] is False
    ahly = assets.requirements(PLAN["stories"][7])
    assert {"trophy", "map"} <= {r["kind"] for r in ahly}


def test_credit_line():
    a = assets.make_asset(file="x.jpg", licence="CC BY-SA 4.0", author="Clément Bardot", date="2024-08-03", event_date="2026-12-20",
                          source="Commons")
    assert assets.credit_line(a, "Paris") == "Paris, 2024 (file) · Clément Bardot / CC BY-SA 4.0"
