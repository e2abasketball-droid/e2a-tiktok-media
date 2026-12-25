#!/usr/bin/env python3
"""E2A Learn 16:9 -> Graphics Engine bridge. One Learn episode (the props JSON that `_gen-<id>.py` writes for the E2ALearn composition)
becomes one gev2 edit (docs/graphics-engine-v2/EDIT.md, format `learn`, 1920x1080) with the same plays, the same time maps, the same cameras,
the same telestration (floor painter `learnOv3`) and the same 2D Learn graphics (layer `learn`). Nothing in the episode is converted by hand.

    python3 tools/gev2/learn/bridge.py <props.json> --out <dir> [--mix mix.wav] [--frames N] [--shots 03-bad,03-good] [--span 94-130]
                                       [--style tacticalV21] [--jobs 2] [--no-bodies] [--px 1]

Writes <dir>/plays/<play id>.json (the plays of the props, untouched), <dir>/anim/<id>.anim.json (tools/gev2/bodies.py, skipped when
the anim is newer than its play), <dir>/edit.json (the whole piece, or only the chosen shots), <dir>/bridge.md (what was mapped, what was
skipped) and <dir>/run.sh (bundle, export, mux of the ORIGINAL mix: the voice and music are never touched or regenerated).

Timing: shot i starts on frame round(at_i * fps) of the episode, exactly as in E2ALearn, so the 2D graphics, the captions and the mix stay
frame-locked to the old master. `--frames` = length of the piece in frames (default: the mix length, else the end of the last time map).
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OV3_TS = os.path.join(REPO, 'template', 'src', 'gev2', 'learn', 'ov3.ts')


def supported():
    src = open(OV3_TS).read()
    m = re.search(r'SUPPORTED = \[(.*?)\];', src, re.S)
    return set(re.findall(r"'([A-Za-z0-9]+)'", m.group(1)))


def mix_seconds(path):
    try:
        with wave.open(path) as w:
            return w.getnframes() / w.getframerate()
    except Exception:
        out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout
        return float(out.strip())


def lite(play):
    """what the 2D diagrams of the Learn layer read (tracks + ball events)"""
    return {'duration': play['duration'], 'tracks': play['tracks'], 'ball': play.get('ball', [])}


def full_court(play):
    return bool(play.get('farBasket')) or play.get('court') == 'full' or any(p[2] > 15.6 for tr in play['tracks'].values() for p in tr)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('props')
    ap.add_argument('--out', required=True)
    ap.add_argument('--mix', help='final mix of the current master (wav/flac/m4a): muxed unchanged')
    ap.add_argument('--frames', type=int, help='length of the piece in frames')
    ap.add_argument('--shots', help='comma list of shot ids (test pieces); time of the piece starts at the first chosen shot')
    ap.add_argument('--span', help='t0-t1 seconds of the episode: the shots that overlap it (test pieces)')
    ap.add_argument('--style', default='tacticalV21', help='gev2 style of every shot (styles.ts): tacticalV21 explains, socialV21 for hooks')
    ap.add_argument('--overrides', default='{}', help='JSON merged into every shot (e.g. {"focus": false})')
    ap.add_argument('--jobs', type=int, default=2)
    ap.add_argument('--no-bodies', action='store_true', help='only write the edit (bodies already in --anim)')
    ap.add_argument('--anim', help='folder of the baked bodies (default <out>/anim)')
    ap.add_argument('--kits', default='whiteGold,navy', help='attack,defence kits (kits.ts). Default = the current Learn masters (V7 iq kits): attack white with gold trim, defence navy. Render only: no re-bake')
    ap.add_argument('--no-pivot-lock', action='store_true', help='bake without PIVOT LOCK (default on for Learn)')
    ap.add_argument('--px', type=float, default=1.0)
    a = ap.parse_args()

    P = json.load(open(a.props))
    ep, learn = P['episode'], P.get('learn', [])
    fps = int(ep.get('fps', 30))
    plays = ep['plays']                                   # key used by the shots -> play JSON
    shots = ep['shots']
    out = os.path.abspath(a.out)
    anim_dir = os.path.abspath(a.anim or os.path.join(out, 'anim'))
    os.makedirs(os.path.join(out, 'plays'), exist_ok=True)
    os.makedirs(anim_dir, exist_ok=True)

    # ---- which shots
    sel = list(range(len(shots)))
    if a.shots:
        want = a.shots.split(',')
        sel = [i for i, s in enumerate(shots) if s['id'] in want]
    if a.span:
        t0, t1 = (float(x) for x in a.span.split('-'))
        sel = [i for i in sel if shots[i]['at'] < t1 and (shots[i + 1]['at'] if i + 1 < len(shots) else 1e9) > t0]
    if not sel:
        sys.exit('bridge: no shot chosen')

    # ---- length and frame-exact slots (as E2ALearn: shot i starts on round(at * fps))
    start = [round(s['at'] * fps) for s in shots]
    if a.frames:
        total = a.frames
    elif a.mix:
        total = round(mix_seconds(a.mix) * fps)
    else:
        total = round((shots[-1]['at'] + shots[-1]['remap'][-1][0]) * fps)
    ends = start[1:] + [total]

    # ---- plays and bodies
    used = sorted({shots[i]['play'] for i in sel})
    pid = {}
    todo = []
    for k in used:
        pl = plays[k]
        pid[k] = pl['id']
        f = os.path.join(out, 'plays', pl['id'] + '.json')
        blob = json.dumps(pl, sort_keys=True)
        if not os.path.exists(f) or open(f).read() != blob:
            open(f, 'w').write(blob)
        an = os.path.join(anim_dir, pl['id'] + '.anim.json')
        if not os.path.exists(an) or os.path.getmtime(an) < os.path.getmtime(f):
            todo.append(f)
    if todo and not a.no_bodies:
        print('bridge: bodies for %d plays (about 35 s each on 4 cores)' % len(todo), flush=True)
        env = dict(os.environ, OMP_NUM_THREADS='1')
        if not a.no_pivot_lock: env['GEV2_PIVOT_LOCK'] = '1'   # 009/002 PIVOT LOCK (MOTION_V2.md 6b): standing holders keep the pivot foot
        r = subprocess.run([sys.executable, os.path.join(REPO, 'tools', 'gev2', 'bodies.py'), *todo, '--out', anim_dir, '--jobs', str(a.jobs)], cwd=REPO, env=env)
        if r.returncode not in (0, 1):
            sys.exit('bridge: bodies.py failed (%d)' % r.returncode)
    missing = [pid[k] for k in used if not os.path.exists(os.path.join(anim_dir, pid[k] + '.anim.json'))]
    if missing:
        sys.exit('bridge: no bodies for %s' % ', '.join(missing))

    # ---- shots
    ok = supported()
    skipped, screen_skipped, counted = {}, {}, {}
    over = json.loads(a.overrides)
    eshots = []
    pins = []
    freezes = []
    for i in sel:
        s = shots[i]
        pl = plays[s['play']]
        dur = (ends[i] - start[i]) / fps
        floor_items = []
        for o in s.get('ov3', []):
            counted[o['type']] = counted.get(o['type'], 0) + 1
            if o['type'] == 'pin' and o.get('player') and o.get('text'):   # same label as shot.screen pin
                pins.append((len(eshots), start[i] / fps + o.get('from', 0), start[i] / fps + min(o.get('to', dur), dur), o))
                continue
            if o['type'] not in ok:
                skipped[o['type']] = skipped.get(o['type'], 0) + 1
                continue
            floor_items.append(o)
        floor = [{'painter': 'learnOv3', 'args': {'items': floor_items}, 'clip': [-1, dur + 1], 'in': 0, 'out': 0}] if floor_items else []
        for it in s.get('screen', []) or []:
            if it.get('type') == 'pin':
                pins.append((len(eshots), start[i] / fps + it.get('from', 0), start[i] / fps + min(it.get('to', dur), dur), it))
            elif it.get('type') == 'freeze':   # E2AL-059: freeze stamp = Learn 2D item (the motion freeze itself is in remap)
                freezes.append({'type': 'freeze', 'from': round(start[i] / fps + it.get('from', 0), 4),
                                'to': round(start[i] / fps + min(it.get('to', dur), dur), 4), 'label': it.get('label', 'FREEZE'),
                                **{k: it[k] for k in ('tone', 'labelTop') if k in it}})   # 038: V2 navy plate
            else:
                screen_skipped[it.get('type', '?')] = screen_skipped.get(it.get('type', '?'), 0) + 1
        spec = {'anim': 'gev2/anim/%s.anim.json' % pl['id'], 'play': pl, 'style': a.style, 'duration': round(dur, 6),
                'time': s['remap'], 'camera': s['camera'], 'floor': floor, 'learnShot': s['id'],
                # Learn re-explains the same play from other cameras on purpose (approved lesson): say so for the replay rule of the lint
                'again': 'learn: same play re-explained (approved lesson)'}
        # Learn cameras stand on a sideline: the lettering of the near sideline apron would stand on its head (010, Court.tsx wordSides)
        spec['overrides'] = {'court': {'wordSides': False}, 'kits': dict(zip(('O', 'X'), a.kits.split(',')))}
        if full_court(pl):
            spec['overrides']['arena'] = {'farBasket': True}
        if over:
            spec.update({k: v for k, v in over.items() if k != 'overrides'})
            if 'overrides' in over:
                spec['overrides'] = {**spec.get('overrides', {}), **over['overrides']}
        eshots.append(spec)

    # ---- the piece starts at the first chosen shot: Learn items and the mix are moved by the same offset
    off = start[sel[0]] / fps
    end_t = ends[sel[-1]] / fps
    items = []
    for it in learn + freezes:
        if it['to'] <= off or it['from'] >= end_t:
            continue
        x = json.loads(json.dumps(it))
        x['from'] = round(x['from'] - off, 4)
        x['to'] = round(x['to'] - off, 4)
        for key in ('items', 'cols', 'rows'):
            v = x.get(key)
            for y in (v if isinstance(v, list) else []):            # E2AL-004 diagram: cols is a number
                if isinstance(y, dict) and 'at' in y:
                    y['at'] = round(y['at'] - off, 4)
        if 'marks' in x:
            x['marks'] = [round(m - off, 4) for m in x['marks']]
        if 'end' in x:
            x['end'] = round(x['end'] - off, 4)
        if 'gone' in x:
            x['gone'] = round(x['gone'] - off, 4)
        items.append(x)
    diagram_plays = {k: lite(v) for k, v in plays.items()} if any(it['type'] == 'diagram' for it in items) else {}
    edit = {'format': 'learn', 'fps': fps, 'tier': 'PRODUCTION', 'shots': eshots,
            'layers': [{'type': 'learnPins', 'shot': k, 't0': round(min(q[1] for q in g) - off, 4), 't1': round(max(q[2] for q in g) - off, 4),
                        'args': {'items': [dict({x: it[x] for x in ('player', 'text', 'tone', 'size', 'dy', 'z') if x in it}, t0=round(a0 - off, 4), t1=round(a1 - off, 4)) for _, a0, a1, it in g]}}
                       for k, g in ((k, [q for q in pins if q[0] == k]) for k in sorted({q[0] for q in pins}))] +
                      [{'type': 'learn', 't0': 0, 't1': round(end_t - off, 6), 'args': {'items': items, 'plays': diagram_plays}}],
            'learn': {'source': os.path.relpath(os.path.abspath(a.props), REPO) if os.path.abspath(a.props).startswith(REPO) else os.path.abspath(a.props),
                      'id': ep.get('id'), 'offset': off, 'frames': ends[sel[-1]] - start[sel[0]], 'firstFrame': start[sel[0]]}}
    if a.px != 1:
        edit['px'] = a.px
    ej = os.path.join(out, 'edit.json')
    json.dump(edit, open(ej, 'w'))

    # ---- report and run script
    sha = hashlib.sha256(open(a.props, 'rb').read()).hexdigest()[:12]
    rep = ['# Learn bridge: %s' % ep.get('id'), '', 'props `%s` (sha256 %s), %d of %d shots, frames %d-%d (%d), offset %.3f s, style `%s`'
           % (a.props, sha, len(sel), len(shots), start[sel[0]], ends[sel[-1]] - 1, ends[sel[-1]] - start[sel[0]], off, a.style), '',
           '| ov3 type | items | mapped |', '|---|---|---|']
    rep += ['| %s | %d | %s |' % (k, n, 'no (skipped)' if k in skipped else 'yes') for k, n in sorted(counted.items(), key=lambda kv: -kv[1])]
    rep += ['', 'Learn 2D items: %d (layer `learn`, same components as E2ALearn).' % len(items)]
    if screen_skipped:
        rep += ['', 'shot.screen items NOT mapped yet: ' + ', '.join('%s %d' % kv for kv in screen_skipped.items())]
    if skipped:
        rep += ['', 'ov3 types NOT mapped (add a `case` in template/src/gev2/learn/ov3.ts and its name in SUPPORTED): ' + ', '.join(sorted(skipped))]
    fc = [pid[k] for k in used if full_court(plays[k])]
    if fc:
        rep += ['', 'full court plays (arena farBasket on): ' + ', '.join(fc) + '. The floor canvas covers the whole court (floorLayer setFloorWindow, from 011).']
    open(os.path.join(out, 'bridge.md'), 'w').write('\n'.join(rep) + '\n')

    mix = os.path.abspath(a.mix) if a.mix else ''
    run = f'''#!/bin/bash
# generated by tools/gev2/learn/bridge.py: bundle -> export (silent 1920x1080) -> mux of the original mix (cut to the same span)
set -e
cd "{REPO}/template"
export OMP_NUM_THREADS=1
export NODE_OPTIONS="${{NODE_OPTIONS:---max-old-space-size=10240}}"   # 007: a whole Learn edit is MBs of JSON
B="{out}/bundle"
[ -d "$B" ] || GEV2_ATHLETES=/none GEV2_SEQ=/none GEV2_ANIM="{anim_dir}" scripts/gev2-bundle.sh "$B"
node scripts/gev2-export.mjs "{ej}" "{out}/video.mp4" --preset learn --serve "$B" "$@"
'''
    if mix:
        # 038: the default twoloop AAC coder overshot the -1.6 dBTP mix to +0.1 dBTP (rule: <= -1); the fast coder keeps it
        run += f'''ffmpeg -y -v error -i "{out}/video.mp4" -ss {off:.6f} -t {(ends[sel[-1]] - start[sel[0]]) / fps:.6f} -i "{mix}" -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -aac_coder fast -b:a 320k -ar 48000 "{out}/master.mp4"
echo "master: {out}/master.mp4"
'''
    open(os.path.join(out, 'run.sh'), 'w').write(run)
    os.chmod(os.path.join(out, 'run.sh'), 0o755)
    print('\n'.join(rep))
    print('\nedit: %s\nnext: %s/run.sh   (extra exporter options pass through, e.g. --step 14 for a sheet)' % (ej, out))


if __name__ == '__main__':
    main()
