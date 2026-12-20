#!/usr/bin/env python3
"""E2A Automated Video Factory (Innovation Lab, Project 08): production spec loader.

  load_spec(path_or_dict) -> dict with defaults applied, paths resolved, cross-field checks done.
  Raises SpecError with every problem found (schema + semantic), never a partial spec.

Schema: tools/lab/factory/production.schema.json (jsonschema if installed, else a minimal built-in check of the
required fields / enums used by the runner). Semantic checks the schema cannot express: plays exist, t0 < t1 inside the
play, candidate <= 9 s, lab_brand needs brand_json + crest, audio 'existing' needs a take on disk, no paid generation.
"""
import copy
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TEMPLATE = os.path.join(REPO, 'template')
PLAYS = os.path.join(TEMPLATE, 'tactical', 'plays')
SCHEMA_PATH = os.path.join(HERE, 'production.schema.json')
MAX_CANDIDATE_S = 9.0

DEFAULTS = {
    'audience': 'players and coaches 14+, English',
    'identity': {'kind': 'e2a'},
    'camera': {'mode': 'smart', 'action': 'kickout', 'max_out_of_safe_pct': 0},
    'narrator': {'voice': 'nathaniel', 'audio': 'off'},
    'music': {'mode': 'none'},
    'overlays': {'vi_layers': [], 'accent': False, 'mg': []},
    'render': {'renderer': 'auto', 'concurrency': 2},
    'validation': {'skeleton': True, 'auto_stable_overlays': True, 'test_play': False, 'lint': True, 'window_only': True, 'max_render_s_per_frame': 6, 'waivers': []},
    'cover': {'engine': 'remotion', 'kicker': 'E2A BASKETBALL IQ'},
    'caption': {'hashtags': ['#basketball', '#basketballiq', '#europeanbasketball', '#E2ABasketball'], 'cta': 'Follow for more reads.'},
}


class SpecError(ValueError):
    def __init__(self, problems):
        self.problems = list(problems)
        super().__init__('; '.join(self.problems))


def _schema():
    with open(SCHEMA_PATH) as f:
        return json.load(f)


def _schema_errors(spec):
    S = _schema()
    try:
        import jsonschema  # noqa: WPS433
    except ImportError:
        jsonschema = None
    if jsonschema is not None:
        v = jsonschema.Draft202012Validator(S)
        return [f"{'/'.join(str(p) for p in e.absolute_path) or '<root>'}: {e.message}" for e in sorted(v.iter_errors(spec), key=str)]
    # minimal fallback (fields the runner relies on)
    errs = [f'<root>: {k!r} is a required property' for k in S['required'] if k not in spec]
    for k in spec:
        if k not in S['properties']:
            errs.append(f'<root>: additional property {k!r}')
    for k in ('content_type', 'format'):
        if k in spec and spec[k] not in S['properties'][k]['enum']:
            errs.append(f'{k}: {spec[k]!r} is not one of {S["properties"][k]["enum"]}')
    return errs


def _merge(defaults, spec):
    out = copy.deepcopy(spec)
    for k, v in defaults.items():
        if isinstance(v, dict):
            out[k] = {**copy.deepcopy(v), **(out.get(k) or {})}
        else:
            out.setdefault(k, copy.deepcopy(v))
    return out


def resolve_play(pid, base=None):
    """play id -> path. Accepts ids of template/tactical/plays or a JSON path (relative to the spec or the repo)."""
    if pid.endswith('.json'):
        for root in (base, REPO, os.getcwd()):
            if root and os.path.exists(os.path.join(root, pid)):
                return os.path.abspath(os.path.join(root, pid))
        return os.path.abspath(pid)
    return os.path.join(PLAYS, pid + '.json')


def _resolve(path, base):
    if not path or os.path.isabs(path):
        return path
    for root in (base, REPO):
        if root and os.path.exists(os.path.join(root, path)):
            return os.path.abspath(os.path.join(root, path))
    return os.path.abspath(os.path.join(base or REPO, path))


def load_spec(src):
    """path or dict -> normalised spec (adds '_path', '_base', '_play_paths', '_script_lines', 'render.candidate_s')."""
    if isinstance(src, (str, os.PathLike)):
        path = os.path.abspath(src)
        with open(path) as f:
            raw = json.load(f)
        base = os.path.dirname(path)
    else:
        raw, path, base = copy.deepcopy(src), None, None
    problems = _schema_errors(raw)
    if problems:
        raise SpecError(problems)
    s = _merge(DEFAULTS, raw)
    s['_path'], s['_base'] = path, base
    # script: inline lines or a narrator script.json path
    lines = []
    if isinstance(s.get('script'), str):
        sp = _resolve(s['script'], base)
        if not os.path.exists(sp):
            problems.append(f'script: file not found {s["script"]}')
        else:
            with open(sp) as f:
                lines = json.load(f).get('lines', [])
    elif isinstance(s.get('script'), dict):
        lines = s['script']['lines']
    s['_script_lines'] = lines
    if lines and not s.get('hook'):
        s['hook'] = lines[0][1]
    # plays
    s['_play_paths'] = {}
    for p in s['plays']:
        pp = resolve_play(p['id'], base)
        if not os.path.exists(pp):
            problems.append(f'plays: {p["id"]} not found ({os.path.relpath(pp, REPO)})')
        s['_play_paths'][p['id']] = pp
    r = s['render']
    main = [p['id'] for p in s['plays'] if p.get('role', 'main') == 'main'] or [s['plays'][0]['id']]
    r.setdefault('play', main[0])
    if r['play'] not in s['_play_paths']:
        problems.append(f'render.play {r["play"]!r} is not listed in plays[]')
    if r['t1'] <= r['t0']:
        problems.append(f'render: t1 ({r["t1"]}) must be > t0 ({r["t0"]})')
    r.setdefault('candidate_s', round(r['t1'] - r['t0'], 3))
    if r['candidate_s'] > MAX_CANDIDATE_S:
        problems.append(f'render.candidate_s {r["candidate_s"]} > {MAX_CANDIDATE_S} s (3D frames cost ~1.5-3 s each)')
    rp = s['_play_paths'].get(r['play'])
    if rp and os.path.exists(rp):
        with open(rp) as f:
            dur = float(json.load(f).get('duration', 0))
        if r['t1'] > dur + 1e-6:
            problems.append(f'render.t1 {r["t1"]} beyond the play duration {dur:.3f}')
    # identity -> renderer
    idn = s['identity']
    if idn.get('kind') == 'lab_brand':
        if not idn.get('brand_json'):
            problems.append('identity: lab_brand needs brand_json')
        else:
            idn['brand_json'] = _resolve(idn['brand_json'], base)
            if not os.path.exists(idn['brand_json']):
                problems.append(f'identity.brand_json not found: {idn["brand_json"]}')
        if not idn.get('crest'):
            problems.append('identity: lab_brand needs crest (staticFile path under template/public)')
        elif not os.path.exists(os.path.join(TEMPLATE, 'public', idn['crest'])):
            problems.append(f'identity.crest not found under template/public: {idn["crest"]}')
    if r['renderer'] == 'auto':
        r['renderer'] = 'brand3d' if idn.get('kind') == 'lab_brand' else 'vi3d'
    if r['renderer'] == 'brand3d' and idn.get('kind') != 'lab_brand':
        problems.append('render.renderer brand3d needs identity.kind lab_brand (LabBrand3D derives kits from a brand JSON)')
    if s['overlays'].get('vi_layers') and r['renderer'] != 'vi3d':
        problems.append('overlays.vi_layers are drawn by the vi3d renderer only')
    # camera
    c = s['camera']
    if c['mode'] == 'fixed' and not c.get('keys'):
        problems.append('camera: fixed mode needs keys')
    if c.get('title_until', None) is None:
        c['title_until'] = -1 if r['renderer'] == 'vi3d' else 3.9   # VILab3D title stays on; LabBrand3D title ends at 3.9 s
    # audio: never generate
    n = s['narrator']
    if n['audio'] == 'existing':
        n['take'] = _resolve(n.get('take'), base) if n.get('take') else None
        if not n.get('take') or not os.path.exists(n['take']):
            problems.append('narrator: audio existing needs a take file on disk (the Lab never generates voice)')
    if n.get('words'):
        if n['audio'] != 'existing':
            problems.append('narrator.words needs audio existing (words belong to a real take)')
        n['words'] = _resolve(n['words'], base)
        if not os.path.exists(n['words']):
            problems.append(f'narrator.words not found: {n["words"]}')
    m = s['music']
    if m['mode'] == 'library':
        m['file'] = _resolve(m.get('file'), base) if m.get('file') else None
        if not m.get('file') or not os.path.exists(m['file']):
            problems.append('music: library mode needs an existing file')
    if s.get('pcd'):
        s['pcd'] = _resolve(s['pcd'], base)
    if problems:
        raise SpecError(problems)
    return s


if __name__ == '__main__':
    import sys
    try:
        sp = load_spec(sys.argv[1])
    except SpecError as e:
        print('INVALID'); [print(' -', p) for p in e.problems]; sys.exit(1)
    print(json.dumps({k: v for k, v in sp.items() if not k.startswith('_')}, indent=1))
