import copy, json, shutil
from pathlib import Path

import pytest

from e2aweekly import assets, qa

HERE = Path(__file__).parent
REPO = HERE.parent.parent
V = Path("/mnt/project-files/E2A_WEEKLY/EP001/V001")
MASTER = V / "E2A_Weekly_EP001_V001_MASTER.mp4"
PROPS = REPO / "template/weekly/episodes/ep001/props.json"
PLAN = json.loads((HERE / "fixtures/ep001_plan.json").read_text())
need_master = pytest.mark.skipif(not MASTER.exists() or not shutil.which("ffmpeg"), reason="EP001 master / ffmpeg not available")


@pytest.fixture(scope="module")
def report(tmp_path_factory):
    out = tmp_path_factory.mktemp("qa")
    reg = assets.parse_licenses_md((REPO / "template/weekly/episodes/ep001/LICENSES.md").read_text())
    return qa.run(str(MASTER), str(PROPS), PLAN, None, reg, str(out)), out


def by_id(rep):
    return {c["id"]: c for c in rep["checks"]}


@need_master
def test_ep001_master_audio_and_technical(report):
    rep, _ = report
    c = by_id(rep)
    m = rep["measurements"]["audio"]
    assert -15 <= m["integrated_lufs"] <= -13 and m["true_peak_dbtp"] <= -1.0     # QC_REPORT: −14.0 / −1.3
    for k in ("A1", "A2", "A3", "A4", "A5", "T1", "T2", "T3", "T4", "T6", "V1", "V3", "R2", "R4", "J1", "J2", "J3", "J5"):
        assert c[k]["status"] == "PASS", c[k]
    assert c["V2"]["status"] == "WARN"          # static holds 29.8–31.9 s and end card (documented in QC_REPORT)
    assert any(abs(f["start"] - 29.77) < 0.3 for f in rep["measurements"]["video"]["freezes"])
    assert rep["overall_auto"] in ("PASS", "WARN")


@need_master
def test_human_items_always_pending(report):
    rep, out = report
    pend = [c for c in rep["checks"] if c["level"] != "auto" and c["level"] != "ai_review"]
    assert pend and all(c["status"] == "PENDING" for c in pend)
    assert {"J7", "R5", "A6", "V6", "P1"} <= set(rep["human_pending"])
    assert "never auto-approved" in rep["verdict"]
    assert json.loads((out / "QA_REPORT.json").read_text())["overall_auto"] == rep["overall_auto"]
    md = (out / "QA_REPORT.md").read_text()
    assert "| A1 | AUDIO | auto | PASS |" in md


def test_journalism_failures_without_media():
    plan = copy.deepcopy(PLAN)
    plan["stories"][0]["claims"][0]["status"] = "PENDING"
    plan["stories"][1]["event_date"] = "2026-11-01"
    plan["stories"][2]["headline"] = "12 STRAIGHT WINS"
    rep = qa.run(None, None, plan)
    c = by_id(rep)
    assert c["J1"]["status"] == "FAIL" and c["J3"]["status"] == "FAIL" and c["J5"]["status"] == "FAIL"
    assert c["A0"]["status"] == "NOT_RUN" and c["T0"]["status"] == "NOT_RUN"
    assert rep["overall_auto"] == "FAIL" and rep["verdict"] == "BLOCKED"


def test_rights_and_visual_from_props():
    props = json.loads(PROPS.read_text())
    props["shots"][1] = dict(props["shots"][1]); props["shots"][1].pop("credit")
    props["shots"][2] = dict(props["shots"][2], end=props["shots"][2]["start"] + 0.2)
    props["sfx"] = props["sfx"] + [{"t": 1.0, "id": "99_sports/ball_bounce_a", "gain": -10}]
    rep = qa.run(None, props, None, None, [assets.make_asset(file="a.jpg", licence="CC BY-NC 2.0", author="x", source="s")])
    c = by_id(rep)
    assert c["R2"]["status"] == "FAIL" and c["R4"]["status"] == "FAIL" and c["R1"]["status"] == "FAIL"
    assert c["R3"]["status"] == "FAIL"          # no voice/music provenance in this register
    assert c["V5"]["status"] == "FAIL" and c["V4"]["status"] in ("PASS", "WARN")


def test_faststart_parser(tmp_path):
    f = tmp_path / "x.mp4"
    f.write_bytes((16).to_bytes(4, "big") + b"ftypisom" + b"\0" * 4 + (8).to_bytes(4, "big") + b"mdat" + (8).to_bytes(4, "big") + b"moov")
    assert qa.faststart(str(f)) == {"atoms": ["ftyp", "mdat", "moov"], "faststart": False}
