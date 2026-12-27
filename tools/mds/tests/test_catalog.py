"""Tests for tools/mds/mds_catalog.py with a self-contained fixture repo (tmp dir)."""
import copy
import json
import pathlib
import shutil
import sys

import pytest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import mds_catalog  # noqa: E402

FIX = HERE / "fixtures" / "catalog" / "transitions.json"


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "template/src/mds/fixture").mkdir(parents=True)
    (tmp_path / "template/src/mds/fixture/fx.tsx").write_text("export const fixtureWipe = () => null;\nexport {other};\n")
    (tmp_path / "motion-system/catalog").mkdir(parents=True)
    (tmp_path / "motion-system/profiles").mkdir(parents=True)
    for p in ("weekly", "tactical"):
        (tmp_path / f"motion-system/profiles/{p}.json").write_text("{}")
    shutil.copy(FIX, tmp_path / "motion-system/catalog/transitions.json")
    return tmp_path


def run(repo, *extra):
    return mds_catalog.main(["--root", str(repo), *extra])


def entries(repo):
    return json.loads((repo / "motion-system/catalog/transitions.json").read_text())


def write(repo, es, name="transitions.json"):
    (repo / "motion-system/catalog" / name).write_text(json.dumps(es))


def test_valid_fixture_generates_outputs(repo):
    assert run(repo) == 0
    md = (repo / "motion-system/CATALOG.md").read_text()
    assert "tr.fixture-wipe" in md and "## transitions" in md
    idx = json.loads((repo / "motion-system/catalog/index.json").read_text())
    assert idx["count"] == 1 and idx["components"][0]["id"] == "tr.fixture-wipe"
    assert run(repo, "--check") == 0  # index.json itself is not read as a module file


@pytest.mark.parametrize("mutate,needle", [
    (lambda e: e.update(file="template/src/mds/fixture/missing.tsx"), "does not exist"),
    (lambda e: e.update(export="notThere"), "not exported"),
    (lambda e: e.update(status="approved"), "approved_by_owner"),
    (lambda e: e.update(status="done"), "not in"),
    (lambda e: e.update(id="ty.fixture-wipe"), "belongs to module"),
    (lambda e: e.update(profiles=["nope"]), "unknown profile"),
    (lambda e: e.pop("purpose"), "purpose: required"),
    (lambda e: e.update(id="Bad Id"), "does not match"),
])
def test_errors_detected(repo, capsys, mutate, needle):
    es = entries(repo)
    mutate(es[0])
    write(repo, es)
    assert run(repo, "--check") == 1
    assert needle in capsys.readouterr().out


def test_owner_approval_accepted(repo):
    es = entries(repo)
    es[0]["status"] = "approved"
    es[0]["approved_by_owner"] = {"date": "2026-12-27", "message": "owner OK in thread"}
    write(repo, es)
    assert run(repo, "--check") == 0


def test_duplicate_ids_across_files(repo, capsys):
    es = entries(repo)
    write(repo, copy.deepcopy(es), "lab.json")
    assert run(repo, "--check") == 1
    assert "duplicate id" in capsys.readouterr().out


def test_components_wrapper_and_invalid_json(repo, capsys):
    write(repo, {"components": entries(repo)})
    assert run(repo, "--check") == 0
    (repo / "motion-system/catalog/broken.json").write_text("{nope")
    assert run(repo, "--check") == 1
    assert "invalid JSON" in capsys.readouterr().out


def test_export_detection_forms():
    assert mds_catalog.exported("export function ballWipe() {}", "ballWipe", ".tsx")
    assert mds_catalog.exported("const a=1; export {a, ballWipe};", "ballWipe", ".tsx")
    assert mds_catalog.exported("export const ballWipe = 1", "ballWipe", ".ts")
    assert not mds_catalog.exported("const ballWipe = 1", "ballWipe", ".ts")
    assert mds_catalog.exported("def enforce(sel):\n  pass", "enforce", ".py")


def test_real_catalog_dir_validates_if_present():
    """The real repo catalog (written by the other MDS modules) must pass --check once it exists."""
    cat = mds_catalog.ROOT / "motion-system" / "catalog"
    if not [p for p in cat.glob("*.json") if p.name not in ("schema.json", "index.json")]:
        pytest.skip("no module catalog files yet")
    assert mds_catalog.main(["--check"]) == 0
