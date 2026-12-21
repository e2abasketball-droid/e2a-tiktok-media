"""pipeline10 shared constants and helpers (one module so run.py as __main__ and stages.py share the same StageFail)."""
import hashlib
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))

STAGES = ['idea', 'play', 'gates', 'script', 'edit', 'render', 'qc', 'package']
FORMATS = ['iq', 'wrongright', 'three', 'mind', 'detail', 'euro', 'reel']
DONE = ('PASS', 'WARN', 'SKIPPED')
SCHEMA = 'e2a.lab.pipeline/v1'


class StageFail(Exception):
    """a stage FAILED for a stated reason (the pipeline stops honestly)."""

    def __init__(self, reason, details=None):
        super().__init__(reason)
        self.reason = reason
        self.details = details or {}


# ------------------------------------------------------------------------------------------------ hashing / versions
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def sha_json(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()


_GIT = None


def git_head():
    global _GIT
    if _GIT is None:
        try:
            _GIT = subprocess.run(['git', 'rev-parse', '--short=10', 'HEAD'], cwd=REPO, capture_output=True, text=True).stdout.strip() or '?'
        except Exception:
            _GIT = '?'
    return _GIT


def tool_versions(files):
    out = {}
    for f in files:
        p = os.path.join(REPO, f)
        out[f] = sha256_file(p)[:12] if os.path.exists(p) else 'MISSING'
    return out


