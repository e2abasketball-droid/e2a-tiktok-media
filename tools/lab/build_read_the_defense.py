#!/usr/bin/env python3
"""E2A INNOVATION LAB - F1 "Read the Defense" scenario builder (2026-12-19).

Turns EXISTING validated plays (template/tactical/plays, catalogue tools/lab/play_catalog.py) into versioned interactive
scenarios (schema e2a.interactive.scenario/v1): the engine dump (scripts/dump-play-frames.mts, 30 Hz) gives the frames,
the question pauses at `t_question`, every option names the branch play that SIMULATES its outcome when one exists, or
an honest static explanation when it does not. The coordinate truth stays in the play files: this only samples them.

  python3 -I tools/lab/build_read_the_defense.py --out interactive/read-the-defense/scenarios.json
"""
import argparse
import hashlib
import json
import os
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
TEMPLATE = os.path.join(REPO, 'template')
FPS = 30

QUESTIONS = [
    {
        'scenario_id': 'RTD-001-horns-x4-help',
        'concept': 'horns', 'position': 'PG', 'difficulty': 1,
        'stem_play': 'horns-rp-a-help', 't_question': 7.4,
        'prompt': 'Horns. Five rolls, Four pops. Watch X4. Where does the ball go?',
        'focus': ['X4', 'O4', 'O5'],
        'options': [
            {'id': 'pop', 'label': 'Kick it out to Four (the pop)', 'target': 'O4', 'correct': True, 'branch_play': 'horns-rp-a-help',
             'feedback': 'Yes. X4 left Four to tag the roller. Four is alone behind the arc: catch and shoot.'},
            {'id': 'roll', 'label': 'Hit Five on the roll', 'target': 'O5', 'correct': False, 'branch_play': None,
             'feedback': 'Not this time. X4 is sitting on the roller, so the pass inside is covered. His man, Four, is the open one.'},
            {'id': 'keep', 'label': 'Keep it and attack the rim', 'target': 'O1', 'correct': False, 'branch_play': None,
             'feedback': 'X5 is containing the ball and X4 is in the lane. Driving into two defenders wastes the advantage.'},
        ],
        'rule': {'type': 'open_teammate', 'answer_target': 'O4'},
    },
    {
        'scenario_id': 'RTD-002-horns-x4-stays',
        'concept': 'horns', 'position': 'PG', 'difficulty': 1,
        'stem_play': 'horns-rp-b-stay', 't_question': 7.4,
        'prompt': 'Same Horns action. Watch X4 again. Where does the ball go now?',
        'focus': ['X4', 'O4', 'O5'],
        'options': [
            {'id': 'pop', 'label': 'Kick it out to Four (the pop)', 'target': 'O4', 'correct': False, 'branch_play': None,
             'feedback': 'X4 stayed home with Four this time. The kick-out is a contested shot at best.'},
            {'id': 'roll', 'label': 'Hit Five on the roll', 'target': 'O5', 'correct': True, 'branch_play': 'horns-rp-b-stay',
             'feedback': 'Yes. Nobody tagged the roller: X4 stayed with Four and X5 is still with the ball. Five finishes at the rim.'},
            {'id': 'keep', 'label': 'Keep it and pull up', 'target': 'O1', 'correct': False, 'branch_play': None,
             'feedback': 'X5 is right on the ball. The defence gave you a free roller: take the easy two.'},
        ],
        'rule': {'type': 'open_teammate', 'answer_target': 'O5'},
    },
    {
        'scenario_id': 'RTD-003-spain-drop',
        'concept': 'spain_pnr', 'position': 'PG', 'difficulty': 2,
        'stem_play': 'spain-d-drop', 't_question': 2.2,
        'prompt': 'Spain pick-and-roll. X5 drops to the free-throw line. What is the best read for the ball handler?',
        'focus': ['X5', 'O1'],
        'options': [
            {'id': 'pullup', 'label': 'Pull up in the space in front of the drop', 'target': 'O1', 'correct': True,
             'branch_play': 'spain-d-drop',
             'feedback': 'Yes. The drop gives up the shot off the dribble: X5 is more than 3 m away when O1 rises.'},
            {'id': 'lob', 'label': 'Throw it to the roller', 'target': 'O5', 'correct': False, 'branch_play': None,
             'feedback': 'The drop is built to stop exactly that: X5 sits between the ball and the rim.'},
            {'id': 'reset', 'label': 'Pass back out and reset', 'target': 'O2', 'correct': False, 'branch_play': None,
             'feedback': 'Too safe. The defence is giving you an open look; resetting throws the advantage away.'},
        ],
        'rule': {'type': 'shooter_space', 'answer_target': 'O1', 'min_space_m': 1.6, 'big_far_m': 3.0, 'big': 'X5'},
    },
]


def dump(pid):
    path = os.path.join(TEMPLATE, 'tactical', 'plays', f'{pid}.json')
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, 'd.json')
        subprocess.run(['node', '--experimental-strip-types', 'scripts/dump-play-frames.mts', path, out, str(FPS)],
                       cwd=TEMPLATE, check=True, capture_output=True)
        d = json.load(open(out))
    play = json.load(open(path))
    sha = hashlib.sha256(open(path, 'rb').read()).hexdigest()[:16]
    frames = [{'t': f['t'], 'P': {k: [round(v[0], 3), round(v[1], 3), round(v[4], 3)] for k, v in f['P'].items()},
               'B': [round(x, 3) for x in f['B']], 'h': f['h'], 'fl': f['fl']} for f in d['frames']]
    return {'play_id': pid, 'title': play['title'], 'sha256': sha, 'duration': play['duration'], 'fps': FPS,
            'players': [{'id': p['id'], 'team': p['team'], 'role': p.get('role', '')} for p in play['players']],
            'frames': frames}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); a = ap.parse_args()
    head = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=REPO, capture_output=True, text=True).stdout.strip()
    plays = {}
    for q in QUESTIONS:
        for pid in [q['stem_play']] + [o['branch_play'] for o in q['options'] if o['branch_play']]:
            if pid not in plays:
                plays[pid] = dump(pid)
    doc = {'schema': 'e2a.interactive.scenario/v1', 'source_repo_head': head, 'coords': 'owner metres, basket (0,1.575), '
           'y from the endline, heading rad (-pi/2 = facing the basket)', 'status': 'CANDIDATE (coach review pending)',
           'questions': QUESTIONS, 'plays': plays}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(doc, open(a.out, 'w'), separators=(',', ':'))
    print(f"{len(QUESTIONS)} questions, {len(plays)} plays -> {a.out} ({os.path.getsize(a.out) // 1024} KB)")


if __name__ == '__main__':
    main()
