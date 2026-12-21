#!/usr/bin/env python3
"""E2A Learn V005 - author the interactive decision situations (TEAM H "interact").

    python3 tools/learn_situations/author.py            # writes template/tactical/plays/learn-sit-*.json
                                                        # + interactive/learn-situations/situations.json
Each situation starts from a REAL master play (props of the delivered E2A Learn master), pauses at the decision and
offers 2-3 choices; each choice's outcome is a full engine play (master continuation, sibling master play with the same
prefix, or an authored branch, sitlib.Branch). Grades and "why" texts are grounded in the lesson narration (quoted with
the master timestamp) or flagged REVIEW_REQUIRED (coach).
"""
import copy
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sitlib as sl  # noqa: E402
from sitlib import Branch, load_master, r3  # noqa: E402

REPO = sl.REPO
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
OUT = os.path.join(REPO, 'interactive', 'learn-situations', 'situations.json')
PROPS_NOTE = ('Plays and lesson timestamps come from the CURRENT master props (/tmp/learnreg/props_latest, 21 Dec inventory; '
              'versions per lesson in situations[].masters). If a master gets a new version, re-run author.py + sit_validate.py.')


def L(ep, t, quote):
    """lesson link: the timestamp is the exact start of the quote in the CURRENT master narration (props words)"""
    st = sl.find_quote(ep, quote, t)
    if st is None:
        raise ValueError(f'quote not found in E2AL-{ep} near {t}: {quote}')
    return {'lesson': f'E2AL-{ep}', 't': round(st, 2), 'quote': quote}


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
    tend = c.drive('O1', [(2.6, 6.3)], speed=1.6, dec=6.0)
    tp = max(2.95, tend + 0.05)
    c.act('O1', {'type': 'face', 'face': 'O2', 'from': r3(tp - 0.45), 'to': r3(tp + 0.2)})
    cat = c.pass_('O1', 'O2', tp, style='chest')
    c.run('X2', [(-0.95, 6.85)], t0=cat - 0.3, speed=1.5)
    c.run('X1', [(3.4, 6.8)], speed=2.4)
    c.stand('O2', cat + 1.3)
    pc = c.finalize(end=cat + 1.6)
    # d: keep driving into the drop: floater over the big (contested)
    d = Branch(base, T, f'learn-sit-{sid}-d', 'PnR vs drop: floater over the big')
    d.keep('O2', 'O3', 'O4', 'X2', 'X3', 'X4', 'O5')
    d.drive('O1', [(1.75, 5.05)], speed=3.0, dec=6.0)
    d.run('X5', [(0.75, 4.15)], speed=2.2)
    d.run('X1', [(2.6, 5.9)], speed=3.2)
    rel = d.m['O1'].t + 0.45
    d.stand('O1', rel)
    d.shot('O1', rel, make=True, three=False, mark='floater')
    d.notes.append('Floater modelled as a contested two-point jump shot (engine shot, three=false).')
    pd = d.finalize()
    for e in pd['ball']:
        if e['type'] == 'shot':
            e['contested'] = True
    plays = {
        'a': master_choice(sid, 'a', ep, 'drop', 'PnR vs drop: pull-up in front of the big (master E2AL-044 ch3)'),
        'b': pb, 'c': pc, 'd': pd}
    meta = {
        'id': sid, 'title': 'Pick and roll vs a deep drop: what does the ball handler take?', 'level': 'L2',
        'concepts': ['pnr-offense-reads', 'pnr-coverages'], 'role': 'O1, the ball handler', 'base': f'E2AL-{ep}/drop', 'pause_t': T,
        'prompt': 'You are 1. The big drops deep under the screen, the roll is covered and the back screener\'s defender stays attached. What do you do?',
        'lessons': [L(ep, 94.7, 'The roll is covered. The pop is covered.'), L(ep, 98.3, 'The limitation: the pull-up jumper.'),
                    L('004', 76.5, 'But drop gives up space. A shooter pulls up in front of the big. Floaters live there too.'),
                    L('003', 163.8, 'If he stays deep, one pulls up, or two pops.'),
                    L('004', 59.6, 'The big plays two on two, between the ball and the roller, until his teammate recovers.'),
                    L(ep, 90.3, 'The back screener\'s defender stays attached, ready for the closeout.')],
        'choices': [
            {'id': 'a', 'label': 'Pull up in front of the big', 'quality': 'best',
             'result': 'Pull-up jumper from the free-throw area: the shot the drop concedes.',
             'why': 'Against a deep, coordinated drop the roll and the pop are covered; the space between the big and the screen is the shot the drop gives up (E2AL-044 1:38, E2AL-004 1:16). It is still a contested two: take it if you can shoot it.'},
            {'id': 'b', 'label': 'Force the pass to the roller', 'quality': 'poor',
             'result': 'The big is sitting in the lane: the bounce pass is picked off.',
             'why': 'The drop exists to protect the rim and the roll: the big is between the ball and the roller (E2AL-004 0:59, E2AL-044 1:34). A pass into the covered roll is a turnover.'},
            {'id': 'c', 'label': 'Kick it to the popping screener', 'quality': 'poor',
             'result': 'The pop is caught, but his defender is attached: no shot, the possession resets.',
             'why': 'In this drop the back screener\'s defender stayed attached, ready for the closeout (E2AL-044 1:30): the pop is covered. Against a drop that leaves the popper alone (E2AL-003 2:43) this is the right pass: read his defender first.'},
            {'id': 'd', 'label': 'Keep driving: floater over the big', 'quality': 'good',
             'result': 'A contested floater over the dropping big: it can go in, but it is a harder shot than the pull-up.',
             'why': 'Floaters live in that space too (E2AL-004 1:16), so this is a reasonable answer for a guard with a good floater or no pull-up. Driving deeper brings you closer to the big, whose job is to protect the rim (E2AL-004 0:59): the pull-up is the cleaner shot. REVIEW_REQUIRED (coach): authored outcome.'}],
        'source': 'E2AL-044 "Defending the Spain Pick and Roll", master play drop (props 19 Dec); branches b/c/d authored (tools/learn_situations).',
        'review': 'REVIEW_REQUIRED (coach)'}
    return meta, plays


def s_help():
    sid, ep, T = 'weakside-help', '009', 1.0
    plays = {'a': master_choice(sid, 'a', ep, 'mid-low', 'Middle drive: stunt and recover, the low man stops the ball (master E2AL-009 V6)'),
             'b': graft_choice(sid, 'b', ep, 'mid-low', 'm-norecover', T, 'Middle drive: the nearest defender helps all the way and stays (master E2AL-009 V6 mistake)', blend=0.8),
             'c': graft_choice(sid, 'c', ep, 'mid-low', 'mid-late', T, 'Middle drive: the low man waits under the basket (master E2AL-009 V6 mistake)', blend=0.8)}
    meta = {
        'id': sid, 'title': 'Middle drive: who helps, and how?', 'level': 'L1', 'concepts': ['help-rotation'],
        'role': 'X1 (the nearest defender, one pass away) and X4 (the low man)', 'base': f'E2AL-{ep}/mid-low', 'pause_t': T,
        'prompt': 'The wing beats his defender and drives middle. You are the help: the nearest defender in the gap and the low man. What is the plan?',
        'lessons': [L(ep, 92.4, 'The ball handler beats his defender. Two defenders react: the nearest defender, and the low man.'),
                    L(ep, 101.0, 'The nearest defender stunts: one quick step in, then straight back.'),
                    L(ep, 108.9, 'A stunt is not a full help. When the drive keeps coming, the low man gives the full help, and stops the ball before the restricted area.'),
                    L(ep, 129.3, 'Help too late: the low man waits under the basket, and the driver is already at the rim.'),
                    L(ep, 215.4, 'If he helps all the way, the closest pass is open, and that pass gives the defense the least time to recover.'),
                    L(ep, 326.3, 'Helping, and staying there.')],
        'choices': [
            {'id': 'a', 'label': 'Gap defender stunts and recovers; the low man steps up and stops the ball', 'quality': 'best',
             'result': 'The driver hesitates, the low man stops him at the edge of the paint, the others rotate behind the help.',
             'why': 'The nearest defender stunts, then straight back; the full help belongs to the low man, who stops the ball before the restricted area (E2AL-009 1:41, 1:48).'},
            {'id': 'b', 'label': 'Gap defender helps all the way and stays', 'quality': 'poor',
             'result': 'The kick-out goes to the closest pass: his man is open for the shot.',
             'why': 'If he helps all the way, the closest pass is open, and that pass gives the defense the least time to recover (E2AL-009 3:35). Helping, and staying there, is the mistake shown at 5:26.'},
            {'id': 'c', 'label': 'Low man waits under the basket', 'quality': 'poor',
             'result': 'Nobody meets the driver in time: he is already at the rim, layup.',
             'why': 'Help too late: the low man waits under the basket, and the driver is already at the rim (E2AL-009 2:09).'}],
        'source': 'E2AL-009 V6 "Help Defense and Rotations": master mid-low to the pause, then the sibling masters m-norecover / mid-late (positions differ by <= 0.02 m at the pause, C1 blend 0.8 s).',
        'review': 'REVIEW_REQUIRED (coach)'}
    return meta, plays


def s_xout():
    sid, ep, T = 'x-out', '009', 2.6
    plays = {'a': master_choice(sid, 'a', ep, 'xout', 'X-out rotation (master E2AL-009 V6)'),
             'b': master_choice(sid, 'b', ep, 'xout-double', 'The low man runs out too, the beaten defender watches (master E2AL-009 V6 mistake)'),
             'c': master_choice(sid, 'c', ep, 'xout-both', 'Two defenders take the corner (master E2AL-009 V6 mistake)')}
    meta = {
        'id': sid, 'title': 'Baseline drive, two shooters on the weak side: the rotation', 'level': 'L2',
        'concepts': ['help-rotation', 'closeouts'], 'role': 'the weak side: X3 (high defender), X4 (low man) and the beaten defender',
        'base': f'E2AL-{ep}/xout', 'pause_t': T,
        'prompt': 'The low man has stopped the baseline drive. Two weak-side shooters, one defender between them, the ball is about to be kicked out. How do you rotate?',
        'lessons': [L(ep, 251.2, 'When the low man helps, two weak-side shooters are left, with one defender between them.'),
                    L(ep, 258.9, 'The X-out. The low man stops the drive, and stays with him. The high defender drops to the corner. The beaten defender does not stop. He recovers to the open wing.'),
                    L(ep, 272.1, 'It needs a call before the pass, and controlled closeouts.'),
                    L(ep, 283.7, 'The wrong rotation. The low man helps, then runs out to the wing as well, while the beaten defender stands and watches. The wing is open.'),
                    L(ep, 362.0, 'Two defenders on the same player.')],
        'choices': [
            {'id': 'a', 'label': 'X-out: high man to the corner, beaten defender to the wing, low man stays', 'quality': 'best',
             'result': 'Every shooter is covered and the driver is still guarded.',
             'why': 'The low man stops the drive and stays with him; the high defender drops to the corner; the beaten defender does not stop and recovers to the open wing (E2AL-009 4:18). It needs a call before the pass (4:32).'},
            {'id': 'b', 'label': 'Low man helps, then also runs out to the wing', 'quality': 'poor',
             'result': 'The beaten defender stands and watches: the wing is open for three.',
             'why': 'The wrong rotation: the low man runs out to the wing as well while the beaten defender watches. The wing is open (E2AL-009 4:43).'},
            {'id': 'c', 'label': 'Both weak-side defenders take the corner', 'quality': 'poor',
             'result': 'Two defenders on the same player: the extra pass finds the open man.',
             'why': 'Two defenders on the same player (E2AL-009 6:02). Talk, and split the work.'}],
        'source': 'E2AL-009 V6: master plays xout, xout-double and xout-both are identical until 2.645 s (no blend needed).',
        'review': 'REVIEW_REQUIRED (coach)'}
    return meta, plays


def s_lowman():
    sid, ep, T = 'low-man', '044', 1.6
    plays = {'a': master_choice(sid, 'a', ep, 'lowman', 'Low man leaves early and meets the roller (master E2AL-044 ch7)'),
             'b': graft_choice(sid, 'b', ep, 'lowman', 'late', T, 'Low man waits: late weak-side help (master E2AL-044 mistake)')}
    meta = {
        'id': sid, 'title': 'Spain pick and roll: when does the low man leave the corner?', 'level': 'L2',
        'concepts': ['help-rotation', 'pnr-offense-reads'], 'role': 'X4, the low man in the weak-side corner',
        'base': f'E2AL-{ep}/lowman', 'pause_t': T,
        'prompt': 'You are X4, the low man. Both screen defenders are busy and five is turning to roll. Go now, or wait?',
        'lessons': [L(ep, 174.9, 'When the first defenders are occupied, the low man protects the basket.'),
                    L(ep, 180.5, 'He leaves the corner as the roller turns, not after the catch.'),
                    L(ep, 185.6, 'He meets the roller early, outside the restricted area.'),
                    L(ep, 190.1, 'Then he recovers to his shooter with a controlled closeout.'),
                    L(ep, 276.9, 'Late weak-side help. The roller is already at the rim.')],
        'choices': [
            {'id': 'a', 'label': 'Leave now: meet the roller early', 'quality': 'best',
             'result': 'You meet five outside the restricted area; the ball goes out to the corner and you recover with a controlled closeout.',
             'why': 'He leaves the corner as the roller turns, not after the catch, and meets him early, outside the restricted area (E2AL-044 3:00, 3:05). The kick-out to your corner is the price: recover with a controlled closeout (3:10).'},
            {'id': 'b', 'label': 'Wait for the catch, then help', 'quality': 'poor',
             'result': 'Five catches on the move and scores before you arrive.',
             'why': 'Late weak-side help: the roller is already at the rim (E2AL-044 4:36). Help that starts after the catch is too late.'}],
        'source': 'E2AL-044 "Defending the Spain Pick and Roll": master lowman to the pause, then the sibling master late (X4 differs by 0.16 m at the pause, C1 blend 0.6 s).',
        'review': 'REVIEW_REQUIRED (coach)'}
    return meta, plays


def s_lowman_closeout():
    sid, ep, T = 'low-man-closeout', '044', 3.3
    plays = {'a': master_choice(sid, 'a', ep, 'lowman', 'Controlled closeout (master E2AL-044 ch7)'),
             'b': graft_choice(sid, 'b', ep, 'lowman', 'fly', T, 'Uncontrolled closeout (master E2AL-044 mistake)')}
    meta = {
        'id': sid, 'title': 'After the help: the low man closes out to the corner', 'level': 'L1',
        'concepts': ['closeouts', 'help-rotation'], 'role': 'X4, the low man recovering to the corner shooter',
        'base': f'E2AL-{ep}/lowman', 'pause_t': T,
        'prompt': 'You stopped the roller; the ball is kicked out to your man in the corner. How do you close out?',
        'lessons': [L(ep, 190.1, 'Then he recovers to his shooter with a controlled closeout.'),
                    L(ep, 225.9, 'The extra pass: sprint, and close out under control.'),
                    L(ep, 285.3, 'An uncontrolled closeout. One fake, and he drives past.'),
                    L(ep, 290.2, 'The right way: short steps, high hands, stay in front.')],
        'choices': [
            {'id': 'a', 'label': 'Sprint, then short steps and high hands', 'quality': 'best',
             'result': 'You arrive balanced and in front: no clean shot, no drive.',
             'why': 'The extra pass: sprint, and close out under control (E2AL-044 3:45). Short steps, high hands, stay in front (4:50).'},
            {'id': 'b', 'label': 'Fly at him to block the shot', 'quality': 'poor',
             'result': 'One shot fake and he drives past you along the baseline.',
             'why': 'An uncontrolled closeout. One fake, and he drives past (E2AL-044 4:45).'}],
        'source': 'E2AL-044: master plays lowman and fly are identical until 3.3 s (no blend needed).',
        'review': 'REVIEW_REQUIRED (coach)'}
    return meta, plays


def s_closeout():
    sid, ep, T = 'attack-closeout', '020', 2.95
    base, _ = load_master(ep, 'ex2')
    b = Branch(base, T, f'learn-sit-{sid}-b', 'Attacking a flying closeout: shot anyway, contested miss')
    for p in ('O1', 'O2', 'O4', 'O5', 'X1', 'X2', 'X4'):
        b.stand(p, T + 0.6)
    b.run('X3', [(-4.45, 6.0)], speed=5.0, acc=7.5, dec=7.0)
    b.stand('O3', 3.3)
    rim = b.miss('O3', 3.3, hit=0.18)
    b.run('X5', [(0.35, 2.35)], t0=3.5, speed=2.5)
    b.run('X4', [(-1.0, 2.5)], t0=3.6, speed=2.0)
    b.ball.append({'type': 'hold', 'player': 'X5', 'from': r3(rim + 0.55), 'to': r3(rim + 1.6), 'rebound': 0.6})
    b.holder, b.tb = 'X5', r3(rim + 1.6)
    b.act('X5', {'type': 'chin', 'from': r3(rim + 0.55), 'to': r3(rim + 1.4), 'face': 'ball'})
    pb = b.finalize()
    for e in pb['ball']:
        if e['type'] == 'shot':
            e['contested'] = True
    meta = {
        'id': sid, 'title': 'Attacking a closeout: the defender flies at you', 'level': 'L1',
        'concepts': ['closeouts', 'reading-the-game'], 'role': 'O3, the wing receiving the kick-out',
        'base': f'E2AL-{ep}/ex2', 'pause_t': T,
        'prompt': 'You catch the kick-out. Your defender is sprinting at you, high hands, weight forward. Shoot, drive or hold?',
        'lessons': [L(ep, 59.9, 'Far and late: shoot. Fast and out of control: drive. Under control: attack the side he gives you.'),
                    L(ep, 112.3, 'This time the defender flies out to take away the shot. He is running too fast to stop.'),
                    L(ep, 255.3, 'Predetermining the decision. He shoots, no matter what the defender does.'),
                    L(ep, 267.1, 'Holding the ball too long. The advantage disappears.'),
                    L(ep, 271.1, 'Shoot, drive, or pass, in less than a second.'),
                    L(ep, 280.0, 'Attack his hip, not his chest.')],
        'choices': [
            {'id': 'a', 'label': 'Drive past his shoulder', 'quality': 'best',
             'result': 'He cannot stop: you go by, the help arrives late, layup.',
             'why': 'Fast and out of control: drive. He is running too fast to stop; drive past his shoulder, into the space he just left (E2AL-020 1:52). Attack his hip, not his chest (4:40).'},
            {'id': 'b', 'label': 'Shoot it anyway', 'quality': 'poor',
             'result': 'A contested jumper over high hands: miss, defensive rebound.',
             'why': 'He closes out to take away the shot; shooting over him is predetermining the decision (E2AL-020 4:15). Far and late is the shot, not this.'},
            {'id': 'c', 'label': 'Hold it and look', 'quality': 'poor',
             'result': 'He recovers, the defense is set again, the ball goes back out.',
             'why': 'Holding the ball too long: the advantage disappears (E2AL-020 4:27). Shoot, drive or pass in less than a second (4:31).'}],
        'source': 'E2AL-020 "Attacking Defensive Closeouts": master ex2 (a), master ex2 to the pause then sibling master m-hold (c, C1 blend 0.7 s), authored contested miss (b).',
        'review': 'REVIEW_REQUIRED (coach)'}
    plays = {'a': master_choice(sid, 'a', ep, 'ex2', 'Flying closeout: drive past his shoulder (master E2AL-020)'), 'b': pb,
             'c': graft_choice(sid, 'c', ep, 'ex2', 'm-hold', T, 'Flying closeout: holding the ball (master E2AL-020 m-hold)', blend=0.7)}
    return meta, plays


GATHER, PASS_T0, PASS_T1 = 2.55, 2.85, 3.45   # blitz (V005 polish): dribble alive to 2.55, pick-up + load, pass over the top


def blitz_trap_hold(base):
    """V005 polish (review R24): in master E2AL-044/blitz X5 reaches the trap at ~1.6 s and starts recovering at 1.72 s,
    BEFORE the pass out (2.6 s), and O1 picks up his dribble at 2.25 s: at the old decision frame (2.2 s) no trap was
    visible and the popper had not separated yet. Here X5 holds the trap (shoulder to shoulder with X1, ~1 m off the ball)
    until the pass, then runs the master's own recovery path (same shape, delayed, blended from the trap spot); O1 keeps a
    live dribble to 2.55 s (splitting is a legal option at the pause), picks up (0.3 s, the engine's pick-up blend) and
    throws the master's overhead pass over the trap 0.25 s later than the master (flight 0.6 s instead of 0.7 s).
    Everything else is the master. Engine frame (x = -coach sx)."""
    b = copy.deepcopy(base)
    tr = b['tracks']['X5']
    t_hold, t_rec, spot = 1.72, PASS_T0 - 0.04, (-2.47, 9.08)
    pre = [w for w in tr if w[0] <= t_hold + 1e-9]
    x0, y0 = pre[-1][1], pre[-1][2]
    ss = lambda u: u * u * (3 - 2 * u)
    hold = []
    t = t_hold + 0.04
    while t < t_rec - 1e-9:
        u = ss(min(1.0, (t - t_hold) / 0.6))
        hold.append([round(t, 4), round(x0 + (spot[0] - x0) * u, 4), round(y0 + (spot[1] - y0) * u, 4)])
        t += 0.04
    dt, t_end = t_rec - t_hold, 3.6          # master recovery: 1.72 -> 3.6 s
    ox, oy = spot[0] - x0, spot[1] - y0
    rec = []
    for w in tr:
        if w[0] < t_hold - 1e-9 or w[0] > t_end + 1e-9:
            continue
        k = 1 - ss(min(1.0, (w[0] - t_hold) / (t_end - t_hold)))
        rec.append([round(w[0] + dt, 4), round(w[1] + ox * k, 4), round(w[2] + oy * k, 4)])
    rec = [w for w in rec if w[0] > hold[-1][0] + 1e-9]
    trk = pre + hold + rec
    if trk[-1][0] < b['duration']:
        trk.append([b['duration'], trk[-1][1], trk[-1][2]])
    b['tracks']['X5'] = trk
    ball = []
    for e in b['ball']:
        e = dict(e)
        if e['type'] == 'hold' and e['player'] == 'O1':
            if e.get('dribble'):
                e['to'] = GATHER
            elif e['from'] == 2.25:
                e['from'], e['to'] = GATHER, PASS_T0 - 0.05
            else:
                e['from'], e['to'] = PASS_T0 - 0.05, PASS_T0
        elif e['type'] == 'pass' and e['from'] == 'O1':
            e['t0'], e['t1'] = PASS_T0, PASS_T1
        elif e['type'] == 'hold' and e['player'] == 'O2' and e['from'] == 3.3:
            e['from'] = PASS_T1
        ball.append(e)
    b['ball'] = ball
    sh = PASS_T0 - 2.6
    acts = b.get('actions', {})
    for a in acts.get('O1', []):
        if a.get('face') == 'O2':
            a['from'], a['to'] = r3(a['from'] + sh), r3(a['to'] + sh)
        elif a['from'] == 2.82:
            a['from'] = r3(2.82 + sh)
        elif a['to'] == 2.28:
            a['to'] = r3(2.28 + sh)
    for a in acts.get('O2', []):
        if a['type'] == 'catchReady':
            a['to'] = r3(PASS_T1 + 0.06)
        elif a['from'] == 3.36:
            a['from'] = r3(PASS_T1 + 0.06)
    mk = b.get('marks', {})
    b['marks'] = {**mk, 'p_out': PASS_T0, 'p_out_c': PASS_T1, 'recover': r3(mk.get('recover', 2.9) + sh), 'trap_hold': t_hold, 'x5_recover': r3(t_rec)}
    b['source'] = b.get('source', '') + ' | V005 polish: X5 holds the trap until the pass, O1 dribbles to 2.55 s, pass out at 2.85 s (tools/learn_situations/author.py blitz_trap_hold).'
    return b


def blitz_decision_t(base, step=0.05):
    """first moment (before the gather) where the read is visible: both trappers within 1.3 m of the ball, X2 sunk to the
    short roll (<= 1.2 m) and the popper separated from him (>= 1.8 m)"""
    tr = base['tracks']
    d = lambda p, q, t: math.dist(sl.ppos(tr[p], t), sl.ppos(tr[q], t))
    t = 1.5
    while t <= GATHER - 0.03 + 1e-9:
        if d('X1', 'O1', t) <= 1.3 and d('X5', 'O1', t) <= 1.3 and d('X2', 'O5', t) <= 1.2 and d('X2', 'O2', t) >= 1.8:
            return round(t, 2)
        t += step
    raise ValueError('blitz: no frame shows the trap and the free popper before the gather')


def s_blitz():
    sid, ep = 'pnr-blitz', '044'
    base = blitz_trap_hold(load_master(ep, 'blitz')[0])
    T = blitz_decision_t(base)
    # b: pocket pass to the short roll, but X2 has already sunk to it: deflected / intercepted
    b = Branch(base, T, f'learn-sit-{sid}-b', 'PnR vs blitz: pocket pass into the covered short roll')
    b.keep('O3', 'O4', 'X3', 'X4', 'O2')
    b.run('X1', [(2.25, 10.55)], speed=1.2)
    b.stand('X5', T + 0.4)
    b.stand('O1', T + 0.4)
    b.run('O5', [(0.7, 5.85)], speed=2.0)
    b.run('X2', [(1.3, 5.6), (1.55, 7.2)], t0=T, speed=3.8, acc=7.5)
    b.act('O1', {'type': 'face', 'face': 'O5', 'from': T, 'to': r3(T + 0.5)})
    t = b.intercept('O1', 'X2', r3(T + 0.45), over=['X1', 'X5'])
    b.stand('X2', t + 0.8)
    pb = b.finalize()
    # c: try to split the trap: the two defenders close the gap, the ball is stripped
    c = Branch(base, T, f'learn-sit-{sid}-c', 'PnR vs blitz: splitting a closed trap, ball stripped')
    c.keep('O3', 'O4', 'X3', 'X4', 'O2', 'O5', 'X2')
    c.drive('O1', [(2.7, 9.6)], speed=1.8)
    c.run('X5', [(2.05, 9.25)], speed=2.2)
    c.run('X1', [(2.25, 10.3)], speed=1.5)
    t = c.intercept('O1', 'X5', r3(T + 0.35), fl=0.1, over=['X1'])
    c.stand('X5', t + 1.0)
    c.notes.append('The strip is modelled as a short pass caught by X5 (engine intercept=true).')
    pc = c.finalize()
    a = sl.master_branch(base, f'learn-sit-{sid}-a', 'PnR vs blitz: pass out over the top (master E2AL-044 ch6, X5 holds the trap)')
    a['learnMeta'] = {**base.get('learnMeta', {}), 'master': f'E2AL-{ep}/blitz', 'kind': 'master',
                      'adjusted': 'X5 holds the trap until the pass; O1 dribbles to 2.55 s; pass out 2.85-3.45 s (master 2.6-3.3) (V005 polish, review R24)'}
    meta = {
        'id': sid, 'title': 'Pick and roll vs a blitz: where is the free man?', 'level': 'L2',
        'concepts': ['pnr-offense-reads', 'pnr-coverages', 'reading-the-game'], 'role': 'O1, the ball handler being trapped',
        'base': f'E2AL-{ep}/blitz', 'pause_t': T,
        'prompt': 'Both defenders trap you above the screen, your dribble is alive. The back screener\'s defender has sunk to the short roll. What now?',
        'lessons': [L(ep, 154.8, 'Two defenders trap the ball. The back screen hits nobody.'),
                    L(ep, 159.4, 'Behind the trap, four defend three. The back screener\'s defender sinks to the short roll.'),
                    L(ep, 165.3, 'The pass out goes over the top, and the defense recovers.'),
                    L(ep, 169.3, 'But a quick pass to the short roll beats it. The low man steps up, and the corner opens.'),
                    L('004', 405.4, 'A split blitz.'),
                    L('004', 408.3, 'Close the gap.')],
        'choices': [
            {'id': 'a', 'label': 'Pass over the top to the popping screener', 'quality': 'best',
             'result': 'The ball is out of the trap and safe with the free man; the defense has to recover.',
             'why': 'Here the short roll is already taken (X2 sank to it), so the free man is the popper: get the ball out over the top (E2AL-044 2:45). In the master the defense then recovers: the next pass has to be quick to keep the 4 v 3 (REVIEW_REQUIRED (coach)).'},
            {'id': 'b', 'label': 'Pocket pass to the short roll', 'quality': 'poor',
             'result': 'X2 is waiting in front of the roller: the pocket pass is picked off.',
             'why': 'A quick pass to the short roll beats a blitz when nobody has sunk to it (E2AL-044 2:49). Here the back screener\'s defender is already there (2:39): read who is free before you throw.'},
            {'id': 'c', 'label': 'Split the trap on the dribble', 'quality': 'poor',
             'result': 'The two trappers close the gap and strip the ball.',
             'why': 'A good blitz is shoulder to shoulder and closes the gap (E2AL-004 6:45, 6:48). Splitting only works if the trap leaves a gap; this one does not. REVIEW_REQUIRED (coach): the strip is a modelled outcome, not a master clip.'}],
        'source': (f'E2AL-044 master blitz (a, with X5 holding the trap until the pass: V005 polish, review R24); b/c authored '
                   f'from it at {T} s, the first moment the trap and the free popper are both visible (tools/learn_situations).'),
        'review': 'REVIEW_REQUIRED (coach)'}
    plays = {'a': a, 'b': pb, 'c': pc}
    return meta, plays


def s_stagger():
    sid, ep, T = 'stagger-read', '030', 4.0
    base, _ = load_master(ep, 'fade')
    keep = ('O3', 'X3', 'O4', 'X4', 'O5', 'X5', 'X1')
    b = Branch(base, T, f'learn-sit-{sid}-b', 'Stagger: running to the wing anyway, the defender is there first')
    b.keep(*keep)
    b.run('O2', [(-4.6, 5.0), (-5.0, 6.4)], speed=4.6)
    b.run('X2', [(-2.9, 3.9), (-4.35, 5.75)], t0=T + 0.1, speed=5.0)
    b.stand('O1', T + 2.6)
    pb = b.finalize(end=T + 2.8)
    c = Branch(base, T, f'learn-sit-{sid}-c', 'Stagger: curling into a crowded lane')
    c.keep(*keep)
    c.run('O2', [(-2.9, 4.4), (-1.4, 4.7)], speed=4.2)
    c.run('O2', [(-3.0, 4.35), (-4.7, 5.8)], t0=T + 1.7, speed=3.0)
    c.run('X2', [(-2.0, 3.5), (-1.95, 3.9)], t0=T + 0.1, speed=3.6)
    c.run('X2', [(-3.9, 4.9)], t0=T + 2.3, speed=3.0)
    c.stand('O1', T + 2.4)
    pc = c.finalize(end=T + 2.6)
    meta = {
        'id': sid, 'title': 'Advantage after a screen: read the stagger defender', 'level': 'L2',
        'concepts': ['off-ball-screens-offense', 'stagger-screen', 'defense-recognition'], 'role': 'O2, the shooter coming off the stagger',
        'base': f'E2AL-{ep}/fade', 'pause_t': T,
        'prompt': 'You come off the first screen. Your defender anticipates and cuts under the screens, towards the wing. Which cut?',
        'lessons': [L(ep, 141.4, 'Now the most important part: read your defender.'),
                    L(ep, 159.4, 'He cheats under the screens: fade.'),
                    L(ep, 220.5, 'The fade. Your defender anticipates the route and cuts under the screens, to beat you to the wing.'),
                    L(ep, 232.2, 'Read it, and fade to the corner. The screener seals his way back.'),
                    L(ep, 238.7, 'The pass goes over the top. Long closeout, open shot.'),
                    L(ep, 153.3, 'He gets caught on the screens: straight out, catch and shoot.'),
                    L(ep, 214.2, 'If he chases from the very first screen, don\'t wait. Curl the first screen, into the middle of the lane.')],
        'choices': [
            {'id': 'a', 'label': 'Fade to the corner', 'quality': 'best',
             'result': 'The screener seals, the pass goes over the top: long closeout, open corner three.',
             'why': 'He cheats under the screens: fade (E2AL-030 2:39). The screener seals his way back and the pass goes over the top (3:52, 3:58).'},
            {'id': 'b', 'label': 'Keep going straight to the wing', 'quality': 'poor',
             'result': 'He beat you to the wing: the catch is denied, no shot.',
             'why': 'Cutting under is exactly how he beats you to the wing (E2AL-030 3:40). Straight out is the answer when he gets caught on the screens and trails (2:33).'},
            {'id': 'c', 'label': 'Curl into the lane', 'quality': 'poor',
             'result': 'You curl into him and the screeners\' defenders: the lane is full, no pass.',
             'why': 'The curl beats a defender who chases from behind (E2AL-030 3:34). This one is already inside, under the screens: curling runs into him.'}],
        'source': 'E2AL-030 "The Stagger Screen": master fade (a); b/c authored from the master at 4.0 s.',
        'review': 'REVIEW_REQUIRED (coach)'}
    plays = {'a': master_choice(sid, 'a', ep, 'fade', 'Stagger: fade to the corner (master E2AL-030)'), 'b': pb, 'c': pc}
    return meta, plays


def s_3v2():
    sid, ep, T = 'three-on-two', '026', 7.4
    base, _ = load_master(ep, 'c11-3v2')

    def set_defense(br, t0):
        # the beaten defenders sprint back and the offense has to set up: no numbers any more
        br.run('X1', [(-1.2, 8.6)], t0=t0, speed=5.5)
        br.run('X2', [(-3.9, 6.9)], t0=t0, speed=5.5)
        br.run('X3', [(0.3, 9.5), (-1.3, 3.2)], t0=t0, speed=5.5)
        br.run('O3', [(-0.8, 11.0)], t0=t0, speed=4.5)
        br.run('O4', [(1.5, 13.0)], t0=t0, speed=3.5)

    b = Branch(base, T, f'learn-sit-{sid}-b', '3 v 2: slowing down, the defense gets back')
    b.drive('O1', [(3.6, 9.1)], speed=2.0, t1=9.9)
    b.run('X5', [(2.85, 8.1)], speed=3.0)
    b.run('X4', [(0.4, 4.2)], speed=2.5)
    b.run('O2', [(-5.6, 5.2)], speed=3.0)
    b.run('O5', [(5.9, 2.6)], speed=3.0)
    set_defense(b, T + 0.3)
    pb = b.finalize(end=10.6)
    c = Branch(base, T, f'learn-sit-{sid}-c', '3 v 2: early pass before anyone commits')
    c.run('O2', [(-5.0, 5.4)], speed=3.0, acc=5.0)
    c.run('O5', [(5.9, 2.6)], speed=3.0)
    cat = c.pass_('O1', 'O2', 7.55, style='chest')
    c.run('X4', [(-4.1, 5.0)], t0=7.75, speed=5.0)
    c.run('X5', [(1.2, 8.6), (0.2, 4.6)], t0=7.75, speed=5.0)
    c.run('O1', [(3.5, 8.1)], speed=3.0)
    set_defense(c, T + 0.3)
    c.stand('O2', cat + 2.0)
    pc = c.finalize(end=10.6)
    meta = {
        'id': sid, 'title': 'Three on two after the press: when do you pass?', 'level': 'L2',
        'concepts': ['transition-offense', 'advantage-creation', 'press-break-principles'], 'role': 'O1, the ball handler in the middle',
        'base': f'E2AL-{ep}/c11-3v2', 'pause_t': T,
        'prompt': 'Two lines beaten: three of you against two defenders, the others are still behind the ball. What do you do?',
        'lessons': [L(ep, 233.7, 'Every line you beat leaves defenders behind the ball. Three attackers against two defenders. Fill the lanes, keep the width.'),
                    L(ep, 245.9, 'Make a defender commit, then pass. Three on two becomes two on one. Layup.'),
                    L(ep, 254.2, 'Read the numbers. With an advantage, accelerate.'),
                    L(ep, 257.5, 'Without it, slow down, keep the ball, and set up your offense.')],
        'choices': [
            {'id': 'a', 'label': 'Attack until a defender commits, then pass', 'quality': 'best',
             'result': 'The top defender commits, 3 v 2 becomes 2 v 1: layup.',
             'why': 'Make a defender commit, then pass. Three on two becomes two on one (E2AL-026 4:05). With an advantage, accelerate (4:14).'},
            {'id': 'b', 'label': 'Slow down and set up the offense', 'quality': 'poor',
             'result': 'The beaten defenders get back: 5 v 5 in the half court, the advantage is gone.',
             'why': 'Slowing down is right WITHOUT numbers (E2AL-026 4:17). With a 3 v 2 it gives the defense time to recover.'},
            {'id': 'c', 'label': 'Pass to the wing right away', 'quality': 'poor',
             'result': 'Nobody committed: the bottom defender takes the wing, the other drops, the trailers arrive.',
             'why': 'An early pass before a defender commits lets the two defenders split the three attackers without a rotation (E2AL-026 4:05: make one commit first). REVIEW_REQUIRED (coach): authored outcome.'}],
        'source': 'E2AL-026 "Breaking a 1-2-2 Full Court Press": master c11-3v2 (a); b/c authored from the master at 7.4 s.',
        'review': 'REVIEW_REQUIRED (coach)'}
    plays = {'a': master_choice(sid, 'a', ep, 'c11-3v2', '3 v 2: make one commit, 2 v 1 (master E2AL-026)'), 'b': pb, 'c': pc}
    return meta, plays


SITUATIONS = [s_pnr_drop, s_blitz, s_lowman, s_help, s_closeout, s_xout, s_3v2, s_stagger, s_lowman_closeout]


def _fmt(t):
    return f'{int(t // 60)}:{int(t % 60):02d}'


def _retime(meta):
    """the 'why' texts cite lesson moments as m:ss written from the lesson outline; snap each one to the exact start of
    the nearest lesson-link quote (<= 15 s away) so the citation and the deep link agree (sit_validate.py checks it)"""
    import re
    ts = [l['t'] for l in meta['lessons']]

    def snap(m):
        mm, ss = m.group(1).split(':')
        t = int(mm) * 60 + int(ss)
        best = min(ts, key=lambda x: abs(x - t))
        if abs(best - t) > 15:
            raise ValueError(f'{meta["id"]}: cited {m.group(1)} has no lesson link within 15 s')
        return _fmt(best)
    for c in meta['choices']:
        c['why'] = re.sub(r'\b(\d{1,2}:\d{2})\b', snap, c['why'])


def build(only=None):
    out = []
    os.makedirs(PLAYS, exist_ok=True)
    for f in SITUATIONS:
        meta, plays = f()
        if only and meta['id'] not in only:
            continue
        meta['play'] = f'learn-sit-{meta["id"]}-a'
        _retime(meta)
        meta['masters'] = {l['lesson']: sl.master_version(l['lesson'][-3:]) for l in meta['lessons']}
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
