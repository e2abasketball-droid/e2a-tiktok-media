"""1080x1920 story frames (PNG) in the E2A identity, built from REAL project data (no invented metrics or testimonials).

  python3 -m tools.learn_launch.story <academy.json> <bank.json> <assess media dir> <out dir>

Data used: academy.json (levels, objectives, est_hours, lesson counts by status), the current master props (a play's tracks for
the court diagram, drawn with docs/e2a-learn/pilot-resources/court_svg.py), the assess bank (question + answer reveal), the
lesson titles of the 60 masters. Prices are never shown (owner decision: TBD). No follower counts are used.
"""
import io
import json
import os
import sys

import cairosvg
from PIL import Image, ImageDraw

from . import props_io as P
from . import reframe as R

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(WT, 'docs', 'e2a-learn', 'pilot-resources'))
import court_svg  # noqa: E402

W, H = 1080, 1920
NAMES = {'L1': 'Foundation', 'L2': 'Intermediate', 'L3': 'Advanced'}


def canvas():
    im = Image.new('RGB', (W, H), R.NAVY)
    d = ImageDraw.Draw(im)
    d.text((72, 120), 'E2A LEARN', font=R.font(R.INTER_B, 36), fill=R.GOLD)
    d.rectangle([72, 172, 162, 177], fill=R.GOLD)
    return im, d


def logo(im, y, w=260):
    lg = Image.open(R.LOGO).convert('RGBA')
    lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
    im.paste(lg, ((W - w) // 2, y), lg)
    return y + lg.height


def title(d, text, y, size=110, colors=(R.WHITE,), maxw=936):
    f = R.font(R.anton_path(), size)
    for i, line in enumerate(R.wrap(d, text.upper(), f, maxw)):
        d.text((72, y), line, font=f, fill=colors[min(i, len(colors) - 1)])
        y += int(size * 1.12)
    return y


def para(d, text, y, size=40, fill=R.WHITE, font=None, maxw=936, gap=1.35, x=72):
    f = R.font(font or R.INTER_M, size)
    for line in R.wrap(d, text, f, maxw):
        d.text((x, y), line, font=f, fill=fill)
        y += int(size * gap)
    return y


def svg_png(svg, width):
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=width))).convert('RGB')


def footer(d, text='Free sample · E2A Learn'):
    d.text((72, 1790), text, font=R.font(R.INTER_M, 30), fill=(190, 198, 214))


# ------------------------------------------------------------------ frames
def f_positioning(out):
    im, d = canvas()
    y = title(d, 'Develop your Basketball IQ.', 300, 120, (R.WHITE, R.WHITE, R.GOLD))
    y = para(d, 'Understand the game.', y + 40, 56, R.WHITE, R.INTER_SB)
    y = para(d, 'Make better decisions.', y + 10, 56, R.GOLD, R.INTER_SB)
    logo(im, 1300, 320)
    footer(d, 'E2A Learn · structured basketball lessons')
    im.save(out)


def f_levels(out, academy):
    im, d = canvas()
    y = title(d, 'Three levels. One path.', 260, 104, (R.WHITE, R.GOLD))
    les = academy['lessons']
    for L in academy['levels']:
        n_master = sum(1 for l in les if l['level'] == L['id'] and l['status'] == 'MASTER')
        y += 40
        d.rectangle([72, y, 80, y + 300], fill=R.GOLD)
        d.text((110, y), '%s · %s' % (L['id'].replace('L', 'LEVEL '), L['name'].upper()), font=R.font(R.anton_path(), 64), fill=R.WHITE)
        obj = L['objective'].split(':')[0].split('.')[0]
        yy = para(d, obj + '.', y + 90, 34, (215, 222, 235), R.INTER_M, maxw=880, x=110)
        d.text((110, yy + 6), '%d video lessons ready · ~%s h · final E2A evaluation' % (n_master, ('%g' % L['est_hours'])),
               font=R.font(R.INTER_SB, 30), fill=R.GOLD)
        y = max(y + 300, yy + 60)
    footer(d, 'E2A certifications are internal E2A evaluations, not official titles.')
    im.save(out)


def f_lesson(out, academy, lesson_id):
    l = next(x for x in academy['lessons'] if x['id'] == lesson_id)
    im, d = canvas()
    d.text((72, 230), '%s · %s' % (NAMES[l['level']].upper(), lesson_id), font=R.font(R.INTER_B, 34), fill=R.GOLD)
    y = title(d, l['title'], 300, 120)
    y = para(d, 'In this lesson you learn to:', y + 50, 40, R.GOLD, R.INTER_SB)
    for o in l['objectives'][:3]:
        d.ellipse([72, y + 18, 88, y + 34], fill=R.GOLD)
        y = para(d, o, y, 42, R.WHITE, R.INTER_M, maxw=850, x=112) + 20
    footer(d)
    im.save(out)


def play_spec(n, play_id, cutter, label):
    ep, _ = P.load_props(n)
    p = ep['plays'][play_id]
    import tactical_framing as TF
    pos = {pid: TF.pos_at(tr, 0.0) for pid, tr in p['tracks'].items()}
    passes = [b for b in p['ball'] if isinstance(b, dict) and b.get('type') == 'pass']
    holder = next((b['player'] for b in p['ball'] if isinstance(b, dict) and b.get('type') == 'hold'), None)
    t_end = passes[0]['t1'] if passes else p['duration']
    cut = [TF.pos_at(p['tracks'][cutter], t_end * k / 8) for k in range(9)]
    players = [{'id': pid[1:], 'team': pid[0], 'at': [round(xy[0], 2), round(xy[1], 2)], 'ball': pid == holder} for pid, xy in pos.items()]
    arrows = [{'type': 'cut', 'pts': [[round(a, 2), round(b, 2)] for a, b in cut]}]
    for ps in passes[:1]:
        a = TF.pos_at(p['tracks'][ps['from']], ps['t0'])
        b = TF.pos_at(p['tracks'][ps['to']], ps['t1'])
        arrows.append({'type': 'pass', 'pts': [[round(a[0], 2), round(a[1], 2)], [round(b[0], 2), round(b[1], 2)]]})
    return {'title': label, 'players': players, 'arrows': arrows}


def f_diagram(out, n, play_id, cutter, head, lines, src):
    im, d = canvas()
    y = title(d, head, 230, 110, (R.WHITE, R.GOLD))
    spec = play_spec(n, play_id, cutter, '')
    court = svg_png(court_svg.render(spec), 1000)
    im.paste(court, ((W - court.width) // 2, y + 30))
    y = y + 30 + court.height + 40
    for ln in lines:
        y = para(d, ln, y, 44, R.WHITE, R.INTER_SB) + 6
    footer(d, src)
    im.save(out)
    return spec


def f_question(out, q, reveal, media_dir=None):
    im, d = canvas()
    d.text((72, 230), ('ANSWER' if reveal else 'YOUR READ?') + ' · %s' % NAMES[q['level']].upper(), font=R.font(R.INTER_B, 34), fill=R.GOLD)
    y = para(d, q['stem'], 300, 58 if len(q['stem']) < 90 else 48, R.WHITE, R.INTER_SB, gap=1.25)
    if q.get('context'):
        y = para(d, q['context'], y + 10, 36, (190, 198, 214), R.INTER_M)
    svg = q.get('media', {}).get('svg')
    if svg and media_dir and os.path.exists(os.path.join(media_dir, os.path.basename(svg))):
        img = svg_png(open(os.path.join(media_dir, os.path.basename(svg))).read(), 760)
        mh = 560 if len(q['options']) > 3 else 640
        if img.height > mh:
            img = img.resize((int(img.width * mh / img.height), mh), Image.LANCZOS)
        im.paste(img, ((W - img.width) // 2, y + 20))
        y += img.height + 50
    else:
        y += 40
    for o in q['options']:
        ok = o['correct']
        fill_box = R.GOLD if (reveal and ok) else (24, 44, 84)
        txt_col = R.NAVY if (reveal and ok) else (R.WHITE if not reveal else (150, 160, 180))
        f = R.font(R.INTER_SB, 40)
        lines = R.wrap(d, '%s)  %s' % (o['id'].upper(), o['text']), f, 860)
        hgt = 30 + 52 * len(lines)
        d.rounded_rectangle([72, y, W - 72, y + hgt], radius=18, fill=fill_box)
        yy = y + 14
        for ln in lines:
            d.text((104, yy), ln, font=f, fill=txt_col)
            yy += 52
        y += hgt + 16
    if reveal:
        why = next((o['why'] for o in q['options'] if o['correct']), '')
        why = why.split(' (mean')[0].split(';')[0]
        para(d, why, y + 10, 34, R.WHITE, R.INTER_M)
    footer(d, 'From the E2A Learn question bank · %s' % ', '.join(q['lessons'][:2]))
    im.save(out)


def f_free_vs_members(out, academy):
    n_master = sum(1 for l in academy['lessons'] if l['status'] == 'MASTER')
    im, d = canvas()
    y = title(d, 'Free sample. Full path inside.', 260, 104, (R.WHITE, R.GOLD))
    y += 30
    d.text((72, y), 'FREE', font=R.font(R.anton_path(), 64), fill=R.GOLD)
    y += 90
    for t in ['Short clips from real lessons', 'A demo quiz with explanations']:
        y = para(d, '·  ' + t, y, 42) + 6
    y += 40
    d.text((72, y), 'E2A LEARN', font=R.font(R.anton_path(), 64), fill=R.GOLD)
    y += 90
    for t in ['%d full video lessons' % n_master, 'A structured path: Foundation, Intermediate, Advanced',
              'Interactive decision training', 'Internal E2A Basketball IQ evaluations for each level']:
        y = para(d, '·  ' + t, y, 42) + 6
    footer(d, 'Internal E2A evaluations. Passing is earned, never bought.')
    im.save(out)


def f_cta(out):
    im, d = canvas()
    y = logo(im, 420, 380)
    f = R.font(R.anton_path(), 110)
    y += 120
    for i, ln in enumerate(['Go deeper with', 'E2A Learn.']):
        w = d.textlength(ln.upper(), font=f)
        d.text(((W - w) / 2, y), ln.upper(), font=f, fill=R.WHITE if i == 0 else R.GOLD)
        y += 124
    f2 = R.font(R.INTER_SB, 44)
    for ln in ['Understand the game.', 'Make better decisions.']:
        w = d.textlength(ln, font=f2)
        d.text(((W - w) / 2, y + 40), ln, font=f2, fill=R.WHITE)
        y += 62
    im.save(out)


def build(academy_path, bank_path, media_dir, out):
    os.makedirs(out, exist_ok=True)
    academy = json.load(open(academy_path))
    bank = {q['id']: q for q in json.load(open(bank_path))['questions']}
    made = []

    def mk(name, fn, *a):
        p = os.path.join(out, name)
        r = fn(p, *a)
        made.append(p)
        return r

    mk('S01_positioning.png', f_positioning)
    mk('S02_three_levels.png', f_levels, academy)
    mk('S03_lesson_E2AL-015.png', f_lesson, academy, 'E2AL-015')
    spec = mk('S04_diagram_backdoor.png', f_diagram, 15, 'bd', 'O2', 'The backdoor cut',
              ['He denies the pass.', 'Step up, plant, cut behind him.', 'Bounce pass away from the defender.'],
              'Diagram from the play data of E2AL-015 (The Art of Off-Ball Movement)')
    mk('S05_question_denial.png', f_question, bank['Q-LSN-E2AL-015-0'], False)
    mk('S06_answer_denial.png', f_question, bank['Q-LSN-E2AL-015-0'], True)
    mk('S07_question_spacing.png', f_question, bank['Q-IQ-SP-02-corners-deep'], False, media_dir)
    mk('S08_answer_spacing.png', f_question, bank['Q-IQ-SP-02-corners-deep'], True, media_dir)
    mk('S09_free_vs_learn.png', f_free_vs_members, academy)
    mk('S10_cta.png', f_cta)
    json.dump({'frames': made, 'diagram_spec': spec}, open(os.path.join(out, 'story.out.json'), 'w'), indent=1)
    return made


if __name__ == '__main__':
    for p in build(*sys.argv[1:5]):
        im = Image.open(p)
        assert im.size == (W, H), p
        print(p, im.size)
