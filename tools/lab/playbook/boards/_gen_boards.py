#!/usr/bin/env python3
"""Writes the two pb2v test boards (e2a.playbook/v1, board frame: +x right, basket at the top, engine metres).

  python3 -I tools/lab/playbook/boards/_gen_boards.py      # -> pb2v-high-pnr-corner-lift.playbook.json (valid)
                                                            #    pb2v-broken-pass-and-travel.playbook.json (2 planted errors)
Action (generic coaching knowledge, REVIEW_REQUIRED (coach)): high ball screen, O1 goes right, the strong-side corner O3
LIFTS to the wing. X5/X1 switch. Read = X3 (the strong-side low helper):
  A  X3 sinks to tag the roller  -> kick out to O3 on the lifted wing, catch and shoot
  B  X3 follows the lift          -> the help is gone: hit O5 on the roll, layup
Wave E (pb2v2): every board now carries meta.court.doc, the Board editor model, so interactive/playbook re-opens it step by
step (its importPlaybook returns meta.court.doc as is). The editor code itself makes it: tools/lab/playbook/board_editor.mjs
runs interactive/playbook/src/court.js headless in node (no copy of the editor logic).
  * hand-authored boards (valid, broken): meta.court.doc = the editor importer's RECONSTRUCTION (0.6 s step grid; arrows that
    start mid-step and moves after the shot step are approximated). The e2a.playbook fields stay the hand-authored ones.
  * pb2v-high-pnr-corner-lift-editor.playbook.json: an EDITOR-NATIVE board = the editor's own Export of a cleaned doc
    (zero-length via points dropped, the passer holds in the pass step, O1's dribble ends squared to the wing in A).
    Export -> import -> export is the identity, and it passes pb2v phases 1-4 (tools/tests/test_lab_pb2v.py).
Needs node (>= 22). The pipeline (tools/lab/playbook/pb2v.py) only reads the e2a.playbook/v1 fields.
"""
import copy
import json
import math
import os
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PLAYERS = [{'id': f'O{i}', 'team': 'O'} for i in range(1, 6)] + [{'id': f'X{i}', 'team': 'X'} for i in range(1, 6)]
START = {'O1': [0, 8.6], 'O2': [-5.2, 6.0], 'O3': [6.6, 1.2], 'O4': [-6.6, 1.2], 'O5': [2.4, 5.4],
         'X1': [0, 7.4], 'X2': [-4.3, 5.2], 'X3': [5.7, 1.9], 'X4': [-5.6, 1.5], 'X5': [1.9, 4.5]}
GUARDS = {'X1': 'O1', 'X2': 'O2', 'X3': 'O3', 'X4': 'O4', 'X5': 'O5'}
ROLES = {'O1': 'Ball handler', 'O5': 'Screener', 'O3': 'Corner lift', 'O2': 'Weak-side wing', 'O4': 'Weak-side corner',
         'X1': 'On O1', 'X2': 'On O2', 'X3': 'Strong-side helper (THE READ)', 'X4': 'On O4', 'X5': 'On O5'}

# shared steps 1-2 (screen, then the dribble off it while O3 lifts); identical in both branches until X3 decides at 1.6 s
COMMON = {
    'O5': [{'kind': 'screen_set', 't0': 0, 'via': [[1.788, 6.275]], 'to': [0.9, 7.5], 'dur': 1.4},
           {'kind': 'cut', 't0': 2.0, 'via': [[0.525, 6.312], [0.2, 5.35], [-0.2, 4.35]], 'to': [-0.5, 3.6], 'dur': 1.333},
           {'kind': 'cut', 't0': 3.333, 'via': [], 'to': [-0.9, 2.6], 'dur': 1.0}],
    'X5': [{'kind': 'defend', 't0': 0, 'via': [[1.4, 5.5]], 'to': [0.9, 6.4], 'dur': 1.4},
           {'kind': 'switch', 't0': 1.4, 'via': [[2.1, 6.15]], 'to': [3.2, 5.7], 'dur': 1.933}],
    'O1': [{'kind': 'dribble', 't0': 1.4, 'via': [[1.125, 8.3], [1.987, 7.6]], 'to': [2.8, 6.6], 'dur': 1.933}],
    'X1': [{'kind': 'switch', 't0': 1.4, 'via': [[-0.525, 6.525]], 'to': [-1.0, 5.0], 'dur': 1.933},
           {'kind': 'defend', 't0': 3.333, 'via': [], 'to': [-1.3, 4.3], 'dur': 1.0}],
    'O3': [{'kind': 'cut', 't0': 1.6, 'via': [[6.8, 3.2]], 'to': [6.1, 6.6], 'dur': 1.7}],
}
SCREENS = [{'screener': 'O5', 'target': 'X1', 'user': 'O1', 'from': 1.4, 'to': 2.0, 'kind': 'ball'}]


def branch(bid, label, cue, answer, x3, ball, duration, phases, marks, o1_extra=()):
    mv = copy.deepcopy(COMMON)
    mv['X3'] = x3
    mv['O1'] += list(o1_extra)
    return {'id': bid, 'label': label, 'read': {'by': 'defense', 'cue': cue, 'answer': answer}, 'duration': duration,
            'roles': ROLES, 'guards': GUARDS, 'start': START, 'movements': mv, 'ball': ball, 'screens': SCREENS,
            'cues': {x: [{'type': 'stance', 'from': 0, 'to': duration, 'face': o}] for x, o in GUARDS.items()},
            'phases': phases, 'marks': marks, 'claims': [], 'camera': [{'t': 0, 'preset': 'overview'}],
            'engine': {'squareUp': True}}


def board_valid():
    a = branch('A', 'X3 sinks to tag the roll -> kick out to the lift', 'X3 sinks into the lane to tag the roller O5',
               'Kick out to O3 on the lifted wing: catch and shoot',
               [{'kind': 'help', 't0': 1.6, 'via': [[4.4, 2.4]], 'to': [2.2, 3.0], 'dur': 1.733},
                {'kind': 'closeout', 't0': 3.85, 'via': [], 'to': [4.9, 5.6], 'dur': 1.4}],
               [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.4},
                {'type': 'dribble', 'player': 'O1', 'from': 1.4, 'to': 3.733},
                {'type': 'hold', 'player': 'O1', 'from': 3.733, 'to': 3.85},
                {'type': 'pass', 'from': 'O1', 'to': 'O3', 't0': 3.85, 't1': 4.16, 'style': 'chest'},
                {'type': 'hold', 'player': 'O3', 'from': 4.16, 'to': 4.56},
                {'type': 'shot', 'player': 'O3', 't0': 4.56, 't1': 5.66, 'make': True, 'three': True}],
               6.1,
               [{'id': 's1', 'name': 'Screen', 'from': 0, 'to': 1.4}, {'id': 's2', 'name': 'Drive + lift', 'from': 1.4, 'to': 3.333},
                {'id': 's3', 'name': 'Kick-out', 'from': 3.333, 'to': 4.56}, {'id': 's4', 'name': 'Shot', 'from': 4.56, 'to': 6.1}],
               {'start': 0, 'step2': 1.4, 'step3': 3.333, 'release': 4.56, 'end': 6.1},
               # O1 squares his hips to the wing: one more dribble to the right before the kick-out
               o1_extra=[{'kind': 'dribble', 't0': 3.333, 'via': [], 'to': [3.3, 6.6], 'dur': 0.4}])
    b = branch('B', 'X3 follows the lift -> hit the roller', 'X3 follows O3 up to the wing (no help at the rim)',
               'Hit O5 on the roll: layup',
               [{'kind': 'defend', 't0': 1.6, 'via': [[6.0, 3.2]], 'to': [5.3, 5.6], 'dur': 1.7}],
               [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.4},
                {'type': 'dribble', 'player': 'O1', 'from': 1.4, 'to': 3.333},
                {'type': 'hold', 'player': 'O1', 'from': 3.333, 'to': 3.728},
                {'type': 'pass', 'from': 'O1', 'to': 'O5', 't0': 3.728, 't1': 4.333, 'style': 'chest'},
                {'type': 'hold', 'player': 'O5', 'from': 4.333, 'to': 4.683},
                {'type': 'layup', 'player': 'O5', 't0': 4.683, 't1': 5.133, 'make': True}],
               5.933,
               [{'id': 's1', 'name': 'Screen', 'from': 0, 'to': 1.4}, {'id': 's2', 'name': 'Drive + lift', 'from': 1.4, 'to': 3.333},
                {'id': 's3', 'name': 'Pass to the roll', 'from': 3.333, 'to': 4.333}, {'id': 's4', 'name': 'Layup', 'from': 4.333, 'to': 5.933}],
               {'start': 0, 'step2': 1.4, 'step3': 3.333, 'release': 4.683, 'end': 5.933})
    return {'schema': 'e2a.playbook/v1', 'id': 'lab-board-pb2v-high-pnr-corner-lift', 'name': 'High PnR, corner lift: read X3',
            'status': 'REVIEW_REQUIRED (coach)', 'review_notes': ['pb2v test board (Innovation Lab Wave D); generic coaching knowledge, not live-verified'],
            'source': {'kind': 'pb2v-test-board', 'version': 1}, 'court': {'type': 'half', 'units': 'm', 'frame': 'engine', 'coach_x_sign': 1},
            'format': '5v5', 'defense': 'man', 'players': PLAYERS, 'default_branch': 'A', 'branches': [a, b]}


def board_broken():
    """Same action with 2 planted errors a coach could draw by mistake:
    A: X5's switch arrow ends ON the kick-out line O1 -> O3 (the pass flies through his body)
    B: O5 walks 2 m toward the rim after the catch, holding the ball, before the layup (a travel)"""
    pb = board_valid()
    pb['id'] = 'lab-board-pb2v-broken-pass-and-travel'
    pb['name'] = 'BROKEN on purpose: pass through a defender + travel'
    a, b = pb['branches']
    a['movements']['X5'][1]['to'] = [4.4, 6.55]
    b['movements']['O5'].append({'kind': 'cut', 't0': 4.43, 'via': [], 'to': [0.3, 1.0], 'dur': 0.9})
    b['ball'][4]['to'] = 5.383
    b['ball'][5].update(t0=5.383, t1=5.833)
    b['marks']['release'] = 5.383
    return pb


BRIDGE = os.path.join(os.path.dirname(HERE), 'board_editor.mjs')


def editor(cmd, pb):
    """run the Board editor's own code (court.js, headless) on a board: cmd import -> doc, export -> board, withdoc -> board + doc"""
    with tempfile.TemporaryDirectory() as td:
        a, b = os.path.join(td, 'in.json'), os.path.join(td, 'out.json')
        json.dump(pb, open(a, 'w'))
        p = subprocess.run(['node', BRIDGE, cmd, a, b], capture_output=True, text=True)
        if p.returncode:
            raise RuntimeError(f'board_editor.mjs {cmd}: {p.stderr.strip()}')
        return json.load(open(b))


def clean_doc(doc, squared=None):
    """make an editor doc that the editor exports to a valid play: drop via points within 5 cm of the previous point or of the
    arrow end (zero-length legs = repeated track times), the passer HOLDS in the step of his pass (the editor releases the pass
    at the end of the step, so a moving passer would release mid-stride), optional {branch: {player: spot}} squared-up ends."""
    for b in doc['branches']:
        st = b['steps']
        for k, s in enumerate(st):
            nx = st[k + 1] if k + 1 < len(st) else None
            for pid, m in list(s['moves'].items()):
                pts, prev = [], s['pos'][pid]
                for v in m.get('via') or []:
                    if math.dist(v, prev) > 0.05 and (nx is None or math.dist(v, nx['pos'][pid]) > 0.05):
                        pts.append(v)
                        prev = v
                m['via'] = pts
            if s.get('pass') and nx and s['pass']['from'] in s['moves']:
                p = s['pass']['from']
                del s['moves'][p]
                for j in range(k + 1, len(st)):
                    st[j]['pos'][p] = list(s['pos'][p])
        for pid, spot in ((squared or {}).get(b['id']) or {}).items():
            k = next(i for i, s in enumerate(st) if pid in s['moves'] and s['moves'][pid]['type'] == 'dribble' and
                     not any(pid in x['moves'] for x in st[i + 1:]))
            for j in range(k + 1, len(st)):
                st[j]['pos'][pid] = list(spot)
    return doc


def board_editor_native():
    doc = editor('import', board_valid())
    doc = clean_doc(doc, squared={'A': {'O1': [3.3, 6.6]}})
    doc['name'] = 'High PnR, corner lift: read X3 (editor)'
    pb = editor('export', {'schema': 'e2a.playbook/v1', 'meta': {'court': {'version': 1, 'doc': doc}}})
    return pb   # untouched: byte-for-byte what the editor's Export button writes (round trip = identity)


if __name__ == '__main__':
    for name, pb in (('pb2v-high-pnr-corner-lift', editor('withdoc', board_valid())),
                     ('pb2v-broken-pass-and-travel', editor('withdoc', board_broken())),
                     ('pb2v-high-pnr-corner-lift-editor', board_editor_native())):
        p = os.path.join(HERE, name + '.playbook.json')
        json.dump(pb, open(p, 'w'), indent=1)
        print(p)
