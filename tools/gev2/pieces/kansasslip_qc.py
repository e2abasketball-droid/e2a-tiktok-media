#!/usr/bin/env python3
"""Zone Busters 06 brief check on the placed edit (adapted from ZB-17's zb17_qc.py, media claude/project-thread-216pbi): every frame, the words
over the picture (subtitles, the E2A mark) never cover the ball, the rim or the feet of the finisher / the corner shooter (brief: "no tapes balón,
aro ni pies del tirador"), the mark never covers a player, the titles never cover a player, the ball, the rim or a floor graphic
(placement.audit), and the brief's free zones stay free of words: top 12 %, bottom 20 %, right 15 %.

    GEV2_ANIM=DIR python3 tools/gev2/pieces/kansasslip_qc.py placed.json [--shooters O4,O2] [--report qc.json]
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
import placement as PL  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('edit')
    ap.add_argument('--shooters', default='O4,O2')
    ap.add_argument('--report')
    a = ap.parse_args()
    e = json.load(open(a.edit))
    pic = PL.Picture(a.edit)
    fps, W, H = pic.fps, PL.W, PL.H
    n = int(round(pic.piece.seconds * fps))
    shooters = a.shooters.split(',')
    subs = next((L for L in e['layers'] if L['type'] == 'subtitles'), None)
    marks = [L for L in e['layers'] if L['type'] == 'mark']
    bad, zone, widest = [], [], 0.0
    top, bottom, right = 0.12 * H, 0.8 * H, 0.85 * W
    for fr in range(n):
        t = (fr + 0.5) / fps
        bx, si = pic.boxes(t, 'all', 0)
        keep = [b for b in bx if b[0] in ('ball', 'basket')]
        keep += [('feet of ' + b[0][7:], b[1], b[4] - 0.22 * (b[4] - b[2]), b[3], b[4]) for b in bx if b[0][7:] in shooters and b[0].startswith('player ')]
        words = []
        if subs:
            words += [('subtitle', *b) for b in PL.fixed_boxes(subs, t)]
        for m in marks:
            if m['t0'] <= t < m['t1']:
                words += [('mark', *b) for b in PL.fixed_boxes(m, t)]
        for w in words:
            widest = max(widest, w[3]) if w[0] == 'subtitle' else widest
            cover = keep + ([b for b in bx if b[0].startswith('player')] if w[0] == 'mark' else [])
            for k in cover:
                if w[1] < k[3] and w[3] > k[1] and w[2] < k[4] and w[4] > k[2]:
                    bad.append({'t': round(t, 3), 'shot': si, 'what': w[0], 'covers': k[0], 'px': round((min(w[3], k[3]) - max(w[1], k[1])) * (min(w[4], k[4]) - max(w[2], k[2])))})
            if w[2] < top - 1 or w[4] > bottom + 1 or w[3] > right + 1:
                zone.append({'t': round(t, 3), 'what': w[0], 'box': [round(v) for v in w[1:]]})
        for L in e['layers']:
            if L['type'] == 'headline' and L['t0'] <= t < L['t1'] and 'x' in L['args']:
                A = L['args']
                for r in PL.rects_of(L, A['size'], A.get('plate', True)):
                    b = (A['x'] + r[0], A['y'] + r[1], A['x'] + r[2], A['y'] + r[3])
                    if b[1] < top - 1 or b[3] > bottom + 1 or b[2] > right + 1:
                        zone.append({'t': round(t, 3), 'what': A['lines'][0], 'box': [round(v) for v in b]})
    titles = PL.audit(a.edit)
    out = {'frames': n, 'free_zones_px': {'top': round(top), 'bottom': round(bottom), 'right': round(right)}, 'subtitle_right_edge_px': round(widest),
           'words_cover_ball_rim_feet_or_mark_covers_player': len(bad), 'first': bad[:12], 'outside_free_zones': len(zone), 'zone_first': zone[:8],
           'title_conflicts': len(titles), 'title_first': titles[:12]}
    print(json.dumps(out, indent=1))
    if a.report:
        json.dump({**out, 'all': bad, 'titles': titles, 'zone': zone}, open(a.report, 'w'), indent=1)
    sys.exit(1 if bad or zone or titles else 0)


if __name__ == '__main__':
    main()
