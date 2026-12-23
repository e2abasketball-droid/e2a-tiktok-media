#!/usr/bin/env python3
"""E2A INNOVATION LAB - visual proof for the defensive reaction layer (motion6, 2026-12-21).

  props   python3 -I tools/lab/motion/dr_proof.py props --play pistol-b-over --times 2.0 2.9 3.9 --out /tmp/lab/motion6/proof
          -> <play>_{before,after}_{top,low}.props.json for the IntegDemo comp (template/src/lab/integ/entry.tsx; real
             Tactical3D, v33 athletes, cinema env) + frames.json
  traces  python3 -I tools/lab/motion/dr_proof.py traces --play pistol-b-over --out sheet.jpg   (2D, no render: defender
          paths authored grey / reaction gold, offence thin, ball path dotted)
  strip   python3 -I tools/lab/motion/dr_proof.py strip --dir /tmp/lab/motion6/proof --play pistol-b-over --out strip.jpg
          (stills before | after, rows = top / player height, columns = times)
"""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import defense_react as DR  # noqa: E402
import feasible as F  # noqa: E402
import states as ST  # noqa: E402


def cams(play, new, focus):
    top = [{'at': 0, 'rig': {'type': 'orbit', 'target': [0.0, 6.2, 0.0], 'dist': 21.0, 'pitch': 4, 'yaw': 0,
                             'fov': 45}}]
    low = [{'at': 0, 'rig': {'type': 'orbit', 'target': {'follow': focus, 'z': 1.0}, 'dist': 10.5, 'pitch': 78, 'yaw': 0,
                             'fov': 50}}]
    return {'top': top, 'low': low}


def episode(play, cam):
    dur = float(play['duration'])
    shot = {'id': 's1', 'at': 0, 'name': 'dr', 'play': play['id'], 'remap': [[0, 0], [dur, dur]], 'camera': cam, 'ov3': [],
            'env': 'cinema', 'athleteRenderer': 'v33'}
    return {'id': f"drproof-{play['id']}", 'title': 'defense react proof', 'fps': 30, 'voice': 'hidden-layup/voice.wav',
            'words': [{'text': 'dr', 'start': 0, 'end': dur}], 'tail': 0, 'plays': {play['id']: play}, 'shots': [shot],
            'noSubtitles': True, 'stableOverlays': True, 'env': 'cinema', 'athleteRenderer': 'v33'}


def moved_defenders(src, new):
    return [d for d in ST.assignments(src) if src['tracks'].get(d) != new['tracks'].get(d)]


def props(a):
    os.makedirs(a.out, exist_ok=True)
    src = json.load(open(ST.resolve(a.play)))
    new, rep = DR.react(src)
    focus = moved_defenders(src, new) or ['X1']
    C = cams(src, new, focus)
    for tag, pl in (('before', src), ('after', new)):
        for cn, cam in C.items():
            json.dump({'episode': episode(pl, cam)}, open(os.path.join(a.out, f'{a.play}_{tag}_{cn}.props.json'), 'w'))
    info = {'play': a.play, 'times': a.times, 'frames': [int(round(t * 30)) for t in a.times], 'moved': focus,
            'windows': rep['windows']}
    json.dump(info, open(os.path.join(a.out, f'{a.play}_frames.json'), 'w'), indent=1)
    print(json.dumps(info))


def traces(a):
    from PIL import Image, ImageDraw
    src = json.load(open(ST.resolve(a.play)))
    new, rep = DR.react(src)
    W, H, S = 900, 900, 56.0              # px per metre; half court 15 x 14 m

    def px(p):
        return (W / 2 + p[0] * S, 40 + p[1] * S)
    im = Image.new('RGB', (W, H + 60), (11, 28, 61))
    dr = ImageDraw.Draw(im)
    # court lines: baseline, sideline box, three-point arc, paint, hoop
    dr.rectangle([px((-7.5, 0)), px((7.5, 14))], outline=(200, 200, 210), width=2)
    dr.rectangle([px((-2.45, 0)), px((2.45, 5.8))], outline=(150, 150, 170), width=2)
    arc = [px((6.75 * math.cos(u), 1.575 + 6.75 * math.sin(u))) for u in [k * math.pi / 60 for k in range(61)]]
    dr.line([q for q in arc if q[1] >= 40], fill=(150, 150, 170), width=2)
    hx, hy = px((0, 1.575)); dr.ellipse([hx - 7, hy - 7, hx + 7, hy + 7], outline=(201, 162, 77), width=3)
    dur = float(src['duration'])
    ts = [i / 30 for i in range(int(dur * 30) + 1)]
    K = ST.Kin(src)
    bxy = [b for b in ST.ball_track(src, K)[0] if b is not None]
    for i in range(0, len(bxy) - 1, 2):
        dr.point(px(bxy[i]), fill=(255, 140, 40))
    for p in src['players']:
        pid = p['id']
        E0 = F.EngineTrack(src['tracks'][pid])
        pts0 = [px(E0.pos(t)) for t in ts]
        if p['team'] == 'O':
            dr.line(pts0, fill=(120, 160, 230), width=1)
            dr.text(pts0[-1], pid, fill=(160, 190, 240))
            continue
        dr.line(pts0, fill=(140, 140, 140), width=3)
        if new['tracks'][pid] != src['tracks'][pid]:
            E1 = F.EngineTrack(new['tracks'][pid])
            dr.line([px(E1.pos(t)) for t in ts], fill=(201, 162, 77), width=3)
        dr.text((pts0[0][0] + 6, pts0[0][1] - 6), pid, fill=(255, 255, 255))
    m0, m1 = DR.metrics(src), DR.metrics(new)
    dr.text((14, H + 8), f"{a.play}: defender paths authored (grey) vs defense react {DR.VERSION} (gold); offence blue, ball orange",
            fill=(255, 255, 255))
    dr.text((14, H + 30), f"statue frames {m0['statue_frames']} -> {m1['statue_frames']}   static-while-ball-moves "
            f"{m0['static_frames_ball']} -> {m1['static_frames_ball']}   windows {len(rep['windows'])}", fill=(201, 162, 77))
    im.save(a.out, quality=88)
    print(a.out)


def strip(a):
    from PIL import Image, ImageDraw
    info = json.load(open(os.path.join(a.dir, f'{a.play}_frames.json')))
    rows = []
    for cn in ('top', 'low'):
        pairs = [f for f in info['frames'] if all(os.path.exists(os.path.join(a.dir, f'{a.play}_{tg}_{cn}_{f}.png'))
                                                  for tg in ('before', 'after'))]
        if not pairs:
            continue
        for tag in ('before', 'after'):
            row = []
            for f in pairs:
                im = Image.open(os.path.join(a.dir, f'{a.play}_{tag}_{cn}_{f}.png')).convert('RGB')
                im = im.resize((360, 640)) if cn == 'low' else im.crop((0, 700, 1080, 1500)).resize((540, 400))
                d = ImageDraw.Draw(im)
                d.rectangle([0, 0, im.width - 1, 22], fill=(11, 28, 61))
                d.text((6, 5), f"{tag.upper()}  {cn}  t={f / 30:.2f}s", fill=(201, 162, 77) if tag == 'after' else (255, 255, 255))
                row.append(im)
            rows.append(row)
    Wt = max(sum(im.width for im in r) + 6 * (len(r) - 1) for r in rows)
    Ht = sum(r[0].height for r in rows) + 6 * (len(rows) - 1) + 30
    sheet = Image.new('RGB', (Wt, Ht), (0, 0, 0))
    d = ImageDraw.Draw(sheet)
    d.text((8, 8), f"{a.play}: authored (BEFORE) vs defense react {DR.VERSION} (AFTER), moved: {', '.join(info['moved'])}",
           fill=(255, 255, 255))
    y = 30
    for r in rows:
        x = 0
        for im in r:
            sheet.paste(im, (x, y)); x += im.width + 6
        y += r[0].height + 6
    sheet.save(a.out, quality=85)
    print(a.out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    p1 = sp.add_parser('props'); p1.add_argument('--play', required=True); p1.add_argument('--times', type=float, nargs='+', required=True)
    p1.add_argument('--out', required=True)
    p2 = sp.add_parser('traces'); p2.add_argument('--play', required=True); p2.add_argument('--out', required=True)
    p3 = sp.add_parser('strip'); p3.add_argument('--play', required=True); p3.add_argument('--dir', required=True)
    p3.add_argument('--out', required=True)
    a = ap.parse_args()
    {'props': props, 'traces': traces, 'strip': strip}[a.cmd](a)


if __name__ == '__main__':
    main()
