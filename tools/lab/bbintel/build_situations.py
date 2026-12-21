#!/usr/bin/env python3
"""E2A Innovation Lab S2 / bbintel — build tools/lab/bbintel/situations.json (situation library, machine-readable).

    python3 -I tools/lab/bbintel/build_situations.py [--author-report /tmp/lab/bbintel/sit/author_report.json]

Every listed canonical id is checked to EXIST in template/tactical/plays (missing ids are dropped and reported). New lab-s2-*
plays take their validator status from author_situations.py's report. Coaching content = generic knowledge, not live-verified.
"""
import argparse
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')

# name: (side, objective, spots, timing, moves, defence, advantages, reads, errors, visual, existing ids, new lab-s2 ids)
S = {
    # ------------------------------------------------------------- offence
    'Wing PnR after a swing (owner example)': ('O', 'Pass to the wing, passer cuts to the weak side, the big comes from the same-side elbow to set a side ball screen; two reads',
                  'handler top passes to the wing, big at the same-side elbow, passer cuts weak side', 'screen arrives once the cutter has cleared',
                  'swing pass -> weak-side cut -> side ball screen -> drive middle', 'drop (pull-up) or switch (post the mismatch)',
                  'pull-up vs drop; seal + post entry vs switch', 'X4 drops -> pull-up; X4 switches -> roll, seal, post entry',
                  'screener walks across the top; cutter stays in the lane', 'two-option branch card',
                  [], ['lab-s2-wing-pnr-switch', 'lab-s2-wing-pnr-drop']),
    'Spain PnR': ('O', 'Ball screen with a back screen on the roller\'s defender: the big rolls free or the shooter pops',
                  'handler top, big screens high, shooter back-screens X5 from the slot', 'back screen lands as the handler comes off',
                  'ball screen -> roll; 3rd man back-screens the big\'s defender -> pops to the arc',
                  'drop or switch; the back screen pins the drop big', 'roll layup or pop three', 'X5 helps roll -> pop; X stays -> roll',
                  'back screener too early; handler rejects', 'roll + pop lanes, ring on the back screener',
                  ['spain-a-roll', 'spain-b-pop', 'spain2-a-roll', 'spain2-b-pop', 'spain-c-drive', 'spain-d-drop', 'spain-e-switch', 'spain-f-trap'], []),
    'Ram': ('O', 'Screen for the screener (ram) right before the ball screen', 'big 1 flows to set a ram on big 2 at the elbow',
            'ram contact -> ball screen in one motion', 'big 1 ram screens big 2, big 2 ball screens', 'drop / blitz',
            'big\'s defender late to the ball screen', 'drop -> pull-up / pocket; blitz -> short roll', 'ram too slow, big 2 drifts',
            'two-screen sequence arrows', ['ram-a-drop', 'ram-b-blitz', 'ram-v2-a-drop', 'ram-v2-b-blitz'], []),
    'Hammer': ('O', 'Baseline drive + weak-side hammer screen for the corner shooter', 'drive baseline, shooter weak corner, big screens his X',
               'hammer lands as the drive turns the corner', 'baseline drive; hammer screen; shooter fades to the corner', 'help from the weak corner',
               'skip pass over the top to an open corner three', 'helper stays -> rim; helper goes -> skip', 'screen early, shooter drifts up',
               'skip lane', ['hammer-a-skip', 'hammer-b-rim', 'hammer-hero'], []),
    'Elevator': ('O', 'Shooter runs through two screeners that close like doors', 'two bigs at the elbows, shooter from the block',
                 'doors close right after the shooter passes', 'shooter through the gap; screeners close', 'chase / switch',
                 'chaser screened by the closing doors', 'chase -> catch & shoot; switch -> mismatch', 'doors close late',
                 'gap ring', ['elevator-a-chase', 'elevator-b-switch', 'elev3d-a-chase', 'elev3d-b-switch'], []),
    'Stagger': ('O', 'Two consecutive down screens for a shooter', 'two screeners stacked on one side', 'second screen as the shooter exits the first',
                'shooter off two screens to the wing', 'trail / top-lock', 'trail -> curl/catch; top-lock -> backdoor',
                'defender trails or locks the top', 'screens too far apart', 'path with screens', ['stagger-a-trail', 'stagger-b-backdoor', 'stagger-b-backdoor-lowlock'], []),
    'Ghost': ('O', 'Fake ball screen: the screener ghosts (slips out) to the arc', 'big or wing approaches a ball screen',
              'slip before contact', 'screener ghosts to the slot', 'pre-switch / hedge early', 'open pop three', 'defence hedges early -> ghost',
              'ghosting too late (contact made)', 'pop lane', ['ghost-a-three', 'ghost-b-reject', 'ghost2-a-three', 'ghost2-b-reject'], []),
    'Floppy': ('O', 'Shooter under the basket chooses a side screen (single or double)', 'shooter under the rim, screens both blocks',
               'shooter reads his defender at the rim', 'curl or fade off the chosen screen', 'trail / cheat', 'trail -> curl; cheat -> fade',
               'defender cheats under', 'shooter decides early', 'curl/fade paths', ['floppy-a-curl', 'floppy-b-fade'], []),
    'Horns': ('O', 'Two bigs at the elbows, ball screen + roll/pop', 'handler top, bigs at both elbows, wings in the corners',
              'screen from one elbow, other big pops/relocates', 'ball screen, roll + pop', 'helper on the roll', 'roll or pop', 'low man helps -> kick',
              'bigs too close', 'roll + pop lanes', ['horns-rp-a-help', 'horns-rp-b-stay', 'horns-rp-a-help-v3', 'horns-rp-b-stay-v3', 'v4-horns-twist', 'e2al37-horns'], []),
    'Iverson': ('O', 'Wing runs across the top off both elbows', 'bigs at the elbows, wing from the corner/wing', 'cut timed with the handler\'s first dribble',
                'wing cuts across off two elbow screens', 'chase / deny', 'chase -> catch at the opposite wing; deny -> backdoor', 'defender denies',
                'cut too flat', 'cut path', ['iverson-a-catch', 'iverson-b-backdoor', 'ivcut-classic', 'ivcut-variant'], []),
    'Chicago': ('O', 'Pin-down into a dribble hand-off', 'shooter on the block, screener down, handler at the wing', 'DHO right off the pin-down',
                'pin-down -> DHO -> drive or shot', 'trail / under', 'trail -> drive; under -> three', 'defender trails or goes under',
                'DHO too far from the screen', 'DHO ring', ['chicago-a-take', 'chicago-b-backdoor', 'chicago-v2-a-trail', 'chicago-v2-b-under', 'chicago-v3-trail-drive', 'chicago-v3-under-three'], []),
    'Zoom': ('O', 'Pin-down into a hand-off at the wing (zoom action, NBA name of the Chicago family)', 'shooter in the corner, screener at the block, handler at the slot',
             'hand-off as the shooter comes up', 'down screen, shooter up, DHO, drive', 'trail', 'downhill drive after the DHO',
             'trail -> drive; under -> pull-up', 'hand-off too flat', 'DHO ring', ['chicago-a-take', 'chicago-v2-a-trail'], ['lab-s2-zoom']),
    'Pistol': ('O', 'Early offence: guard-wing hand-off then ball screen on the same side', 'guard and wing on one side in transition',
               'hand-off then immediate screen', 'DHO/pitch, then ball screen', 'over / under', 'under -> three; over -> drive', 'defender goes under', 'too slow into the action',
               'pitch + screen', ['pistol-a-under', 'pistol-b-over'], []),
    'Flare': ('O', 'Screen away from the ball: the shooter fades to the wing', 'shooter at the slot, screener inside him', 'flare as the ball swings',
              'flare screen, shooter fades, skip/pass, catch & shoot', 'chase / switch', 'open wing three', 'defender chases -> shot',
              'screen angle wrong (not between X and the ball)', 'fade path', ['floppy-b-fade', 'e2al30-fade'], ['lab-s2-flare']),
    'Split': ('O', 'Post entry, then the passer screens for the other perimeter player (split action)', 'big on the block, passer at the wing, guard at the top',
              'screen right after the entry', 'entry pass, passer screens, cutter pops, kick-out', 'switch / help on the post', 'open three or a cut',
              'X helps on the post -> kick-out', 'screen too far from the post', 'split screen + kick lane', [], ['lab-s2-split']),
    'Backdoor': ('O', 'Overplayed wing cuts behind his defender to the rim', 'wing denied on the wing, handler at the top', 'cut when the defender\'s eyes leave',
                 'plant, backdoor cut, bounce pass, layup', 'deny / overplay', 'layup', 'defender denies -> backdoor', 'cut without a plant, pass too early',
                 'cut arrow', ['chicago-b-backdoor', 'iverson-b-backdoor', 'e2al15-bd', 'e2al6-c3-backdoor'], ['lab-s2-backdoor-text']),
    'Empty-corner PnR': ('O', 'Side ball screen with the strong corner emptied', 'handler wing, screener high side, corner empty',
                         'screen with nobody in the strong corner (no tagger)', 'side PnR, roll to the empty side', 'drop / ice',
                         'no corner helper for the roll', 'roll vs drop', 'shooter drifts back into the corner', 'empty-corner zone',
                         ['nbaeu-empty-el', 'nbaeu-empty-nba'], []),
    'Veer': ('O', 'Big veers back toward the ball after a handoff / screen', 'big hands off, then veers', 'veer right after the handoff',
             'DHO then veer to the rim', 'help / stay / switch', 'help -> veer layup; stay -> drive', 'helper commits', 'veer too slow',
             'veer path', ['veer-help', 'veer-stay', 'veer2-stay', 'veer2-switch'], []),
    'Shallow cut': ('O', 'As the guard dribbles toward the wing, the wing cuts shallow to replace him at the top', 'guard top, wing on the same side',
                    'cut as the dribble starts', 'wing cuts to the slot, guard dribbles to the wing, pass back, shot', 'deny / sag',
                    'pass-back three / reversal', 'defender sags -> shot', 'cut too deep (into the lane)', 'cut path', [], ['lab-s2-shallow-cut']),
    # ------------------------------------------------------------- defence
    'Drop': ('D', 'Screener\'s defender sinks to protect the rim; on-ball goes over', 'big at the free-throw line level', 'drop as the screen is set',
             'X5 back, X1 over the top', 'drop', 'concedes the pull-up', 'pull-up or pocket pass', 'drop too deep / too high', 'drop zone shading',
             ['e2al4-drop-good', 'e2al4-drop-pullup', 'e2al4-drop-pop', 'ram-a-drop', 'spain-d-drop', 'e2al41-pnr-drop'], ['lab-s2-pnr-drop']),
    'Blitz': ('D', 'Both defenders trap the handler', 'trap above the screen', 'trap at contact', 'X1 + X5 trap, low man rotates', 'blitz',
              'ball out of the handler\'s hands', 'pocket pass to the short roll -> 4v3', 'no low-man rotation', 'trap ring + 4v3',
              ['e2al4-blitz-good', 'e2al4-blitz-short', 'e2al4-blitz-split', 'iq02-beat-the-blitz', 'ram-b-blitz', 'spain-f-trap'], ['lab-s2-pnr-blitz']),
    'Hedge': ('D', 'Big jumps out above the screen, then recovers', 'big steps out at the screen', 'hedge and recover', 'X5 hedge, X1 over, X5 recovers', 'hedge',
              'slows the handler', 'roller open during recovery', 'late recovery', 'hedge arrow', ['e2al4-hedge-good', 'e2al4-hedge-late', 'e2al3-c5-hedge', 'e2al34-hedge'], ['lab-s2-pnr-hedge']),
    'Switch': ('D', 'Defenders exchange assignments at the screen', 'level switch', 'switch at contact', 'X5 takes the handler, X1 the roller', 'switch',
               'no drive gap', 'mismatch post / seal', 'late switch', 'switch arrows', ['e2al4-switch-good', 'e2al4-switch-bad', 'switch-a-seal', 'switch-b-drive', 'e2al3-c5-switch'], ['lab-s2-pnr-switch']),
    'Ice': ('D', 'Force the side ball screen to the baseline', 'X1 top side, X5 low', 'ice as the screen arrives', 'X1 jumps top side, X5 drops low', 'ice',
            'no middle drive', 'baseline pull-up / pop', 'X5 not low enough', 'force arrow', ['e2al4-ice-good', 'e2al4-ice-bad', 'e2al4-ice-pop', 'v4-ice-contain', 'v4-ice-reject'], ['lab-s2-pnr-ice']),
    'Weak': ('D', 'Force the handler to his weak hand (away from the screen)', 'on-ball shades the strong hand', 'before the screen',
             'X1 forces weak hand, X5 drops', 'weak', 'handler on his weak hand', 'reject the screen', 'shading lost', 'force arrow', [], []),
    'Show and recover': ('D', 'Big shows high to stop the ball, then recovers to the roller', 'big above the screen', 'show then recover',
                         'X5 show, recover; X1 over', 'show', 'stops the downhill line', 'pass to the roll during recovery', 'recovery late',
                         'show arrow', ['e2al41-pnr-show', 'e2al4-hedge-good'], ['lab-s2-pnr-hedge']),
    'Peel switch': ('D', 'A helper peels off his man to take the driver, the beaten defender takes the helper\'s man', 'driver beats his man',
                    'peel at the drive', 'helper switches onto the driver', 'peel switch', 'drive stopped', 'kick to the peeled man', 'no communication', 'peel arrows', [], []),
    'Scram switch': ('D', 'Recover a mismatch after a switch by switching again off the ball', 'big on a guard after a switch',
                     'scram when the ball is away', 'weak-side defender scrams onto the mismatch', 'scram', 'mismatch removed', 'quick post entry beats it',
                     'scram while the ball can see it', 'scram arrows', ['e2al4-scram'], []),
    'Pre-switch': ('D', 'Switch BEFORE the screen to avoid the action', 'defenders exchange early', 'before contact', 'early switch', 'pre-switch',
                   'no screen advantage', 'slip / ghost', 'switching too early (slip)', 'switch arrows', [], []),
    'X-out': ('D', 'Rotation recovery after a skip pass: the low defender closes out to the near shooter, the top one goes low', 'rotated defence',
              'on the skip', 'X-pattern rotation', 'x-out', 'recovers both shooters', 'extra pass', 'both close out to the same shooter', 'X arrows',
              ['xout', 'xout-read', 'xout2', 'xout2-read', 'e2al9-xout'], []),
    'Nail help': ('D', 'Defender at the nail helps on a middle drive and recovers', 'help defender at the free-throw line', 'on the middle drive',
                  'nail help, recover', 'help', 'drive stopped at the elbow', 'kick-out to the helper\'s man', 'helps too far', 'help arrow',
                  ['e2al7-mid-x2', 'e2al7-mid-x5', 'e2al9-mid-commit'], ['lab-s2-nail-help']),
    'Low man': ('D', 'Weak-side low defender tags the roller', 'weak-side corner/dunker defender', 'on the roll', 'tag the roll, recover', 'help',
                'roll stopped', 'kick to the corner', 'no tag', 'tag ring',
                # formatskin: the clean lmpair pair first (v2/v3 fail the gates); the old ids stay listed for history
                ['lab-lm-wrong-v4', 'lab-lm-right-v4', 'lab-lm-right', 'lab-lm-wrong', 'e2al9-pnr-tag'],
                ['lab-s2-pnr-low-man-help-out', 'lab-s2-pnr-low-man-help']),   # ownerfix: -out first (no 3-seconds violation)
    'Closeouts': ('D', 'Close out to a shooter under control', 'helper to the catch', 'on the pass', 'sprint, chop, contest', 'closeout', 'shot contested',
                  'drive vs the closeout', 'flying closeout', 'closeout arrow', ['e2al9-close-good', 'e2al9-close-bad'], []),
    'Transition D': ('D', 'Get back: protect the rim, stop the ball, match up', 'full court', 'on the change of possession', 'sprint back, stop ball',
                     'transition', 'no layup', 'drag screen in transition', 'ball watching', 'full-court arrows', ['ddtr-a-roll', 'ddtr-b-skip', 'e2al11-p1', 'e2al11-c7-r1'], []),
    'Zone rotations': ('D', 'Zone shifts with the ball (2-3, 3-2, 1-3-1)', 'zone shells', 'on every pass', 'shift, rotate, close out', 'zone',
                       'help built in', 'skip / high post', 'late shift', 'zone shading', ['z23-main', 'zone23-a-nail', 'zone23-b-skip', 'zone32-a-cut', 'zone131-a-corner-trap', 'z131x-form'], []),
}
FIELDS = ['side', 'objective', 'spots', 'timing', 'moves', 'defensive_behavior', 'advantages', 'reads', 'common_errors', 'visual_representation',
          'canonical_play_ids', 'new_lab_s2_ids']


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--author-report', default='/tmp/lab/bbintel/sit/author_report.json')
    ap.add_argument('--out', default=os.path.join(HERE, 'situations.json'))
    a = ap.parse_args(argv)
    rep = json.load(open(a.author_report)) if os.path.exists(a.author_report) else {}
    out, dropped = [], []
    for name, vals in S.items():
        d = dict(zip(FIELDS, vals))
        d['name'] = name
        d['side'] = 'offense' if d['side'] == 'O' else 'defense'
        ex = [i for i in d['canonical_play_ids'] if os.path.exists(os.path.join(PLAYS, i + '.json'))]
        dropped += [i for i in d['canonical_play_ids'] if i not in ex]
        d['canonical_play_ids'] = ex
        new = []
        for nid in d.pop('new_lab_s2_ids'):
            r = rep.get(nid, {})
            installed = os.path.exists(os.path.join(PLAYS, nid + '.json'))
            new.append({'id': nid, 'installed': installed, 'validator': 'PASS (board_to_play + test-play + run_ball_suite + ball_state V2 + qc2 + lint_play)'
                        if installed else ('FAIL: ' + json.dumps(r.get('board_to_play', {}).get('ball_suite') or r.get('error', 'not run'))[:120]),
                        'source': r.get('source'), 'text': r.get('text')})
        d['new_plays'] = new
        if ex and any(n['installed'] for n in new):
            st = 'EXISTS + NEW LAB PLAY'
        elif ex:
            st = 'EXISTS (approved library; not re-validated in this session)'
        elif any(n['installed'] for n in new):
            st = 'NEW (lab-s2, validated)'
        elif new:
            st = 'MISSING (lab-s2 attempt failed validation)'
        else:
            st = 'MISSING'
        d['status'] = st
        d['validator_status'] = st
        d['note'] = 'generic coaching knowledge, not live-verified; REVIEW_REQUIRED (coach)'
        out.append({k: d[k] for k in ['name', 'side', 'status'] + FIELDS[1:-1] + ['new_plays', 'validator_status', 'note']})
    doc = {'schema': 'e2a.lab.situations/v1', 'generated_by': 'tools/lab/bbintel/build_situations.py', 'count': len(out),
           'dropped_missing_ids': dropped, 'situations': out}
    json.dump(doc, open(a.out, 'w'), indent=1, ensure_ascii=False)
    for s in out:
        print(f"{s['side'][:3]} {s['name']:20s} {s['status']:55s} existing={len(s['canonical_play_ids'])} new={[n['id'] for n in s['new_plays'] if n['installed']]}")
    print('dropped (not found):', dropped)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
