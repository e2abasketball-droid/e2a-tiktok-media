"""Tests for motion-system/profiles/*.json via tools/mds/mds_profiles.py."""
import copy
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import mds_profiles as mp  # noqa: E402

IDS = ["tactical", "coaching-lab", "weekly", "stories", "creative-studio", "team-tours", "learn"]


def test_all_seven_profiles_exist():
    assert sorted(mp.profile_ids()) == sorted(IDS)


@pytest.mark.parametrize("pid", IDS)
def test_profile_valid(pid):
    E, _ = mp.validate(mp.load_profile(pid))
    assert E == []


@pytest.mark.parametrize("pid", IDS)
def test_owner_limits(pid):
    p = mp.load_profile(pid)
    assert p["pacing"]["max_silence_s"] <= 2.9
    assert p["density"]["max_tactical_overlays"] <= 2
    assert p["density"]["max_simultaneous_animated"] <= 3
    assert p["sfx"]["events_per_40s"][1] <= 10
    assert set(p["transitions"]["allowed"]).isdisjoint(p["transitions"]["forbidden"])
    covered = set(p["transitions"]["allowed"]) | set(p["transitions"]["forbidden"]) | set(p["transitions"]["discouraged"])
    assert covered == mp.TRANSITION_IDS  # every one of the 30 transitions is classified


def test_tactical_profile_restraint():
    t = mp.load_profile("tactical")
    assert "tr.split-reveal" in t["transitions"]["forbidden"]  # no split-screen during gameplay
    assert t["photo"]["allowed"] is False
    assert t["subtitles"]["style"] == "sports-minimal"


@pytest.mark.parametrize("field,value,needle", [
    (("pacing", "max_silence_s"), 4.0, "max_silence_s"),
    (("density", "max_tactical_overlays"), 3, "max_tactical_overlays"),
    (("motion", "personality"), "bouncy", "personality"),
    (("subtitles", "style"), "karaoke", "subtitles.style"),
    (("sfx", "library"), "public/sfx/", "sfx.library"),
])
def test_validator_rejects(field, value, needle):
    p = copy.deepcopy(mp.load_profile("weekly"))
    p[field[0]][field[1]] = value
    E, _ = mp.validate(p)
    assert any(needle in e for e in E), E


def test_forbidden_transition_cannot_be_recommended():
    p = copy.deepcopy(mp.load_profile("tactical"))
    p["components"]["tr"].append("tr.split-reveal")
    E, _ = mp.validate(p)
    assert any("forbidden" in e for e in E)


def test_cli_check_passes(capsys):
    assert mp.main(["--check"]) == 0
    assert "7 profile(s), 0 error(s)" in capsys.readouterr().out
