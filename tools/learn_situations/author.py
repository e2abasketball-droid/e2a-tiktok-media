#!/usr/bin/env python3
"""E2A Learn V005 - author the interactive decision situations (TEAM H "interact").

    python3 tools/learn_situations/author.py            # writes template/tactical/plays/learn-sit-*.json
                                                        # + interactive/learn-situations/situations.json
Each situation starts from a REAL master play (props of the delivered E2A Learn master), pauses at the decision and
offers 2-3 choices; each choice's outcome is a full engine play (master continuation, sibling master play with the same
prefix, or an authored branch, sitlib.Branch). Grades and "why" texts are grounded in the lesson narration (quoted with
the master timestamp) or flagged REVIEW_REQUIRED (coach).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sitlib as sl  # noqa: E402
from sitlib import Branch, load_master  # noqa: E402

REPO = sl.REPO
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
OUT = os.path.join(REPO, 'interactive', 'learn-situations', 'situations.json')
PROPS_NOTE = ('Lesson timestamps refer to the master props cached on 19 Dec 2026 (/tmp/learnreg/props_cur); several masters got '
              'new versions on 20 Dec: re-check the timestamps against the current V folder before publication.')


def L(ep, t, quote):
    return {'lesson': f'E2AL-{ep}', 't': round(t, 1), 'quote': quote}


def graft_choice(sid, cid, ep, base_id, sib_id, T, title, blend=0.6):
    base, _ = load_master(ep, base_id)
    sib, _ = load_master(ep, sib_id)
    return sl.graft(base, sib, T, f'learn-sit-{sid}-{cid}', title, blend)


def master_choice(sid, cid, ep, play_id, title):
    base, src = load_master(ep, play_id)
    d = sl.master_branch(base, f'learn-sit-{sid}-{cid}', title)
    d['learnMeta'] = {**base.get('learnMeta', {}), 'master': f'E2AL-{ep}/{play_id}', 'kind': 'master'}
    return d


# =============================================================================================== situations
def s_pnr_drop():
    sid, ep, T = 'pnr-drop', '044', 2.6
    base, _ = load_master(ep, 'drop')
    # B: force the pass to the roller: X5 sits in the passing lane (deep drop) -> interception
    b = Branch(base, T, f'learn-sit-{sid}-b', 'PnR vs drop: forced pass to the covered roller')
    b.keep('O2', 'O3', 'O4', 'X2', 'X3', 'X4')
    b.drive('O1', [(2.2, 5.95)], speed=2.2)
    b.run('O5', [(-1.1, 3.1)], speed=2.4)
    b.run('X5', [(0.7, 4.75)], speed=2.0, acc=5.0)
    b.run('X1', [(2.0, 6.75)], speed=2.6)
    t = b.intercept('O1', 'X5', 2.95, mark='steal')
    b.stand('X5', t + 0.6)
    b.notes.append('Interception modelled as a pass caught by X5 (engine intercept=true).')
    pb = b.finalize()
    # C: hit the popping back screener: X2 stayed attached, contests the catch -> no shot, reset
    c = Branch(base, T, f'learn-sit-{sid}-c', 'PnR vs drop: pass to the covered pop, the advantage is gone')
    c.keep('O3', 'O4', 'X3', 'X4')
    c.run('O5', [(-0.9, 3.6), (-4.3, 1.1)], t0=2.75, speed=3.0)
    c.run('X5', [(-1.0, 2.6)], t0=2.9, speed=2.2)
    c.run('O2', [(-0.9, 7.6)], speed=3.2)
    c.run('X2', [(-1.0, 6.65)], speed=3.4, acc=7.5)
    c.drive('O1', [(2.4, 6.4)], speed=1.8)
    cat = c.pass_('O1', 'O2', 2.95, style='chest')
    c.run('X2', [(-0.95, 6.85)], t0=cat - 0.3, speed=1.5)
    c.run('X1', [(3.4, 6.8)], speed=2.4)
    c.stand('O2', cat + 1.3)
    pc = c.finalize(end=cat + 1.6)
    plays = {
        'a': master_choice(sid, 'a', ep, 'drop', 'PnR vs drop: pull-up in front of the big (master E2AL-044 ch3)'),
        'b': pb, 'c': pc}
    meta = {
        'id': sid, 'title': 'Pick and roll vs a deep drop: what does the ball handler take?', 'level': 'L2',
        'concepts': ['pick-and-roll', 'drop-coverage'], 'role': 'O1, the ball handler', 'base': f'E2AL-{ep}/drop', 'pause_t': T,
        'prompt': 'You are 1. The big drops deep under the screen, the roll is covered and the back screener\'s defender stays attached. What do you do?',
        'lessons': [L(ep, 94.7, 'The roll is covered. The pop is covered.'), L(ep, 98.3, 'The limitation: the pull-up jumper.'),
                    L('004', 76.5, 'But drop gives up space. A shooter pulls up in front of the big.'),
                    L('003', 163.8, 'If he stays deep, one pulls up, or two pops.')],
        'choices': [
            {'id': 'a', 'label': 'Pull up in front of the big', 'quality': 'best',
             'result': 'Pull-up jumper from the free-throw area: the shot the drop concedes.',
             'why': 'Against a deep, coordinated drop the roll and the pop are covered; the space between the big and the screen is the shot the drop gives up (E2AL-044 3:18, E2AL-004 1:16). It is still a contested two: take it if you can shoot it.'},
            {'id': 'b', 'label': 'Force the pass to the roller', 'quality': 'poor',
             'result': 'The big is sitting in the lane: the bounce pass is picked off.',
             'why': 'The drop exists to protect the rim and the roll: the big is between the ball and the roller (E2AL-004 0:59, E2AL-044 1:34). A pass into the covered roll is a turnover.'},
            {'id': 'c', 'label': 'Kick it to the popping screener', 'quality': 'poor',
             'result': 'The pop is caught, but his defender is attached: no shot, the possession resets.',
             'why': 'In this drop the back screener\'s defender stayed attached, ready for the closeout (E2AL-044 1:30): the pop is covered. Against a drop that leaves the popper alone (E2AL-003 2:43) this is the right pass: read his defender first.'}],
        'source': 'E2AL-044 "Defending the Spain Pick and Roll", master play drop (props 19 Dec); branches b/c authored (tools/learn_situations).',
        'review': 'REVIEW_REQUIRED (coach)'}
    return meta, plays


def s_help():
    sid, ep, T = 'weakside-help', '009', 1.0
    plays = {'a': master_choice(sid, 'a', ep, 'mid-commit', 'Gap help commits, then recovers (master E2AL-009)'),
             'b': graft_choice(sid, 'b', ep, 'mid-commit', 'mid-stunt', T, 'Stunt and recover (master E2AL-009 mid-stunt)'),
             'c': graft_choice(sid, 'c', ep, 'mid-commit', 'mid-late', T, 'Help too late (master E2AL-009 mid-late)', blend=0.8)}
    meta = {
        'id': sid, 'title': 'Middle drive: the gap helper decides', 'level': 'L1', 'concepts': ['help-defense', 'rotation'],
        'role': 'X1, the gap defender one pass away', 'base': f'E2AL-{ep}/mid-commit', 'pause_t': T,
        'prompt': 'You are X1, in the gap. The wing drives middle past his defender. What do you do?',
        'lessons': [L(ep, 91.8, 'The ball handler beats his defender. The nearest helper sees it first.'),
                    L(ep, 98.5, 'A stunt: one step in, then back. The driver hesitates, his defender recovers, and the helper returns to his man.'),
                    L(ep, 106.4, 'When the drive is free, the helper commits. He stops the ball, and on the kick-out, closes out to his own man.'),
                    L(ep, 118.6, 'Help too late, and the driver is already in the lane.')],
        'choices': [
            {'id': 'a', 'label': 'Commit: step in and stop the ball', 'quality': 'best',
             'result': 'The drive is stopped at the edge of the paint; on the kick-out you close out to your man.',
             'why': 'The drive is free (his defender is beaten), so the gap helper commits, stops the ball early and recovers on the kick-out (E2AL-009 1:46). If the help stops the ball early, nobody else has to rotate (E2AL-009 3:01).'},
            {'id': 'b', 'label': 'Stunt: one step in, then back', 'quality': 'good',
             'result': 'The driver hesitates, his defender recovers, you are back on your man.',
             'why': 'A stunt works when the driver can still be slowed and his defender is close enough to recover (E2AL-009 1:38). Here both answers are reasonable; commit is safer when the drive is really free. REVIEW_REQUIRED (coach): which one the system prefers.'},
            {'id': 'c', 'label': 'Wait and help later', 'quality': 'poor',
             'result': 'The driver is already in the lane: pull-up in the paint.',
             'why': 'Help too late, and the driver is already in the lane (E2AL-009 1:58). Watch the driving lanes, not only the dribble.'}],
        'source': 'E2AL-009 "Help Defense and Rotations": master play mid-commit to the pause, then the sibling masters mid-stunt / mid-late (C1 blend 0.6 s, the three differ by < 0.1 m at the pause).',
        'review': 'REVIEW_REQUIRED (coach)'}
    return meta, plays


def s_xout():
    sid, ep, T = 'x-out', '009', 2.8
    plays = {'a': master_choice(sid, 'a', ep, 'xout', 'X-out rotation (master E2AL-009)'),
             'b': graft_choice(sid, 'b', ep, 'xout', 'xout-wrong', T, 'Both defenders take the corner (master E2AL-009 xout-wrong)')}
    meta = {
        'id': sid, 'title': 'Baseline drive, two shooters on the weak side: the rotation', 'level': 'L2',
        'concepts': ['rotation', 'help-defense', 'closeout'], 'role': 'X3 (high weak-side defender) and X4 (low man)',
        'base': f'E2AL-{ep}/xout', 'pause_t': T,
        'prompt': 'The low man has stopped the baseline drive. Two weak-side shooters, one defender between them. How do you rotate?',
        'lessons': [L(ep, 227.4, 'Sometimes two weak-side players are exposed, and one defender is between them.'),
                    L(ep, 234.6, 'The X-out. The high defender closes out to the corner. The low man runs out to the wing. Their paths cross.'),
                    L(ep, 251.3, 'The wrong rotation. Both defenders take the corner, and the wing is open.')],
        'choices': [
            {'id': 'a', 'label': 'X-out: high man to the corner, low man to the wing', 'quality': 'best',
             'result': 'Every shooter is covered: the corner by the high defender, the next pass by the low man.',
             'why': 'The X-out splits the work: the high defender closes out to the corner, the low man takes the next pass (E2AL-009 3:54). It needs a call before the pass and controlled closeouts (E2AL-009 4:06).'},
            {'id': 'b', 'label': 'Both run to the corner', 'quality': 'poor',
             'result': 'Two defenders on the same player: the extra pass finds the wing open for three.',
             'why': 'Both defenders take the corner, and the wing is open (E2AL-009 4:11). Talk on every rotation.'}],
        'source': 'E2AL-009 "Help Defense and Rotations": master play xout to the pause, then the sibling master xout-wrong (X3 differs by 0.65 m at the pause: C1 blend 0.6 s).',
        'review': 'REVIEW_REQUIRED (coach)'}
    return meta, plays


SITUATIONS = [s_pnr_drop, s_help, s_xout]


def build(only=None):
    out = []
    os.makedirs(PLAYS, exist_ok=True)
    for f in SITUATIONS:
        meta, plays = f()
        if only and meta['id'] not in only:
            continue
        meta['play'] = f'learn-sit-{meta["id"]}-a'
        for ch in meta['choices']:
            d = plays[ch['id']]
            ch['outcome_play'] = d['id']
            json.dump(d, open(os.path.join(PLAYS, d['id'] + '.json'), 'w'), indent=1)
        out.append(meta)
    return out


def main(argv):
    only = argv or None
    sits = build(only)
    doc = {'schema': 'e2a.learn.situation/v1', 'version': 'V005', 'status': 'FUNCTIONAL_PROTOTYPE', 'review': 'REVIEW_REQUIRED (coach) on every situation',
           'coords': 'coach frame: sx metres right of the basket seen from half court, y metres from the baseline, rim (0, 1.575); engine x = -sx',
           'note': PROPS_NOTE, 'situations': sits}
    if not only:
        json.dump(doc, open(OUT, 'w'), indent=2, ensure_ascii=False)
    print('situations:', len(sits), 'plays:', sum(len(s['choices']) for s in sits))


if __name__ == '__main__':
    main(sys.argv[1:])
