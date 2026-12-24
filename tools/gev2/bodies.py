#!/usr/bin/env python3
"""E2A Graphics Engine V2: from a play to the final bodies and ball, in one command.

  python3 tools/gev2/bodies.py gev2-spain gev2-hammer            ids of template/tactical/plays (or paths of play files)
  python3 tools/gev2/bodies.py --all                             the ten GEV2 scenarios and the five plays of the benchmark (the lab play of the ball: ball/lab.py play)
  options: --out DIR (default $GEV2_ANIM or /tmp/gev2/anim)  --jobs 3  --keep-v33 (reuse an existing V3.3 bake)

play JSON -> V3.3 bake (whole-body shots and layups, hand intentions) -> M2 bodies (captured motion, planted feet) -> physical ball
fitted to the hands -> one-hand shot with a guide hand -> life in wrists, fingers and shoulders -> hands and shoes out of other bodies -> hand shapes -> hands out of the own clothes
-> cloth that swings (last: Anim.save drops its key) -> judges. Writes <id>.v33.anim.json, <id>.m2.anim.json, <id>.anim.json (final, the one to render) and
<id>.bodies.json (figures of the slide detector and the ball validator for all three stages, basketball judge of the final one). Exit code
1 = a stage failed or the final file has ball errors. The judges find errors, they do not approve a video.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
SCENARIOS = ['gev2-spain', 'gev2-hammer', 'gev2-zone23', 'gev2-iso', 'gev2-rotation', 'gev2-spain-dunk', 'gev2-under', 'gev2-spain-dunk-b', 'gev2-rotation-b', 'gev2-iso-b']
CLASSIC = ['spain-a-roll-ss', 'hammer-a-skip-ss', 'zo-main', 'e2al9-iso', 'lab-lm-right-v4']
BAKE = 'scripts/gev2-bake-v33.mts'


def run(cmd, cwd=REPO, ok=(0,)):
    more = mode(os.path.join(cwd, cmd[cmd.index(BAKE) + 1])) if BAKE in cmd else []
    p = subprocess.run(cmd + more, cwd=cwd, capture_output=True, text=True)
    if more and p.returncode:                               # a play that the compiled mode refuses (pfh-keep): the mode of its own
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if p.returncode not in ok:
        raise RuntimeError('%s\n%s' % (' '.join(cmd), (p.stdout + p.stderr)[-1500:]))
    return p


def judge(anim, play, tmp):
    """Figures of both detectors for one animation file."""
    out = {}
    s, v = tmp + '.slide.json', tmp + '.ball.json'
    run([sys.executable, 'tools/gev2/motion/slide.py', '--json', s, anim], ok=(0, 1))
    run([sys.executable, 'tools/gev2/ball/validate.py', anim, '--play', play, '--json', v], ok=(0, 1))
    with open(s) as f:
        out['slide'] = json.load(f)
    with open(v) as f:
        out['ball'] = json.load(f)
    os.remove(s)
    os.remove(v)
    return out


def mode(play):
    """older plays do not say which V3.3 they want; every measurement of MOTION_V2.md and BALL_V2.md was made with the compiled one"""
    with open(play) as f:
        return [] if json.load(f).get('v33') else ['--set', 'v33=compile']


def one(ref, a):
    play = ref if ref.endswith('.json') else os.path.join(PLAYS, ref + '.json')
    pid = os.path.basename(play)[:-5]
    o = lambda ext: os.path.join(a.out, pid + ext)      # noqa: E731
    t0 = time.time()
    rep = {'play': pid, 'seconds': {}}
    try:
        if pid.startswith('gev2-lineup'):                   # nobody plays: motion/lineup.py stands them up
            run([sys.executable, 'tools/gev2/motion/lineup.py', '--formation', pid[12:] or 'row', '--out', a.out])
            run([sys.executable, 'tools/gev2/motion/clearance.py', o('.anim.json'), o('.anim.json')])
            run([sys.executable, 'tools/gev2/motion/cloth.py', o('.anim.json'), o('.anim.json')])
            rep['seconds']['m2'] = round(time.time() - t0, 1)
            rep['final'] = judge(o('.anim.json'), play, o('.final.tmp'))
            with open(o('.bodies.json'), 'w') as f:
                json.dump(rep, f, indent=1)
            return rep
        if not (a.keep_v33 and os.path.exists(o('.v33.anim.json'))):
            run(['node', '--experimental-strip-types', '--no-warnings', '--import', '../tools/lab/ball/json_hook.mjs', 'scripts/gev2-bake-v33.mts',
                 os.path.relpath(play, os.path.join(REPO, 'template')), o('.v33.anim.json'), '60'] + ([] if pid in CLASSIC else ['--outside-hand']), cwd=os.path.join(REPO, 'template'))
        rep['seconds']['v33'] = round(time.time() - t0, 1)
        t = time.time()
        run([sys.executable, 'tools/gev2/motion/compile.py', '--play', play, '--base', o('.v33.anim.json'), '--out', o('.m2.anim.json'),
             '--report', o('.m2.report.json')])
        rep['seconds']['m2'] = round(time.time() - t, 1)
        t = time.time()
        run([sys.executable, 'tools/gev2/ball/refit.py', '--play', play, '--anim', o('.m2.anim.json'), '--out', o('.anim.json'),
             '--report', o('.ball.report.json')])
        with open(play) as f:
            if any(e.get('dunk') and e.get('hands') == 2 for e in json.load(f)['ball']):      # a two-hand dunk replaces the solved layup
                run([sys.executable, 'tools/gev2/motion/dunk.py', '--play', play, '--anim', o('.anim.json'), '--report', o('.dunk.report.json')])
        run([sys.executable, 'tools/gev2/motion/shotform.py', '--play', play, '--anim', o('.anim.json'), '--report', o('.shot.report.json')])      # one shooting hand, a guide hand
        run([sys.executable, 'tools/gev2/motion/life.py', '--play', play, '--anim', o('.anim.json')])
        run([sys.executable, 'tools/gev2/motion/contacts.py', '--play', play, '--anim', o('.anim.json'), '--report', o('.contacts.report.json')])
        run([sys.executable, 'tools/gev2/motion/handpose.py', '--play', play, '--anim', o('.anim.json')])
        run([sys.executable, 'tools/gev2/motion/clearance.py', o('.anim.json'), o('.anim.json')])
        if os.environ.get('GEV2_LEGROOM', '1') != '0' and os.environ.get('GEV2_PLANT', '1') != '0':      # V3 round 2: legs of two men out of each other (knees swing about the hip-ankle line)
            run([sys.executable, 'tools/gev2/motion/legroom.py', o('.anim.json'), o('.anim.json')])
        if os.environ.get('GEV2_ARMSWING', '0') == '1':      # V3 round 3 OPTION (off by default: the 360 px pairs test did not show it): arms swing against the legs in runs, free arm of a dribbler, head level (motion/armswing.py)
            run([sys.executable, 'tools/gev2/motion/armswing.py', o('.anim.json'), o('.anim.json'), '--play', play])
        if os.environ.get('GEV2_PIN_LAST', '1') != '0' and os.environ.get('GEV2_PLANT', '1') != '0':   # V3 round 2: the pin again after dunk/contacts (no air repair)
            run([sys.executable, 'tools/gev2/motion/plant.py', o('.anim.json'), o('.anim.json'), '--no-air'])
        run([sys.executable, 'tools/gev2/motion/cloth.py', o('.anim.json'), o('.anim.json')])
        rep['seconds']['ball'] = round(time.time() - t, 1)
        t = time.time()
        for stage, ext in (('v33', '.v33.anim.json'), ('m2', '.m2.anim.json'), ('final', '.anim.json')):
            rep[stage] = judge(o(ext), play, o('.' + stage + '.tmp'))
        run([sys.executable, 'tools/gev2/motion/behaviour.py', o('.anim.json'), '--play', play, '--json', o('.beh.tmp')])
        with open(o('.beh.tmp')) as f:
            rep['final']['behaviour'] = json.load(f)[0]
        os.remove(o('.beh.tmp'))
        rep['seconds']['judges'] = round(time.time() - t, 1)
    except RuntimeError as e:
        rep['failed'] = str(e)
    with open(o('.bodies.json'), 'w') as f:
        json.dump(rep, f, indent=1)
    return rep


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('plays', nargs='*')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--out', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--keep-v33', action='store_true')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    refs = a.plays or (SCENARIOS + CLASSIC if a.all else [])
    if not refs:
        ap.error('no plays')
    bad = 0
    with ThreadPoolExecutor(a.jobs) as ex:
        for r in ex.map(lambda x: one(x, a), refs):
            bad += summary(r)
    sys.exit(1 if bad else 0)


def summary(r):
    if 'failed' in r:
        print('%-20s FAILED %s' % (r['play'], r['failed']))
        return 1
    print('%-20s %s' % (r['play'], json.dumps(r['seconds'])))
    err = 0
    if 'v33' not in r:
        t = r['final']['slide'][0]['total']
        err = r['final']['ball']['errors']
        print('   line-up  ball errors %d; slides over 2 cm %d; joint limits and arm in trunk %d; frozen %.1f of %.0f player-seconds' % (err, t['slides2'], t['limit_frames'] + t['arm_trunk'], t['frozen_s'], t['still_s']))
        return 1 if err else 0
    for st in ('v33', 'm2', 'final'):
        b = r[st]['ball']
        n = b.get('errors', b.get('n_errors'))
        n = len(n) if isinstance(n, list) else n
        print('   %-6s ball errors %s' % (st, n))
        err = n
    b = r['final']['behaviour']
    c = b['contests']
    print('   basketball  %s; handler hips %s of standing; %d screens; %d frames of overlapping bodies' % (
        '%d contests, lowest hand %+.2f m over the shoulder, closest body %.2f m' % (len(c), min(x['hand'] for x in c), min(x['gap'] for x in c)) if c else 'no defender within 2 m of a shot',
        '/'.join('%.2f' % s['hip'] for s in b['stance']) or '-', len(b['screens']), b['overlap_frames']))
    for s in b['screens']:
        if 'trunk_gap' in s:
            print('   screen      %s on %s: trunk gap at the contact %+.1f cm, trunks touch %.2f s, bodies %.2f s' % (s['who'], s['on'], 100 * s['trunk_gap'], s['touch_s'], s['body_s']))
    return 1 if err else 0


if __name__ == '__main__':
    main()
