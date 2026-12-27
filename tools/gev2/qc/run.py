#!/usr/bin/env python3
"""E2A Graphics Engine V2: one command for the whole quality control of a shot or an edit.

  python3 tools/gev2/qc/run.py --spec <spec.json | edit.json> [--video x.mp4] [--out dir] [--only camera,graphics] [--all]
  python3 tools/gev2/qc/run.py --final --spec edit.json --video film.mp4 --out dir        the last gate of a finished film: every judge, side by side

bodies    feet that slide, sink or float, joint limits, jumps, bodies through each other
ball      physics, hands, travel, dribble (tools/gev2/ball/validate.py)
tactics   movement, legal screens, spacing, events that are true (tools/gev2/tactics)
basketball  the game: possession, ball carried, lines of the court, foot on the three-point line, impossible passes, helpers and close-outs, rings that shake
camera    essential players, ball, references, cuts, movement (src/gev2/cam/check.ts)
graphics  two overlays at most, reading time, safe area, words on each other, red only for an error
picture   needs --video: black, blank, repeated frames, flashes, flicker, clipped, crushed, ball contrast, size on a phone
--final adds: the rules between two shots, a ball that a body hides (camera), strobing (flash.py) and sound: loudness, true peak, holes, length (sound), and the way of the ball over every cut (continuity), and pictures that do not belong to the film (odd)

How to read it: FAIL = a fault that was measured. WARN = a person has to look at that second: basketball allows more than a judge knows, nothing is corrected by itself.

Writes <out>/qc.json, <out>/qc.md and <out>/qc.jpg (the moments of the findings) and prints the table. Exit code 1 when something FAILs, 2 when a judge could not run.
A PASS is NOT an approval for publishing: people look at the picture and the owner decides."""
import argparse
import json
import multiprocessing
import os
import sys
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evidence  # noqa: E402
import judge_basketball21  # noqa: E402
import judge_bodies  # noqa: E402
import judge_camera  # noqa: E402
import judge_continuity  # noqa: E402
import judge_game  # noqa: E402
import judge_graphics  # noqa: E402
import judge_picture  # noqa: E402
import judge_sound  # noqa: E402
import odd_frames  # noqa: E402
from piece import Piece, find  # noqa: E402

NOTE = 'A PASS here is NOT an approval for publishing. It only says that no judge found a fault it knows; people look at the picture and the owner decides.'
JUDGES = {'bodies': judge_bodies.judge, 'ball': judge_game.ball, 'tactics': judge_game.tactics, 'basketball': judge_basketball21.judge, 'camera': judge_camera.judge, 'graphics': judge_graphics.judge}
ORDER = {'FAIL': 0, 'WARN': 1, 'INFO': 2}


def verdict(F):
    L = {f['level'] for f in F}
    return 'FAIL' if 'FAIL' in L else 'WARN' if 'WARN' in L else 'PASS'


def strobe(piece, video):
    """large brightness changes of the whole screen (flash.py)"""
    import flash
    y, fps = flash.blocks(video)
    ch = flash.changes(y)
    k, at = flash.worst(ch, fps)
    return ([find('flash', 'FAIL', 'strobe', f'{k} large brightness changes of the whole screen in one second, at most 3', t=at / fps, value=k)] if k > 3 else []), {'changes': len(ch), 'most_in_one_second': k}


def hands(spec):
    """the way of the ball through the whole edit, over every cut (judge_continuity.py)"""
    e = json.load(open(spec))
    F = judge_continuity.judge(e, os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')) if 'shots' in e else []
    return [find('continuity', f['level'], f['code'], f['text'], t=f['t']) for f in F], {'shots': len(e.get('shots', []))}


def odd(piece, video):
    """pictures that do not belong to the film (odd_frames.py)"""
    fps, bad = piece['timeline']['fps'], odd_frames.odd(dict(odd_frames.pictures(video)))
    return [find('odd', 'FAIL', 'odd-frame', f'picture {n} does not belong here: white, black or from another place', t=n / fps) for n in bad], {'odd': len(bad)}


def one(name, j, p):
    """(findings, what it measured, seconds, did it break)"""
    t = time.time()
    try:
        return *j(p), round(time.time() - t, 2), False
    except Exception as e:                                        # a judge that breaks is not a PASS
        return [find(name, 'WARN', 'not judged', f'{type(e).__name__}: {str(e)[:300]}')], {'trace': traceback.format_exc()[-1500:]}, round(time.time() - t, 2), True


def side_by_side(J, p, n=3):
    """the judges in n processes at a time; the camera geometry is read once, before they part"""
    ctx, out, wait, on = multiprocessing.get_context('fork'), {}, sorted(J, key=lambda k: k not in ('picture', 'bodies', 'ball')), {}
    p.geo
    while wait or on:
        while wait and len(on) < n:
            k = wait.pop(0)
            a, b = ctx.Pipe(False)
            q = ctx.Process(target=lambda k=k, b=b: b.send(one(k, J[k], p)))
            q.start()
            b.close()
            on[k] = (q, a)
        for k, (q, a) in list(on.items()):
            if a.poll(0.05):
                try:
                    out[k] = a.recv()
                except EOFError:
                    out[k] = [find(k, 'WARN', 'not judged', 'the judge stopped')], {}, 0.0, True
                q.join()
                del on[k]
    return {k: out[k] for k in J}


def run(spec, video=None, only=None, piece=None, final=False):
    p, F, info, secs, broken = piece or Piece(spec), [], {}, {}, []
    J = dict(JUDGES)
    if video:
        J['picture'] = lambda q: judge_picture.judge(q, video)
    if final:
        os.environ.update(GEV2_CONTINUITY='1', GEV2_FINAL='1')
        J.update(flash=lambda q: strobe(q, video), sound=lambda q: judge_sound.judge(q, video), continuity=lambda q: hands(spec), odd=lambda q: odd(q, video))
    J = {k: j for k, j in J.items() if not only or k in only}
    R = side_by_side(J, p) if final else {k: one(k, j, p) for k, j in J.items()}
    for name, (f, info[name], secs[name], bad) in R.items():
        F += f
        broken += [name] * bad
    F.sort(key=lambda f: (ORDER[f['level']], f.get('t', 1e9), f['cat']))
    return {'schema': 'e2a.gev2.qc/v1', 'note': NOTE, 'spec': os.path.abspath(spec), 'video': video and os.path.abspath(video), 'seconds': round(p.seconds, 3), 'shots': len(p.shots), 'plays': sorted({s.id for s in p.shots}),
            'verdict': verdict(F), 'judges': {k: {'verdict': verdict([f for f in F if f['cat'] == k]), **{lv: sum(f['cat'] == k and f['level'] == lv for f in F) for lv in ORDER}, 'seconds': secs[k]} for k in secs},
            'not_run': [k for k in ('bodies', 'ball', 'tactics', 'basketball', 'camera', 'graphics', 'picture') if k not in secs], 'broken': broken, 'findings': F, 'measured': info}


def table(r, most=30):
    """short Markdown"""
    cell = lambda s: str(s).replace('|', '/').replace('\n', ' ')              # noqa: E731
    L = [f"# QC {os.path.basename(r['spec'])}: {r['verdict']}", '', f"{r['shots']} shot{'s' if r['shots'] != 1 else ''}, {r['seconds']:.1f} s, {', '.join(r['plays'])}" + (f", video {os.path.basename(r['video'])}" if r['video'] else ''), '',
         f"> {r['note']}", '', '| judge | verdict | FAIL | WARN |', '|---|---|---|---|']
    L += [f"| {k} | {v['verdict']} | {v['FAIL']} | {v['WARN']} |" for k, v in r['judges'].items()]
    L += [f'| {k} | not run | | |' for k in r['not_run']]
    F = [f for f in r['findings'] if f['level'] != 'INFO']
    if F:
        L += ['', '| | time | shot | play | judge | what | reason |', '|---|---|---|---|---|---|---|']
        L += [f"| {f['level']} | {'%.2f s' % f['t'] if 't' in f else ''} | {f.get('shot', '')} | {'%.2f' % f['play_t'] if 'play_t' in f else ''} | {f['cat']} | {f['code']} | {cell(f['text'])} |" for f in F[:most]]
        if len(F) > most:
            L += ['', f'{len(F) - most} more in qc.json']
    return '\n'.join(L) + '\n'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--spec', required=True)
    ap.add_argument('--video')
    ap.add_argument('--out', help='folder for qc.json and qc.md')
    ap.add_argument('--only', help='judges, separated by commas')
    ap.add_argument('--all', action='store_true', help='print every finding')
    ap.add_argument('--final', action='store_true', help='last gate of a finished film: every judge, side by side (needs --video)')
    a = ap.parse_args()
    if a.final and not a.video:
        ap.error('--final needs --video')
    p = Piece(a.spec)
    r = run(a.spec, a.video, a.only.split(',') if a.only else None, p, a.final)
    md = table(r, 10 ** 6 if a.all else 30)
    if a.out:
        os.makedirs(a.out, exist_ok=True)
        json.dump(r, open(os.path.join(a.out, 'qc.json'), 'w'), indent=1)
        open(os.path.join(a.out, 'qc.md'), 'w').write(table(r, 10 ** 6))
        try:
            evidence.sheet(p, r['findings'], os.path.join(a.out, 'qc.jpg'), a.video)
        except Exception as e:                                    # the pictures are a help, the verdict stands without them
            print(f'no qc.jpg: {type(e).__name__}: {str(e)[:200]}')
    print(md)
    print(f"{r['verdict']}. {NOTE}")
    sys.exit(1 if r['verdict'] == 'FAIL' else 2 if r['broken'] else 0)


if __name__ == '__main__':
    main()
