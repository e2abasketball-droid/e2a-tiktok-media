"""GEV2: the bodies are not in the repository, so the one command that makes them must always start from the same base.
Checked by hand on 23 Dec 2026: `bodies.py --all` from an empty folder gave the ten shared files again, byte by byte (71 s, two jobs)."""
import json
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / 'tools' / 'gev2'))
import bodies  # noqa: E402


def test_old_plays_are_baked_with_the_compiled_v33(tmp_path):
    f = tmp_path / 'x.json'
    for play, want in (({}, ['--set', 'v33=compile']), ({'v33': None}, ['--set', 'v33=compile']), ({'v33': 'compile'}, [])):
        f.write_text(json.dumps(play))
        assert bodies.mode(str(f)) == want


def test_the_two_plays_that_need_it():
    for p, n in (('spain-a-roll-ss', 2), ('hammer-a-skip-ss', 2), ('zo-main', 0), ('gev2-spain', 0)):
        assert len(bodies.mode(str(R / f'template/tactical/plays/{p}.json'))) == n
