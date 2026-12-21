"""Intro vs advanced comparison pairs: stills from the CURRENT masters (project folder only, never the public repo).

  python3 -m tools.learn_launch.compare docs/e2a-learn/launch/comparisons.json /mnt/project-files/E2A_LEARN/V005/LAUNCH/comparisons/

Each pair = two lessons on the same theme at different academy levels; each side = one master time anchored on a narration
sentence (the still is taken at the middle of that sentence). Output per pair: two 1920x1080 PNG stills + a 1080x1920 board
(one still above the other, labelled with level and the sentence: a guide image for the owner, not a reel).
"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw

from . import fragments as FR
from . import props_io as P
from . import reframe as R


def still(n, t, out):
    src, ver = P.master_source(n)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % t, '-i', src, '-frames:v', '1', out], check=True)
    return ver


def sentence_at(n, phrase):
    ep, _ = P.load_props(n)
    a, b = FR.find_phrase(ep['words'], phrase)
    W = ep['words']
    return (W[a]['start'] + W[b]['end']) / 2, ' '.join(w['text'] for w in W[a:b + 1])


def board(pair, sides, out):
    im = Image.new('RGB', (1080, 1920), R.NAVY)
    d = ImageDraw.Draw(im)
    a = R.anton_path()
    d.text((60, 70), 'SAME THEME · TWO LEVELS', font=R.font(R.INTER_B, 32), fill=R.GOLD)
    for line_i, line in enumerate(R.wrap(d, pair['theme'].upper(), R.font(a, 80), 960)[:2]):
        d.text((60, 120 + 90 * line_i), line, font=R.font(a, 80), fill=R.WHITE)
    y = 330
    for s in sides:
        img = Image.open(s['png']).convert('RGB').resize((1080, 608), Image.LANCZOS)
        d.text((60, y), '%s · %s' % (s['level_name'].upper(), s['lesson']), font=R.font(R.INTER_B, 30), fill=R.GOLD)
        im.paste(img, (0, y + 50))
        ty = y + 50 + 608 + 18
        for line in R.wrap(d, '"%s"' % s['sentence'], R.font(R.INTER_M, 30), 960)[:2]:
            d.text((60, ty), line, font=R.font(R.INTER_M, 30), fill=R.WHITE)
            ty += 40
        y += 790
    im.save(out)


if __name__ == '__main__':
    cfg = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    names = {'L1': 'Foundation', 'L2': 'Intermediate', 'L3': 'Advanced'}
    res = []
    for p in cfg['pairs']:
        sides = []
        for k, s in enumerate(p['sides']):
            n = int(s['episode'].split('-')[1])
            t, sent = sentence_at(n, s['phrase'])
            png = os.path.join(out, '%s_%s_%s.png' % (p['id'], 'A' if k == 0 else 'B', s['episode']))
            ver = still(n, t, png)
            sides.append(dict(s, master_version=ver, t=round(t, 2), sentence=sent, png=png, level_name=names[s['level']]))
        b = os.path.join(out, '%s_board.png' % p['id'])
        board(p, sides, b)
        res.append({'id': p['id'], 'theme': p['theme'], 'board': b, 'sides': sides})
        print(p['id'], [(s['episode'], s['master_version'], s['t']) for s in sides])
    json.dump({'pairs': res}, open(os.path.join(out, 'comparisons.out.json'), 'w'), indent=2)
