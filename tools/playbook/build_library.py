#!/usr/bin/env python3
"""E2A Playbook library: writes playbook/<id>.playbook.json for the 12 core concepts.

    python3 tools/playbook/build_library.py            # (re)write playbook/*.playbook.json + playbook/catalog.json

10 concepts are IMPORTED (lossless) from plays that already pass template/scripts/test-play.mts; Miami is imported from
E2AL-050 plays that show the action without naming it; Zoom is AUTHORED here (no engine play existed) with the high-level
movement format and a branch that INHERITS the base set. Everything is "REVIEW_REQUIRED (coach)": an automatic validator
PASS is not a coach or owner approval.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from importer import import_plays  # noqa: E402
from compiler import compile_branch  # noqa: E402

PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
OUT = os.path.join(REPO, 'playbook')
STATUS = 'REVIEW_REQUIRED (coach)'

# id, name, family, level, source plays (branch order), screen kind override, per-branch reads, summary, concepts, notes
CATALOG = [
    dict(id='spain-pnr', name='Spain pick-and-roll', level='Advanced', screen_kind='spain_back',
         plays=['e2al50-spain', 'e2al50-spainpop'], concepts=['pick-and-roll', 'back-screen', 'horns'],
         summary='High ball screen out of Horns; a second big back-screens the roller\'s defender (Spain action). The read is the helper behind it.',
         reads=[dict(by='defense', cue="The big's defender is caught on the back screen", answer='Lob / pass to the roller', cov=('help', 'X5')),
                dict(by='defense', cue='The helper tags the roll', answer='Pass to the popping back-screener', cov=('tag', 'X4'))]),
    dict(id='hammer', name='Hammer', level='Intermediate', screen_kind='hammer',
         plays=['hammer-a-skip', 'hammer-b-rim'], concepts=['baseline-drive', 'hammer-screen', 'skip-pass'],
         summary='Baseline drive; a weak-side screener pins the low man who helps, the driver skips to the weak-side corner.',
         reads=[dict(by='defense', cue='The low man (X2) leaves the corner to help', answer='Skip pass to the corner over the hammer screen', cov=('help', 'X2')),
                dict(by='defense', cue='The low man stays home', answer='Finish at the rim', cov=('stay', 'X2'))]),
    dict(id='elevator', name='Elevator', level='Intermediate', screen_kind='elevator',
         plays=['elevator-a-chase', 'elevator-b-switch'], concepts=['off-ball-screen', 'elevator-doors', 'shooter'],
         summary='Two screeners side by side open a corridor for the shooter, then close the doors on his defender.',
         reads=[dict(by='defense', cue='The defender chases through the doors', answer='Catch and shoot at the top', cov=('chase', 'X2')),
                dict(by='defense', cue='The defence switches', answer='Exploit the switch (read B)', cov=('switch', 'X2'))]),
    dict(id='ram', name='Ram screen', level='Intermediate', screen_kind='ram',
         plays=['ram-a-drop', 'ram-b-blitz'], concepts=['pick-and-roll', 'screen-the-screener', 'drop', 'blitz'],
         summary='A screen for the screener (ram) gives the big a head start into the ball screen; read the big\'s coverage.',
         reads=[dict(by='defense', cue='X5 drops', answer='Mid-range pull-up in front of the big', cov=('drop', 'X5')),
                dict(by='defense', cue='X5 and X1 blitz the ball', answer='Short roll, play 4 v 3', cov=('blitz', 'X5'))]),
    dict(id='ghost', name='Ghost screen', level='Intermediate', screen_kind='ghost',
         plays=['ghost-a-three', 'ghost-b-reject'], concepts=['ghost-screen', 'slip', 'pick-and-pop'],
         summary='The screener fakes the ball screen and slips out to the arc before contact.',
         reads=[dict(by='defense', cue='Both defenders take the ball', answer='Pass to the ghosting shooter for three', cov=('show', 'X2')),
                dict(by='defense', cue='X2 stays home, X1 jumps the screen', answer='Reject the screen the other way', cov=('show', 'X1'))]),
    dict(id='horns', name='Horns (defensive reads)', level='Intermediate', screen_kind='ball',
         plays=['hornsdr-roll', 'hornsdr-corner'], concepts=['horns', 'pick-and-roll', 'low-man'],
         summary='Horns alignment, high ball screen; the low man decides where the ball goes.',
         reads=[dict(by='defense', cue='The low man stays home', answer='Pocket pass to the roller', cov=('stay', 'X2')),
                dict(by='defense', cue='The low man tags the roll', answer='Skip to the corner', cov=('tag', 'X2'))]),
    dict(id='stagger', name='Stagger screens', level='Foundation', screen_kind='stagger',
         plays=['e2al22-stagger'], concepts=['off-ball-screen', 'stagger'],
         summary='Two consecutive screens for the same cutter; the defence chases through both, low defender stays low, high defender shows.',
         reads=[dict(by='defense', cue='Chase through both screens, the high screener\'s defender shows', answer='Read the show: shoot or move it', cov=('chase', 'X2'))]),
    dict(id='floppy', name='Floppy', level='Intermediate', screen_kind='down',
         plays=['floppy-a-curl', 'floppy-b-fade'], concepts=['off-ball-screen', 'curl', 'fade'],
         summary='Shooter under the basket chooses between two screens on either block; read his defender.',
         reads=[dict(by='defense', cue='The defender trails', answer='Curl to the rim', cov=('trail', 'X2')),
                dict(by='defense', cue='The defender cheats under', answer='Fade to the corner', cov=('under', 'X2'))]),
    dict(id='iverson', name='Iverson cut', level='Foundation', screen_kind='other',
         plays=['iverson-a-catch', 'iverson-b-backdoor'], concepts=['iverson-cut', 'elbow-screens', 'backdoor'],
         summary='Wing cuts across the top off two elbow screens to catch at the far elbow.',
         reads=[dict(by='defense', cue='The defender trails', answer='Catch at the far elbow', cov=('trail', 'X2')),
                dict(by='defense', cue='The defender denies the catch', answer='Backdoor cut', cov=('deny', 'X2'))]),
    dict(id='chicago', name='Chicago', level='Intermediate', screen_kind='down',
         plays=['chicago-a-take', 'chicago-b-backdoor'], concepts=['pin-down', 'handoff', 'chicago'],
         summary='Pin-down straight into a dribble handoff (Chicago action).',
         reads=[dict(by='defense', cue='The defender trails over the handoff', answer='Take it: turn the corner', cov=('trail', 'X2')),
                dict(by='defense', cue='The defender jumps the handoff', answer='Backdoor', cov=('overplay', 'X2'))]),
    dict(id='miami', name='Miami (handoff into a second ball screen)', level='Advanced', screen_kind='handoff',
         plays=['e2al50-dhopnr', 'e2al50-dhobd'], fixes=[('A', 'O3', 8.278, 8.128)], concepts=['handoff', 'pick-and-roll', 'miami'],
         summary='A dribble handoff flows straight into a second ball screen; counter: the overplayed handoff becomes a backdoor.',
         review=["NAME: the source plays (E2AL-050 'handoff into a second pick and roll' / 'handoff counter') never say "
                 "'Miami'; the label is a playbook mapping of the generic action. REVIEW_REQUIRED (coach) before using the name on screen."],
         reads=[dict(by='defense', cue='The handoff is contained', answer='Second ball screen, roll to the rim', cov=('other', 'X3')),
                dict(by='defense', cue='The defender overplays the handoff', answer='Backdoor cut', cov=('overplay', 'X3'))]),
]


def auto_annotations(b):
    """graphic annotations derived from the branch itself (one screen marker per screen, a pass dash per pass, max 2
    tactical overlays at a time is the editor's job): engine ov3 types only."""
    ann = []
    for s in b.get('screens', []):
        ann.append({'type': 'screen', 'player': s['screener'], 'n': 1, 'flat': True,
                    'from': round(max(0.0, s['from'] - 0.2), 3), 'to': round(min(b['duration'], s['to'] + 0.3), 3)})
    for e in b.get('ball', []):
        if e['type'] == 'pass':
            ann.append({'type': 'passDash', 'src': e['from'], 'dst': e['to'], 't0': e['t0'], 't1': e['t1'], 'hold': 0.5,
                        'color': '#FFFFFF', 'from': round(max(0.0, e['t0'] - 0.5), 3), 'to': round(min(b['duration'], e['t1'] + 0.6), 3)})
    return ann


def _fix_gather(pb, branch_id, player, t_pick, new_start):
    """documented correction: lengthen a too-short dribble pick-up (the ball snapped > 15 m/s in the source play)."""
    b = next(x for x in pb['branches'] if x['id'] == branch_id)
    for e in b['ball']:
        if e['type'] == 'dribble' and e.get('player') == player and abs(e['to'] - t_pick) < 1e-6:
            e['to'] = new_start
        elif e['type'] == 'hold' and e.get('player') == player and abs(e['from'] - t_pick) < 1e-6:
            e['from'] = new_start
    src = pb['source']['plays'][[x['id'] for x in pb['branches']].index(branch_id)]
    b['play_id'] = f"pb-{pb['id']}-{branch_id.lower()}-{b['play_id']}"  # never shadow the source play id
    src['corrected'] = {'keys': ['ball', 'id'], 'why': f'{player} dribble pick-up at {t_pick} s lasted 0.05 s (ball 16.8 m/s > 15 m/s in '
                        f'test-play.mts); gather now starts at {new_start} s. Tracks unchanged.'}


def imported(c):
    pb = import_plays([os.path.join(PLAYS, p + '.json') for p in c['plays']], c['id'], c['name'], kind_hint=c.get('screen_kind'))
    for fix in c.get('fixes', []):
        _fix_gather(pb, *fix)
    pb['family'] = c['name'].split(' (')[0]
    pb['level'] = c['level']
    pb['summary'] = c['summary']
    pb['concepts'] = c['concepts']
    pb['review_notes'] = c.get('review', []) + [
        'Imported losslessly from engine plays that pass template/scripts/test-play.mts; reads and names are playbook '
        'metadata written for this library: REVIEW_REQUIRED (coach).']
    for b, r in zip(pb['branches'], c['reads']):
        r = dict(r)
        cov = r.pop('cov', None)
        b['read'] = r
        if cov:  # the defender whose decision IS the read (playbook metadata, coach review)
            b.setdefault('coverages', []).insert(0, {'type': cov[0], 'defender': cov[1], 'note': r['cue'] + ' (REVIEW_REQUIRED (coach))'})
        b['camera'] = [{'t': 0, 'preset': 'overview'}]
        b['annotations'] = auto_annotations(b)
    return pb


# ---------------------------------------------------------------- ZOOM (authored: pin-down straight into a handoff)
def zoom():
    P = lambda i, t, r: {'id': i, 'team': t, 'role': r}  # noqa: E731
    players = [P('O1', 'O', 'Weak-side slot'), P('O2', 'O', 'Shooter: comes off the pin-down into the handoff'),
               P('O3', 'O', 'Weak-side corner'), P('O4', 'O', 'Pin-down screener'), P('O5', 'O', 'Big with the ball at the top: hands off'),
               P('X1', 'X', 'On O1'), P('X2', 'X', 'On the shooter (the read)'), P('X3', 'X', 'Weak-side corner'),
               P('X4', 'X', 'On the pin-down screener'), P('X5', 'X', "On the big (drop)")]
    start = {'O1': [-3.6, 7.6], 'X1': [-3.0, 6.9], 'O3': [-6.6, 1.3], 'X3': [-5.6, 2.1], 'O4': [2.4, 5.9], 'X4': [1.9, 5.1],
             'O2': [5.2, 1.3], 'X2': [4.5, 1.9], 'O5': [1.2, 8.2], 'X5': [0.8, 7.4]}
    guards = {'X1': 'O1', 'X2': 'O2', 'X3': 'O3', 'X4': 'O4', 'X5': 'O5'}
    stance = lambda f, a, b: {'type': 'stance', 'from': a, 'to': b, 'face': f}  # noqa: E731
    A = {
        'id': 'A', 'play_id': 'pb-zoom-a-under', 'label': 'X2 goes under the handoff: pull-up three',
        'title': 'Zoom action, read A: the defender goes under the handoff, pull-up three',
        'read': {'by': 'defense', 'cue': 'X2 goes under the handoff (and X5 sags)', 'answer': 'Pull-up three behind the handoff'},
        'duration': 6.2, 'guards': guards, 'start': start,
        'movements': {
            'O4': [{'kind': 'screen_set', 't0': 0.2, 'to': [3.7, 3.3], 'speed': 4.0}],
            'X4': [{'kind': 'defend', 't0': 0.35, 'to': [2.9, 3.0], 'speed': 3.5}],
            'O2': [{'kind': 'cut', 't0': 1.2, 'via': [[4.9, 3.4], [4.7, 5.9]], 'to': [3.6, 7.9], 'speed': 5.0}],
            'X2': [{'kind': 'chase', 't0': 1.35, 'to': [4.3, 2.75], 'speed': 4.0},
                   {'kind': 'recover', 't0': 2.35, 'via': [[4.5, 4.0]], 'to': [3.2, 5.8], 'speed': 4.0}],
            'O5': [{'kind': 'dribble', 't0': 2.4, 'to': [2.9, 8.4], 'dur': 0.9}],
            'X5': [{'kind': 'drop', 't0': 2.4, 'to': [1.7, 6.4], 'speed': 3.0}],
        },
        'ball': [{'type': 'hold', 'player': 'O5', 'from': 0, 'to': 2.2},
                 {'type': 'dribble', 'player': 'O5', 'from': 2.2, 'to': 3.3},
                 {'type': 'handoff', 'from': 'O5', 'to': 'O2', 't0': 3.3, 't1': 3.55},
                 {'type': 'hold', 'player': 'O2', 'from': 3.55, 'to': 3.95},
                 {'type': 'shot', 'player': 'O2', 't0': 3.95, 't1': 5.05, 'make': True}],
        'screens': [{'screener': 'O4', 'target': 'X2', 'user': 'O2', 'from': 1.45, 'to': 2.4, 'angle_deg': None, 'kind': 'pin_down'}],
        'cues': {'X1': [stance('O1', 0, 6.2)], 'X3': [stance('O3', 0, 6.2)], 'X4': [stance('O4', 0, 6.2)],
                 'X5': [stance('O5', 0, 3.3), stance('O2', 3.3, 6.2)], 'X2': [stance('O2', 0, 3.6)],
                 'O2': [{'type': 'celebrate', 'from': 5.35, 'to': 6.0}]},
        'coverages': [{'type': 'under', 'defender': 'X2', 'vs': 'O2', 'from': 2.35, 'to': 3.7, 'note': 'goes under the handoff'},
                      {'type': 'drop', 'defender': 'X5', 'vs': 'O5', 'from': 2.4, 'to': 4.0}],
        'phases': [{'id': 'p1', 'name': 'Pin-down', 'from': 0.0, 'to': 2.4}, {'id': 'p2', 'name': 'Into the handoff', 'from': 2.4, 'to': 3.55},
                   {'id': 'p3', 'name': 'Read and finish', 'from': 3.55, 'to': 6.2}],
        'marks': {'start': 0, 'pin': 1.7, 'cut': 1.2, 'handoff': 3.3, 'catch': 3.55, 'release': 3.95, 'make': 5.05, 'end': 6.2},
        'claims': [
            {'type': 'near', 'a': 'O4', 'b': 'X2', 'at': 'pin', 'max': 1.2, 'says': 'Four pins the shooter\'s defender.'},
            {'type': 'near', 'a': 'O2', 'b': 'O5', 'at': 'handoff', 'max': 1.0, 'says': 'Straight into the handoff.'},
            {'type': 'open', 'player': 'O2', 'at': 'release', 'min': 1.8, 'says': 'He goes under: pull-up three.'},
            {'type': 'behind_arc', 'player': 'O2', 'at': 'release', 'says': 'Pull-up three.'},
            {'type': 'order', 'marks': ['cut', 'pin', 'handoff', 'catch', 'release', 'make'], 'says': 'pin-down, handoff, pull-up'}],
        'camera': [{'t': 0, 'preset': 'overview'}, {'t': 3.0, 'preset': 'tight', 'target': 'O2'}],
        'annotations': [
            {'type': 'screen', 'player': 'O4', 'n': 1, 'flat': True, 'from': 1.3, 'to': 2.6},
            {'type': 'arrow', 'player': 'O2', 't0': 1.2, 't1': 3.3, 'color': '#C9A24D', 'dashed': False, 'consume': True, 'from': 1.0, 'to': 3.5},
            {'type': 'highlight', 'player': 'X2', 'color': '#E5483A', 'size': 0.9, 'pulse': False, 'from': 2.4, 'to': 4.2},
            {'type': 'preset', 'name': 'closeout', 'roles': {'defender': 'X2', 'shooter': 'O2'}}],
        'notes': ['Authored in e2a.playbook/v1 (tools/playbook/build_library.py): Zoom = pin-down straight into a dribble handoff.',
                  'Generic coaching knowledge, not tied to a master narration: REVIEW_REQUIRED (coach).'],
        'engine': {'concept': 'zoom', 'source': 'E2A Playbook authored play (generic Zoom action: pin-down into a handoff)', 'squareUp': True},
    }
    B = {
        'id': 'B', 'play_id': 'pb-zoom-b-chase', 'label': 'X2 chases over, X5 drops: turn the corner, pull-up',
        'title': 'Zoom action, read B: the defender chases over the handoff, the big drops, mid-range pull-up',
        'read': {'by': 'defense', 'cue': 'X2 chases over the top and X5 drops deep', 'answer': 'Turn the corner, pull up in front of the big'},
        'inherits': 'A', 'diverge_at': 2.3, 'diverge_player': {'O2': 3.6},
        'duration': 7.0,
        'movements': {
            'X2': [{'kind': 'chase', 't0': 2.35, 'via': [[4.6, 4.6], [4.5, 6.6]], 'to': [4.4, 7.4], 'speed': 5.0},
                   {'kind': 'chase', 't0': 3.8, 'via': [[3.3, 7.5]], 'to': [2.6, 7.4], 'speed': 4.0}],
            'X5': [{'kind': 'drop', 't0': 2.4, 'to': [0.1, 3.8], 'speed': 3.0}],
            'O5': [{'kind': 'dribble', 't0': 2.4, 'to': [2.9, 8.4], 'dur': 0.9}],
            'O2': [{'kind': 'dribble', 't0': 3.6, 'via': [[2.6, 7.0]], 'to': [1.0, 5.9], 'speed': 5.0}],
        },
        'ball': [{'type': 'dribble', 'player': 'O5', 'from': 2.2, 'to': 3.3},
                 {'type': 'handoff', 'from': 'O5', 'to': 'O2', 't0': 3.3, 't1': 3.55},
                 {'type': 'dribble', 'player': 'O2', 'from': 3.55, 'to': 4.8},
                 {'type': 'hold', 'player': 'O2', 'from': 4.8, 'to': 5.15},
                 {'type': 'shot', 'player': 'O2', 't0': 5.15, 't1': 6.1, 'make': True, 'three': False}],
        'cues': {'X5': [stance('O5', 2.3, 3.3), stance('O2', 3.3, 7.0)], 'X2': [stance('O2', 2.3, 3.6)], 'X1': [stance('O1', 2.3, 7.0)],
                 'X3': [stance('O3', 2.3, 7.0)], 'X4': [stance('O4', 2.3, 7.0)],
                 'O2': [{'type': 'celebrate', 'from': 6.3, 'to': 6.9}]},
        'coverages': [{'type': 'chase', 'defender': 'X2', 'vs': 'O2', 'from': 2.35, 'to': 4.7, 'note': 'chases over the handoff'},
                      {'type': 'drop', 'defender': 'X5', 'vs': 'O5', 'from': 2.4, 'to': 6.1, 'note': 'deep drop'}],
        'phases': [{'id': 'p2', 'name': 'Into the handoff', 'from': 2.4, 'to': 3.55},
                   {'id': 'p3b', 'name': 'Turn the corner and pull up', 'from': 3.55, 'to': 7.0}],
        'marks': {'handoff': 3.3, 'catch': 3.55, 'turn': 3.6, 'gather': 4.8, 'release': 5.15, 'make': 6.1, 'end': 7.0},
        'claims': [
            {'type': 'near', 'a': 'O2', 'b': 'O5', 'at': 'handoff', 'max': 1.0, 'says': 'Straight into the handoff.'},
            {'type': 'far', 'a': 'X5', 'b': 'O2', 'at': 'release', 'min': 2.0, 'says': 'The big drops.'},
            {'type': 'open', 'player': 'O2', 'at': 'release', 'min': 1.8, 'says': 'He chases over: turn the corner and pull up.'},
            {'type': 'order', 'marks': ['handoff', 'catch', 'turn', 'gather', 'release', 'make'], 'says': 'handoff, turn the corner, pull-up'}],
        'camera': [{'t': 0, 'preset': 'overview'}, {'t': 3.0, 'preset': 'tight', 'target': 'O2'}],
        'annotations': [
            {'type': 'screen', 'player': 'O4', 'n': 1, 'flat': True, 'from': 1.3, 'to': 2.6},
            {'type': 'preset', 'name': 'drop', 'roles': {'handler': 'O2', 'big': 'X5'}}],
    }
    return {
        'schema': 'e2a.playbook/v1', 'id': 'zoom', 'name': 'Zoom action', 'family': 'Zoom', 'level': 'Intermediate',
        'summary': 'A pin-down straight into a dribble handoff from the big at the top; the shooter reads his defender (under or over) and the big\'s coverage.',
        'concepts': ['pin-down', 'handoff', 'zoom'],
        'status': STATUS,
        'review_notes': ['AUTHORED for the playbook (no engine play or master narration showed a Zoom action): the basketball is '
                         'generic coaching knowledge, not live-verified against a source. Validator PASS is not coach approval. '
                         'REVIEW_REQUIRED (coach).'],
        'source': {'kind': 'authored', 'note': 'tools/playbook/build_library.py zoom()'},
        'court': {'type': 'half', 'units': 'm', 'frame': 'engine', 'coach_x_sign': 1},
        'format': '5v5', 'defense': 'man',
        'players': [{'id': p['id'], 'team': p['team'], 'role': p['role']} for p in players],
        'default_branch': 'A', 'branches': [A, B],
    }


def main():
    from schema import validate_playbook  # noqa: E402
    os.makedirs(OUT, exist_ok=True)
    books = [imported(c) for c in CATALOG] + [zoom()]
    cat = []
    bad = 0
    for pb in books:
        errs = validate_playbook(pb)
        fn = os.path.join(OUT, pb['id'] + '.playbook.json')
        json.dump(pb, open(fn, 'w'), indent=1)
        print(('VALID   ' if not errs else 'INVALID ') + fn)
        for e in errs[:20]:
            print('   -', e)
        bad += bool(errs)
        cat.append({'id': pb['id'], 'name': pb['name'], 'level': pb.get('level'), 'status': pb['status'],
                    'source': pb['source']['kind'], 'file': f"playbook/{pb['id']}.playbook.json",
                    'branches': [{'id': b['id'], 'label': b.get('label'), 'play_id': compile_branch(pb, b['id'])['id'],
                                  'read': b.get('read')} for b in pb['branches']]})
    json.dump({'schema': 'e2a.playbook.catalog/v1', 'status': STATUS, 'playbooks': cat}, open(os.path.join(OUT, 'catalog.json'), 'w'), indent=1)
    print(f'{len(books)} playbooks, {sum(len(p["branches"]) for p in books)} branches, {bad} invalid')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
