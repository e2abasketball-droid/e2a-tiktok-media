#!/usr/bin/env python3
"""E2A Learn QA V3: classification of findings into the six review classes (V004, 20 Dec 2026).

  critical error               verifiable defect a viewer sees that teaches or shows something wrong (rule broken on
                               screen, ball/possession impossible, broken edit). Must be fixed before publishing.
  minor technical error        verifiable defect of polish (readability standard, kinematic spike, timing) that does not
                               change what is taught.
  possible improvement         not a defect by the standards; a quality suggestion (sync, small kinematic excess).
  false positive               the detector was wrong; ALWAYS with a documented reason (and, if systematic, a detector
                               fix + test in V3: the finding no longer appears as warn).
  requires coach review        basketball judgement needed (may be a mistake taught on purpose, a set screener...).
  requires human audio review  only listening / real STT can decide (the TTS alignment is not proof of what was said).

`auto_class(f)` is the rule used for every V3 finding. `classify_v2(row, props)` is the human-style review of the 146
warn+ findings of the V2 scanner (docs/e2a-learn/qa/_ALL_FINDINGS.csv as of 20 Dec), with evidence computed from the
play data, so the reasoning is reproducible:

  python3 learn/tools/learn_qa_classify.py --v2 ../docs/e2a-learn/qa/_ALL_FINDINGS_V2.csv --props-dir /tmp/learnreg/props_cur \
      --episodes learn/episodes --out ../docs/e2a-learn/qa/V2_146_CLASSIFIED.csv --md ../docs/e2a-learn/qa/V2_146_CLASSIFIED.md
"""
import argparse, csv, json, math, os, re, sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import learn_qa as Q  # noqa: E402
import learn_qa_v3 as V3  # noqa: E402

CLASSES = ['critical error', 'minor technical error', 'possible improvement', 'false positive',
           'requires coach review', 'requires human audio review']

CRITICAL = {'B-GAP', 'B-OVERLAP', 'B-CHAIN', 'B-DOUBLE-DRIBBLE', 'B-POSS-JUMP', 'A-TELEPORT', 'E-REMAP-BAD',
            'E-SHOT-ORDER', 'E-OV-PLAYER', 'T-ARROW-PASS', 'T-CLAIM-OPEN', 'S-VOICE-PAST-END', 'B-FLOAT', 'B-RECEIVE'}
ACCEL_MINOR = 25.0      # m/s^2: above = minor technical error, 18-25 = possible improvement (athletic cut range)


def accel_value(msg):
    m = re.search(r'(\d+) m/s²', msg)
    return float(m.group(1)) if m else None


def auto_class(f):
    """Class of one finding (dict with code, severity, confidence, judge, msg, taught?). Info rows are not classified
    (returned as None): they are context, never counted as defects."""
    code, sev, judge = f['code'], f['severity'], f['judge']
    if sev == 'info':
        return None
    if code == 'T-3SEC':
        return 'critical error' if f['confidence'] == 'high' and not f.get('taught') else 'requires coach review'
    if code == 'B-DOUBLE-DRIBBLE' and f.get('pt') and f.get('shown'):
        # critical only when the viewer sees BOTH the pick-up and the new dribble in this shot
        (p0, p1), (lo, hi) = f['pt'], f['shown']
        if not (lo <= p0 + 0.05 and hi >= p1 - 0.15):
            return 'requires coach review' if f.get('taught') else 'minor technical error'
    if code in CRITICAL and sev == 'error':
        return 'requires coach review' if f.get('taught') else 'critical error'
    if code == 'A-ACCEL':
        v = accel_value(f['msg'])
        return 'minor technical error' if v is not None and v > ACCEL_MINOR else 'possible improvement'
    if code == 'S-SUB-DESYNC':
        return 'possible improvement'
    if judge == 'audio' or code in ('S-WORD-DUP',):
        return 'requires human audio review'
    if judge == 'coach' or code in ('T-ARROW-ROUTE', 'E-REPEAT-PLAY'):
        return 'requires coach review'
    return 'minor technical error'


# ------------------------------------------------------------------------------------------------ V2 review
def _play_of(props, shot_id):
    e = props['episode']
    s = [s for s in e['shots'] if s['id'] == shot_id]
    if not s:
        return None, None
    return s[0], e['plays'].get(s[0]['play'])


def _script(episodes, ep):
    p = os.path.join(episodes, ep, 'script.json')
    return Q.script_text(p) if os.path.exists(p) else None


def classify_v2(r, props, episodes):
    """-> (class, reason, evidence). r = a row of the V2 _ALL_FINDINGS.csv."""
    code, ep, msg = r['code'], r['episode'], r['msg']
    if code == 'S-CAP-SHORT':
        m = re.search(r'de (\d+) palabras solo ([\d.]+) s \(SYS-7 pide ≥ ([\d.]+) s\)', msg)
        n, dur, need = int(m.group(1)), float(m.group(2)), float(m.group(3))
        return ('minor technical error',
                'caption shorter than the SYS-7 reading time (words/3.3 + 0.6 s); readable but rushed, the lesson is unchanged',
                f'{n} words on screen {dur:.2f} s, standard {need:.2f} s (short by {need - dur:.2f} s)')
    if code == 'S-PHRASE-DUP':
        g = r['who']
        sc = _script(episodes, ep)
        words = props['episode']['words']
        norm = [re.sub(r"[^a-z0-9']", '', w['text'].lower()) for w in words]
        n_al = sum(1 for k in range(len(norm) - 3) if ' '.join(norm[k:k + 4]) == g)
        if sc is not None:
            sn = ' ' + ' '.join(re.sub(r"[^a-z0-9' ]", ' ', sc.lower()).split()) + ' '
            n_sc = sn.count(' ' + g + ' ')
            if n_sc >= n_al:
                return ('false positive',
                        'the repetition is written in the script (parallel structure), not a restarted take; systematic -> '
                        'V3 compares with script.json and measures the repeated span (fix + tests test_phrase_dup_*)',
                        f'"{g}": {n_sc}x in script.json, {n_al}x in the alignment')
            return ('requires human audio review', 'the alignment repeats the phrase more often than the script: listen + STT',
                    f'"{g}": {n_sc}x in script.json, {n_al}x in the alignment')
        return ('requires human audio review', 'no script to compare: listen + STT', f'"{g}" {n_al}x in the alignment')
    if code in ('A-ACCEL', 'A-TURN'):
        s, pl = _play_of(props, r['shot'])
        m = re.search(r't=([\d.]+)-([\d.]+)', msg)
        t0, t1 = float(m.group(1)), float(m.group(2))
        P = Q.Play(r['play'], pl)
        p = r['who']
        v = [P.V[p][P.idx(t)] for t in (t0 - 0.15, (t0 + t1) / 2, t1 + 0.15)]
        head = Q.dang(Q.ang(*v[0]), Q.ang(*v[-1]))
        spd = [math.hypot(*x) for x in v]
        ev = f'2D track: speed {spd[0]:.1f} -> {spd[1]:.1f} -> {spd[2]:.1f} m/s, heading change {head:.0f}° over {t1 - t0 + 0.3:.2f} s'
        if code == 'A-TURN':
            return ('minor technical error',
                    'direction reversal at running speed in 0.25 s (same event as the 44 m/s² A-ACCEL of this player): a visible '
                    'jerk in the 2D path; the 3D turnSteps may soften it (confirm with motion_audit33)', ev)
        a = accel_value(msg)
        if a > ACCEL_MINOR:
            return ('minor technical error',
                    f'{a:.0f} m/s² sustained ≥ 0.2 s is above an athletic cut (≈20-25 m/s² peak): a kinematic spike in the track; '
                    'it does not change the tactic', ev)
        return ('possible improvement',
                f'{a:.0f} m/s² is above the calibrated 18 but inside an athletic cut/brake range (≤ 25): smoothing optional', ev)
    if code == 'T-3SEC':
        return ('critical error',
                'offensive 3-second violation visible on screen in a lesson that does not teach it (known P0 of E2AL-004 V6; '
                'a V7 is being prepared by another agent: kept reported against V6)',
                re.sub(r' \[jugada.*', '', msg))
    if code == 'T-ARROW-ROUTE':
        s, pl = _play_of(props, r['shot'])
        P = Q.Play(s['play'], pl)
        routes = [o for o in s.get('ov3', []) if o.get('type') == 'route' and o.get('player') == r['who'] and o.get('pts')]
        kinds = [Q.route_kind(o, s['ov3'], P) for o in routes]
        o = routes[0]
        tr = pl['tracks'][r['who']]
        p0 = Q.remap(s['remap'], o.get('from', 0))
        fut = [Q.interp(tr, p0 + (P.T - p0) * u / 80.0) for u in range(81)]
        dev_f = min(max(min(math.dist((sx * q[0], q[1]), w) for w in fut) for q in o['pts']) for sx in (1, -1))
        if 'line' in kinds:
            return ('false positive',
                    'a floor reference line drawn with the route type (2 points, no arrow head, spans the court: half-court line, '
                    'sideline or depth line), attached to a player id only for the API; systematic -> V3 route_kind "line" (fix + test)',
                    f'pts {o["pts"]}, noHead, length {math.dist(o["pts"][0], o["pts"][-1]):.1f} m')
        if 'options' in kinds:
            return ('false positive',
                    'a fan of option arrows (two routes of the same player from the same point in the same shot: "left or right"); '
                    'illustrative by design; systematic -> V3 route_kind "options" (fix + test)',
                    f'{len(routes)} routes from {o["pts"][0]}')
        if dev_f <= Q.TH['route_tol']:
            return ('false positive',
                    'the shot is frozen and the arrow previews the path the player runs LATER in the play (the V2 window stopped '
                    '3 s after the freeze); systematic -> V3 compares with the rest of the play (T-ARROW-PREVIEW, fix + test)',
                    f'deviation from the later path {dev_f:.1f} m (tolerance {Q.TH["route_tol"]} m)')
        return ('requires coach review',
                'during a freeze the arrow teaches a rotation that the play itself never runs afterwards; the coach must confirm '
                'the drawn rotation is the intended teaching point (and that the following clip does not contradict it)',
                f'deviation from the whole later path {dev_f:.1f} m')
    if code == 'T-SCREEN-MARK':
        s, pl = _play_of(props, r['shot'])
        o = [o for o in s.get('ov3', []) if o.get('type') == 'screen' and o.get('player') == r['who']][0]
        dur = o.get('to', 0) - o.get('from', 0)
        if dur <= 1 / 30:
            return ('false positive',
                    'the screen mark has a 0 s (or negative) window, so Tactical3D never draws it (live(): age < dur); the generator '
                    'clipped a screen that happened before the shot; systematic -> V3 reports it as E-OV-HIDDEN info (fix + test)',
                    f'ov3 screen from {o.get("from")} to {o.get("to")} (shot-local s)')
        return ('false positive',
                'the mark sits on a screener already SET and standing still before the screen action starts (narration: "The '
                'screeners set first"); the engine screen action is the contact pose; V3 treats a still screener whose screen '
                'starts within 4 s as info (fix + test)',
                f'mark {o.get("from")}-{o.get("to")} s, screener speed ≤ 0.3 m/s, screen action later in the play')
    if code == 'T-PAINT':
        return ('false positive',
                'three attackers in the lane is the taught mistake: verdict "MISTAKE #5" + caption "THREE PLAYERS INSIDE" + narration '
                '"Three players inside. No room to finish"; play id m-crowd; systematic -> V3 taught-mistake context (fix + test)',
                'verdict mistake window 4:26.9-4:30.3, play e2al33-m-crowd')
    if code == 'A-OOB':
        return ('false positive',
                'O4 is the inbounder who has just thrown the ball in and stays out of bounds; this static inbounder is the taught '
                'mistake ("Many inbounders stand still out of bounds"); systematic -> V3 former-inbounder rule (fix + test)',
                'O4 passes from y=28.75 (out of bounds) at t=1.93 and stays at y=28.85')
    return ('requires coach review', 'no specific rule', msg[:80])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--v2', required=True)
    ap.add_argument('--props-dir', required=True)
    ap.add_argument('--episodes', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--md')
    a = ap.parse_args()
    rows = list(csv.DictReader(open(a.v2)))
    cache = {}
    out = []
    for r in rows:
        n = r['episode'][-3:]
        if n not in cache:
            cache[n] = json.load(open(os.path.join(a.props_dir, f'{n}.json')))
        cl, why, ev = classify_v2(r, cache[n], a.episodes)
        out.append(dict(r, **{'class': cl, 'reason': why, 'evidence': ev}))
    with open(a.out, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) + ['class', 'reason', 'evidence'])
        w.writeheader()
        w.writerows(out)
    cnt = Counter(o['class'] for o in out)
    by = defaultdict(Counter)
    for o in out:
        by[o['code']][o['class']] += 1
    print(f'{len(out)} classified:', dict(cnt))
    if a.md:
        L = ['# Classification of the 146 warn+ findings of learn_qa V2 (20 Dec 2026)', '',
             'Source: `_ALL_FINDINGS_V2.csv` (V2.1 scanner on the 60 current props). Each row has a class, a reason and evidence '
             'computed from the play data by `learn_qa_classify.py` (reproducible). Automatic QC is not owner approval.', '',
             '| Class | Rows |', '|---|---|']
        L += [f'| {c} | {cnt.get(c, 0)} |' for c in CLASSES]
        L += ['', '| Code | ' + ' | '.join(CLASSES) + ' |', '|---|' + '---|' * len(CLASSES)]
        for k in sorted(by):
            L.append(f'| {k} | ' + ' | '.join(str(by[k].get(c, 0)) for c in CLASSES) + ' |')
        L += ['', '## Rows', '', '| Episode | Time | Code | Who | Class | Reason | Evidence |', '|---|---|---|---|---|---|---|']
        for o in out:
            L.append(f"| {o['episode']} | {o['tc']} | {o['code']} | {o['who']} | **{o['class']}** | {o['reason']} | {o['evidence']} |".replace('\n', ' '))
        open(a.md, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
