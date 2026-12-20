#!/usr/bin/env python3
"""E2A Innovation Lab (Wave C): compact PNG of the decision simulator v1 vs v2 case results + the RTD check (Pillow only).

  python3 tools/lab/research/decision_v2_sheet.py --compare docs/innovation-lab/research/decision_v2/compare.json \
      --rtd docs/innovation-lab/research/rtd_check/rtd_check.json --out <png>
"""
import argparse
import json
import os

from PIL import Image, ImageDraw, ImageFont

NAVY, GOLD, DEEP, WHITE, GREY, DIM = '#0B1C3D', '#C9A24D', '#A9842F', '#FFFFFF', '#5A6680', '#1A2B4F'
FONT_DIR = '/usr/share/fonts/truetype/dejavu'


def font(size, bold=False):
    p = os.path.join(FONT_DIR, 'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')
    return ImageFont.truetype(p, size) if os.path.exists(p) else ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--compare', required=True); ap.add_argument('--rtd', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    cmp_ = json.load(open(a.compare)); rtd = json.load(open(a.rtd))
    models = ['v1', 'v2']
    sets = [('original', 'ORIGINAL 10 CASES'), ('heldout', 'HELD-OUT CASES (other plays)')]
    W, rowh = 1500, 30
    n_rows = sum(cmp_[f'v1/{s}']['n'] for s, _ in sets) + len(sets) * 2 + len(rtd['rows']) + 4
    H = 130 + n_rows * rowh + 90
    im = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(im)
    d.text((30, 22), 'E2A INNOVATION LAB  -  DECISION SIMULATOR v1 vs v2', font=font(30, True), fill=GOLD)
    d.text((30, 64), 'value = heuristic expected-points PROXY, not a probability. Coach review required. '
                     'v2 = pass types + help recovery + inbounder + lead pass.', font=font(16), fill=WHITE)
    tot = ' | '.join(f"{m} {s}: {cmp_[f'{m}/{s}']['ok']}/{cmp_[f'{m}/{s}']['n']}" for m in models for s, _ in sets)
    d.text((30, 92), tot, font=font(17, True), fill=GOLD)
    y = 130
    cols = [30, 330, 420, 560, 1030]
    for s, title in sets:
        d.text((30, y), title, font=font(18, True), fill=GOLD); y += rowh
        for x, h in zip(cols, ['play', 't', 'coached', 'v1 top (margin)', 'v2 top (margin)']):
            d.text((x, y), h, font=font(15, True), fill=GREY)
        y += rowh
        r1, r2 = cmp_[f'v1/{s}']['rows'], cmp_[f'v2/{s}']['rows']
        for a1, a2 in zip(r1, r2):
            d.text((cols[0], y), a1['play'], font=font(15), fill=WHITE)
            d.text((cols[1], y), f"{a1['t']:.2f}", font=font(15), fill=WHITE)
            d.text((cols[2], y), a1['expected'], font=font(15), fill=WHITE)
            for x, r in ((cols[3], a1), (cols[4], a2)):
                d.rounded_rectangle((x - 6, y - 3, x + 440, y + rowh - 7), 6, fill=DEEP if r['hit'] else DIM)
                d.text((x, y), f"{'OK  ' if r['hit'] else 'MISS'}  {r['top']}  ({r['margin']})", font=font(15, True),
                       fill=WHITE if r['hit'] else '#B8C0D0')
            y += rowh
        y += 6
    d.text((30, y), 'READ THE DEFENSE CHECK (answers unchanged; flags for coach review)', font=font(18, True), fill=GOLD)
    y += rowh
    for x, h in zip([30, 330, 400, 520, 760, 900], ['scenario', 'model', 'RTD answer', 'sim best of RTD options', 'margin', 'flags']):
        d.text((x, y), h, font=font(15, True), fill=GREY)
    y += rowh
    for r in rtd['rows']:
        vals = [r['scenario_id'], r['model'], r['rtd_correct'], r['sim_best_rtd'], str(r['margin_rtd_top2']),
                ', '.join(r['flags']) or 'OK']
        for x, v in zip([30, 330, 400, 520, 760, 900], vals):
            d.text((x, y), v, font=font(15, x == 900), fill=GOLD if (x == 900 and r['flags']) else WHITE)
        y += rowh
    d.text((30, H - 50), 'Source: tools/lab/research/decision_sim.py --compare, tools/lab/research/rtd_check.py (2026-12-20). '
                         'Coached answers quoted from each play file.', font=font(14), fill=GREY)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    im.save(a.out, optimize=True)
    print(a.out, im.size, os.path.getsize(a.out) // 1024, 'KB')


if __name__ == '__main__':
    main()
