"""E2A Graphics Engine V2: all GEV2 tests and the tests of the Lab run in ONE Python process, so a short module name may exist only once.

    python3 -m pytest -q tools/tests/test_gev2_imports.py

A module of tools/gev2 that has the same file name as one of tools/lab is imported by its full name (`from gev2.ball import states`),
never by the short one: the first import of a process wins and the other test file would get the wrong module."""
import ast
import os
import subprocess
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
GEV2, LAB = os.path.join(REPO, 'tools', 'gev2'), os.path.join(REPO, 'tools', 'lab')


def modules(folder):
    return {f[:-3]: os.path.join(d, f) for d, _, fs in os.walk(folder) for f in fs if f.endswith('.py') and f != '__init__.py'}


def short_imports(path):
    """top names that a file imports by their short name"""
    out = set()
    for n in ast.walk(ast.parse(open(path).read())):
        if isinstance(n, ast.Import):
            out |= {a.name for a in n.names}
        elif isinstance(n, ast.ImportFrom) and not n.level and n.module:
            out.add(n.module)
    return out


def test_no_short_import_of_a_name_that_the_lab_has_too():
    twice = set(modules(GEV2)) & set(modules(LAB))
    assert {'common', 'states', 'run'} <= twice                 # the rule has something to watch
    tests = os.path.join(REPO, 'tools', 'tests')
    files = [*modules(GEV2).values(), *(os.path.join(tests, f) for f in os.listdir(tests) if f.startswith('test_gev2'))]
    wrong = {os.path.relpath(f, REPO): sorted(short_imports(f) & twice) for f in files if short_imports(f) & twice}
    assert not wrong, f'import these by their full name (gev2.<folder>.<module>): {wrong}'


def test_both_modules_live_in_one_process():
    code = ("import sys; sys.path[:0] = ['tools', 'tools/lab/pipeline', 'tools/lab/motion']\n"
            "from gev2.ball import common as g, states as gs\nimport common as l, states as ls\n"
            "assert g.HOLD > 0 and l.STAGES and gs.STATES and ls is not gs, 'one module hides the other'")
    r = subprocess.run([sys.executable, '-c', code], cwd=REPO, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-800:]
