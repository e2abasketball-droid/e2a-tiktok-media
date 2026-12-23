#!/usr/bin/env python3
"""E2A Lab S2 studio3 (6.2): TACTICAL VIDEO GENERATOR from a coach request (one entry point).

  python3 -I tools/lab/studio/coach_request.py request.json --out DIR [--render] [--skip-ts-qc]

request.json (schema e2a.lab.coach_request/v1):
  {"request_id": "demo-01", "concept": "High pick and roll, corner lift",
   "input": {"board": "tools/lab/playbook/boards/<x>.playbook.json"}        # board JSON (e2a.playbook/v1), path or inline object
            | {"text": "O1 uses a high screen from O5 ..."},              # free text: needs a text->board engine (hook below)
   "club":  {"brand_json": "template/src/lab/brands/<ID>.json"}           # existing brand
            | {"name": "...", "short": "AB", "type": "club", "colors": "#123456,#ABCDEF", "tone": "matchday"},  # onboarded
   "max_s": 6, "branch": "A", "identity_overrides": {...}}                # optional

Pipeline (orchestration only, nothing re-implemented):
  1 input   board JSON as is; text -> TEXT2PLAY_HOOK (tools/lab/bbintel/text2play.py `text_to_board(text, play_id, name)`; when that
            module exists; it does not on this branch -> status BLOCKED_TEXT_INPUT, exit 3, with the message to send a board)
  2 club    brand JSON as is, or tools/lab/client/onboard_brand.py with the club colours (validated brand file + crest into DIR)
  3 play    tools/lab/playbook/pb2v.py board -> canonical play + validation + reads + cut plan + factory spec + factory run
            (silent candidate only with --render; E2A identity, VILab3D)
  4 skin    tools/lab/studio/club_identity.py on the pb2v factory spec -> LabClubIdentity props in the club's visual language
            (same validated play, factory camera keys reused)
Writes DIR/REQUEST_REPORT.json + .md. Exit 0 PASS/WARN, 1 a stage FAILED, 2 unreadable request, 3 BLOCKED (text input).
Never contacts anyone, never publishes; the coach review of the basketball is always REQUIRED.
"""
import argparse
import glob
import importlib.util
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(LAB))
TEMPLATE = os.path.join(REPO, 'template')
TEXT2PLAY_HOOK = os.path.join(LAB, 'bbintel', 'text2play.py')   # TEAM A module (session 2, merged)
REQ_CREST_DIR = os.path.join(TEMPLATE, 'public', 'lab', 'requests')  # git-ignored (generated crests of request brands)


def _abs(p):
    return p if os.path.isabs(p) else os.path.join(REPO, p)


def text_to_board(text, concept, hook=TEXT2PLAY_HOOK):
    """-> (board dict | None, note). The single place where free text becomes a board."""
    if not os.path.exists(hook):
        return None, ('text input needs the text->board engine (expected ' + os.path.relpath(hook, REPO) + ', function '
                      'text_to_board(text, concept) -> e2a.playbook/v1 dict); it is not on this branch. Send the play as a board '
                      'JSON (interactive/playbook editor export) in input.board.')
    spec = importlib.util.spec_from_file_location('text2play', hook)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    pid = 'lab-req-' + (re.sub(r'[^a-z0-9]+', '-', (concept or 'request').lower()).strip('-')[:32] or 'request')
    return mod.text_to_board(text, play_id=pid, name=concept), 'text2play: ' + os.path.relpath(hook, REPO)


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:40] or 'request'


def stage_club(req, out, skip_ts_qc):
    c = req['club']
    if c.get('brand_json'):
        bp = _abs(c['brand_json'])
        b = json.load(open(bp))
        crest = c.get('crest') or f"lab/brands/{b['client_id']}_crest.png"
        return 'PASS', {'brand_json': bp, 'crest': crest, 'source': 'existing brand file'}
    cid = 'REQ_' + slug(req['request_id']).upper().replace('-', '_')[:24]
    bdir = os.path.join(out, 'brand')
    crest_dir = os.path.join(REQ_CREST_DIR, cid)
    os.makedirs(crest_dir, exist_ok=True)
    cmd = [sys.executable, '-I', os.path.join(LAB, 'client', 'onboard_brand.py'), '--name', c['name'], '--short', c['short'],
           '--type', c.get('type', 'club'), '--colors', c['colors'], '--id', cid, '--out', bdir, '--crest-dir', crest_dir]
    if c.get('tone'):
        cmd += ['--tone', c['tone']]
    if skip_ts_qc:
        cmd.append('--skip-ts-qc')
    p = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    open(os.path.join(out, 'onboard.log'), 'w').write(p.stdout + '\n' + p.stderr)
    bp = os.path.join(bdir, cid + '.json')
    if p.returncode or not os.path.exists(bp):
        return 'FAIL', {'error': 'onboard_brand.py refused the club colours (see onboard.log)', 'rc': p.returncode, 'tail': (p.stdout + p.stderr)[-600:]}
    crest = os.path.relpath(glob.glob(os.path.join(crest_dir, cid + '_*.png'))[0], os.path.join(TEMPLATE, 'public'))
    return 'PASS', {'brand_json': bp, 'crest': crest, 'source': 'onboard_brand.py (generated, concept identity)'}


def run(req, out, render=False, skip_ts_qc=False, hook=TEXT2PLAY_HOOK):
    t_start = time.monotonic()
    os.makedirs(out, exist_ok=True)
    rep = {'schema': 'e2a.lab.coach_request_report/v1', 'request_id': req.get('request_id'), 'concept': req.get('concept'),
           'stages': [], 'status': None, 'review': 'REQUIRED: coach review of the basketball; owner for anything published'}

    def stage(name, status, info, t0):
        rep['stages'].append({'stage': name, 'status': status, 'seconds': round(time.monotonic() - t0, 2), **info})
        return status

    # 1 input
    t0 = time.monotonic()
    inp = req.get('input') or {}
    if 'board' in inp:
        bd = inp['board']
        if isinstance(bd, dict):
            bp = os.path.join(out, 'board.playbook.json')
            json.dump(bd, open(bp, 'w'), indent=1)
        else:
            bp = _abs(bd)
        if not os.path.exists(bp):
            stage('input', 'FAIL', {'error': f'board not found: {bd}'}, t0)
            return finish(rep, out, 'FAIL', t_start)
        stage('input', 'PASS', {'kind': 'board', 'board': os.path.relpath(bp, REPO) if bp.startswith(REPO) else bp}, t0)
    elif 'text' in inp:
        board, note = text_to_board(inp['text'], req.get('concept', ''), hook)
        if board is None:
            stage('input', 'BLOCKED', {'kind': 'text', 'note': note}, t0)
            return finish(rep, out, 'BLOCKED_TEXT_INPUT', t_start)
        bp = os.path.join(out, 'board.playbook.json')
        json.dump(board, open(bp, 'w'), indent=1)
        stage('input', 'PASS', {'kind': 'text', 'note': note}, t0)
    else:
        stage('input', 'FAIL', {'error': 'input needs "board" or "text"'}, t0)
        return finish(rep, out, 'FAIL', t_start)
    # 2 club
    t0 = time.monotonic()
    st, club = stage_club(req, out, skip_ts_qc)
    stage('club', st, club, t0)
    if st == 'FAIL':
        return finish(rep, out, 'FAIL', t_start)
    # 3 play: pb2v
    t0 = time.monotonic()
    pdir = os.path.join(out, 'pb2v')
    cmd = [sys.executable, '-I', os.path.join(LAB, 'playbook', 'pb2v.py'), bp, '--out', pdir, '--max-s', str(req.get('max_s', 6))]
    if req.get('branch'):
        cmd += ['--branch', req['branch']]
    if render:
        cmd.append('--render')
    p = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    open(os.path.join(out, 'pb2v.log'), 'w').write(p.stdout[-20000:] + '\n--- stderr ---\n' + p.stderr[-6000:])
    pr = os.path.join(pdir, 'PB2V_REPORT.json')
    if not os.path.exists(pr):
        stage('play', 'FAIL', {'error': 'pb2v wrote no report', 'tail': (p.stdout + p.stderr)[-500:]}, t0)
        return finish(rep, out, 'FAIL', t_start)
    R = json.load(open(pr))
    specs = glob.glob(os.path.join(pdir, 'factory', '*.spec.json'))
    errs = [e for ph in R.get('phases', []) for e in (ph.get('errors') or []) if e.get('level', 'ERROR') == 'ERROR']
    info = {'pb2v_report': os.path.relpath(pr, out), 'rc': p.returncode, 'spec': specs[0] if specs else None,
            'errors_for_the_coach': [{k: e.get(k) for k in ('check', 'message', 'fix', 'where') if e.get(k)} for e in errs][:12]}
    cand = glob.glob(os.path.join(pdir, 'factory', 'run', '*.mp4'))
    if cand:
        info['candidate_e2a'] = cand[0]
    st = 'FAIL' if p.returncode == 1 or not specs else 'PASS'
    stage('play', st, info, t0)
    if st == 'FAIL':
        return finish(rep, out, 'FAIL', t_start)
    # 4 club skin of the same play
    t0 = time.monotonic()
    sdir = os.path.join(out, 'club_identity')
    cam = os.path.join(pdir, 'factory', 'run', 'camera', 'keys.json')
    argv = [club['brand_json'], specs[0], '--out', sdir, '--crest', club['crest']]
    if os.path.exists(cam):
        argv += ['--camera-json', cam]
    if req.get('identity_overrides'):
        op = os.path.join(out, 'identity_overrides.json')
        json.dump(req['identity_overrides'], open(op, 'w'))
        argv += ['--overrides', op]
    p = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'club_identity.py')] + argv, cwd=REPO, capture_output=True, text=True)
    ok = p.returncode == 0 and os.path.exists(os.path.join(sdir, 'props.json'))
    stage('club_skin', 'PASS' if ok else 'FAIL', {'props': os.path.join(sdir, 'props.json'), 'summary': (p.stdout + p.stderr).strip()[-400:],
                                                  'render_hint': 'cd template && flock /tmp/lab/render.lock npx remotion render '
                                                  'src/lab/studio/entry.tsx LabClubIdentity out.mp4 --props=<props> --gl=swangle --concurrency=2 ...'}, t0)
    return finish(rep, out, 'PASS' if ok else 'FAIL', t_start)


def finish(rep, out, status, t_start):
    rep['status'] = status
    rep['seconds'] = round(time.monotonic() - t_start, 2)
    json.dump(rep, open(os.path.join(out, 'REQUEST_REPORT.json'), 'w'), indent=1)
    L = [f"# Coach request {rep['request_id']}: {status}", '', f"Concept: {rep['concept']}", '', rep['review'], '',
         '| stage | status | s | notes |', '|---|---|---|---|']
    for s in rep['stages']:
        note = s.get('note') or s.get('error') or s.get('summary') or s.get('source') or ''
        L.append(f"| {s['stage']} | {s['status']} | {s['seconds']} | {str(note)[:160]} |")
        for e in s.get('errors_for_the_coach', []):
            L.append(f"|  | fix | | {e.get('check')}: {str(e.get('fix') or e.get('message'))[:150]} |")
    open(os.path.join(out, 'REQUEST_REPORT.md'), 'w').write('\n'.join(L) + '\n')
    return rep


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('request'); ap.add_argument('--out', required=True)
    ap.add_argument('--render', action='store_true', help='render the silent E2A candidate in pb2v (shared render lock)')
    ap.add_argument('--skip-ts-qc', action='store_true', help='onboard without the TS brand QC (faster tests)')
    a = ap.parse_args(argv)
    try:
        req = json.load(open(a.request))
        assert isinstance(req, dict) and 'club' in req and 'request_id' in req
    except Exception as e:
        print('ERROR unreadable request:', e, file=sys.stderr)
        return 2
    rep = run(req, os.path.abspath(a.out), a.render, a.skip_ts_qc)
    print(f"{rep['request_id']}: {rep['status']} in {rep['seconds']} s -> {a.out}/REQUEST_REPORT.md")
    return {'PASS': 0, 'FAIL': 1, 'BLOCKED_TEXT_INPUT': 3}.get(rep['status'], 1)


if __name__ == '__main__':
    sys.exit(main())
