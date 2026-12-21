#!/usr/bin/env python3
"""E2A Learn V005 wave 2 (lessons2): shared edit system for the new lessons E2AL-N03 / N05 / N06.

The machinery is the E2AL-N02 edit generator (learn/episodes/E2AL-N02/_gen.py, v005/lessons, itself from E2AL-015 V3
_gen-e2al015.py on claude/project-thread-co3t5b) turned into a library: cameras, overlay builders, clip() with the
play-time remap (speed <= 1.0, freeze on the last frame), seg()/chapter() anchored to the narration lines, the persistent
layer (chapter tags, legend, bug, progress), white minimal sentence subtitles, the standard outro card, and the SYS-7
reading-time gate. Each lesson's _gen.py only declares its plays and its body (one block per script section).

Words: --words <fit.words.json> once the ONE Nathaniel take exists; until then est.words.json (PLACEHOLDER, 132 wpm,
learn/episodes/E2AL-N03/est_words.py). A props file built on placeholder words carries episode.timingPlaceholder = true
and the silent placeholder voice: it is an ANIMATIC input, never a master.
"""
import argparse, json, os, re, sys

T = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit  # noqa: E402

GOLD, WHITE, RED, NAVY = '#C9A24D', '#FFFFFF', '#E5483A', '#0B1C3D'
A = 16 / 9
r3 = lambda x: round(float(x), 3)
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
PLACEHOLDER_VOICE = 'v005-lessons2/placeholder-silence.wav'


def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=36, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.09)):
    return {'type': 'orbit', **fit_orbit(box(*region), yaw, pitch, fov, A, safe=safe, dmax=40)}


COURT = (-7.3, 7.3, -0.1, 11.4)
CAM_MAIN = cam(COURT)
CAM_LEFT = cam(COURT, safe=(0.36, 0.03, 0.12, 0.09))            # name card / point panel on the left
CAM_SUM = cam(COURT, safe=(0.52, 0.03, 0.14, 0.10))
CAM_TOP = cam(COURT, pitch=62)                                    # top-down-ish tactical freeze
CAM_INTRO = {**CAM_MAIN, 'yaw': -24, 'pitch': 46, 'dist': round(CAM_MAIN['dist'] * 0.92, 3)}
CAM_GAME = {**CAM_MAIN, 'yaw': -18, 'pitch': 30, 'dist': round(CAM_MAIN['dist'] * 1.02, 3)}


def region_cam(x0, x1, y0, y1, pitch=40, safe=(0.05, 0.05, 0.13, 0.15)):
    """coach-frame region (sx metres right of the basket line), e.g. the right side (-1.2, 7.3, -0.1, 10.0)"""
    return cam((x0, x1, y0, y1), pitch=pitch, safe=safe)


key = lambda at, rig, ease='inOut': {'at': r3(at), 'rig': rig, 'ease': ease}


def push(c, k=0.94):
    return {**c, 'dist': r3(c['dist'] * k)}


def same(c, t0, t1, k=0.97):
    return [key(t0, c), key(t1, push(c, k), 'linear')]


# ------------------------------------------------------------------------------------------------------------ overlays
def markers(fr, to, ids=OFF + DEF):
    return [{'type': 'marker', 'player': p, 'from': fr, 'to': to} for p in ids]


ring = lambda p, fr, to, color=GOLD, size=0.95, pulse=False: {'type': 'ring', 'player': p, 'color': color, 'size': size, 'pulse': pulse, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=0.9, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, 'color': color, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}
glow = lambda x, y, fr, to, r=1.6, color=GOLD: {'type': 'glow', 'at': E(x, y), 'r': r, 'color': color, 'strength': 0.8, 'from': fr, 'to': to}
dash = lambda a, b, t0, t1, fr, to, color=WHITE: {'type': 'passDash', 'src': a, 'dst': b, 't0': r3(t0), 't1': r3(t1), 'hold': 0.5, 'color': color, 'from': fr, 'to': to}
proute = lambda p, t0, t1, pf, pt, color=GOLD, dashed=False: {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color,
                                                             'dashed': dashed, 'consume': True, 'pfrom': pf, 'pto': pt}
path = lambda pts, fr, to, color=GOLD, p='O1': {'type': 'route', 'player': p, 't0': 0, 't1': 0, 'pts': [E(*q) for q in pts], 'color': color,
                                                 'dashed': False, 'width': 0.42, 'noHead': False, 'from': fr, 'to': to}
epath = lambda pts, fr, to, color=GOLD, p='O1': {'type': 'route', 'player': p, 't0': 0, 't1': 0, 'pts': [[r3(a), r3(b)] for a, b in pts], 'color': color,
                                                  'dashed': True, 'width': 0.3, 'noHead': True, 'from': fr, 'to': to}   # ENGINE frame points


class Lesson:
    """one lesson edit; `body(c)` (the lesson module) calls c.clip / c.item / c.chapter ... per script section"""

    def __init__(self, ep_dir, plays, ep_id, ep_title, chapters, intro, legend_def='DEFENSE X1–X5 · MAN-TO-MAN'):
        self.D = ep_dir
        self.PL = {a: json.load(open(os.path.join(T, 'tactical', 'plays', f'{pid}.json'))) for a, pid in plays.items()}
        self.M = {a: p['marks'] for a, p in self.PL.items()}
        self.DUR = {a: p['duration'] for a, p in self.PL.items()}
        self.ep_id, self.ep_title, self.CHAPTERS, self.intro, self.legend_def = ep_id, ep_title, chapters, intro, legend_def
        sj = json.load(open(os.path.join(ep_dir, 'script.json')))
        self.lines, self.FIRST = sj['lines'], sj['first_lines']
        self.NL = len(self.lines)

    # -------------------------------------------------------------------------------------------------------- words
    def S(self, k):
        return self.L[k][0]['start']

    def Ee(self, k):
        return self.L[k][-1]['end']

    def W(self, k, word, n=0):
        hits = [w['start'] for w in self.L[k] if norm(w['text']) == norm(word)]
        assert len(hits) > n, (k, word, [w['text'] for w in self.L[k]])
        return hits[n]

    def B(self, k):
        return r3(self.S(k) - 0.25)

    def CH(self, k):
        return r3(self.Ee(k - 1) + 0.3)

    def seg(self, k):
        if k >= self.NL - 1:
            return self.B(k), self.OUT
        a = 0.0 if k == 0 else (self.CH(k) if k in self.FIRST else self.B(k))
        b = self.CH(k + 1) if (k + 1) in self.FIRST else self.B(k + 1)
        return r3(a), r3(b)

    def span(self, k0, k1):
        """one clip over lines k0..k1"""
        return self.seg(k0)[0], self.seg(k1)[1]

    # -------------------------------------------------------------------------------------------------------- edit
    def passes(self, k, t_lo=0, t_hi=99, fr=None, to=None, color=WHITE):
        return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in self.PL[k]['ball']
                if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6]

    def clip(self, sid, t0, t1, play, anchors, cams=None, ov=(), scr=(), maxv=1.0):
        """E2AL-N02 clip(): global [t0, t1] shows `play`; anchors = [(global, play t)]; speed capped at maxv; freeze at the end.
        Overlays may carry pfrom / pto (PLAY times)."""
        DUR = self.DUR
        if anchors[0][0] > t0 + 1e-6:
            anchors = [(t0, anchors[0][1])] + list(anchors)
        rm = []
        for g, p in anchors:
            g = min(max(g, t0), t1)
            p = min(max(p, 0.0), DUR[play])
            if rm:
                if g <= rm[-1][0] + 1e-3:
                    continue
                p = max(p, rm[-1][1])
                p = min(p, rm[-1][1] + maxv * (g - rm[-1][0]))
                if p <= rm[-1][1]:
                    p = rm[-1][1] + 0.0001 * (g - rm[-1][0])
            rm.append([g, p])
        if rm[-1][0] < t1 - 1e-3:
            rm.append([t1, min(DUR[play], rm[-1][1] + 0.0001)])

        def p2g(pt):
            for (a, pa), (b, pb) in zip(rm, rm[1:]):
                if pa - 1e-6 <= pt <= pb + 1e-6 and pb - pa > 1e-4:
                    return a + (b - a) * (pt - pa) / (pb - pa)
            return t0 if pt <= rm[0][1] else t1

        loc = lambda g: r3(g - t0)
        sp = []
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            v = (pb - pa) / (b - a)
            assert -1e-6 <= v <= 1.12, (sid, v)
            sp.append(round(v, 2))
        self.SPEEDS[sid] = sp

        def conv(lst):
            out = []
            for o in lst:
                o = dict(o)
                if 'pfrom' in o:
                    o['from'] = max(t0, p2g(o.pop('pfrom')))
                if 'pto' in o:
                    o['to'] = min(t1, p2g(o.pop('pto')))
                o['from'] = loc(o['from'] if o.get('from') is not None else t0)
                o['to'] = loc(o['to'] if o.get('to') is not None else t1)
                out.append(o)
            return out
        cams = cams or [key(t0, CAM_MAIN), key(t1, CAM_MAIN)]
        self.shots.append({'id': sid, 'name': sid, 'at': r3(t0), 'play': self.pid(play), 'remap': [[loc(a), r3(b)] for a, b in rm],
                           'camera': [{**c, 'at': loc(c['at'])} for c in cams], 'ov3': conv(ov), 'screen': conv(scr), 'sfx': []})
        self.keyscenes.append({'id': sid, 'play': play, 't0': r3(t0), 't1': r3(t1)})
        return p2g

    def fitcam(self, play, pt0, pt1, ids=None, pitch=40, pad=1.6, safe=(0.05, 0.05, 0.13, 0.15)):
        """camera framing the players `ids` (default all) of `play` between play times pt0..pt1 (engine x -> coach -x)"""
        tr = self.PL[play]['tracks']
        pts = [(-w[1], w[2]) for k, v in tr.items() if ids is None or k in ids for w in v if pt0 - 1e-6 <= w[0] <= pt1 + 1e-6]
        pts += [(-v[0][1], v[0][2]) for k, v in tr.items() if (ids is None or k in ids) and len(v) <= 2]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x0, x1 = max(-7.4, min(xs) - pad), min(7.4, max(xs) + pad)
        y0, y1 = max(-0.1, min(ys) - pad), max(ys) + pad
        return region_cam(x0, x1, y0, y1, pitch=pitch, safe=safe)

    def pid(self, alias):
        return self.PL[alias]['id']

    def mv(self, play, p0, p1, t0, t1, cams, ov=(), sid=None, hold0=0.0):
        a = [(t0, p0)] + ([(t0 + hold0, p0 + 0.0001)] if hold0 else []) + [(t1, p1)]
        return self.clip(sid or f'{play}-{t0:.0f}', t0, t1, play, a, cams, list(ov))

    def item(self, type_, fr, to, **kw):
        self.learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    def chapter(self, n, k, title, sub):
        self.cut['ch%d' % n] = self.seg(k)[0] if k else r3(self.S(0) - 0.1)
        self.item('chapter', self.cut['ch%d' % n], self.S(k) + 1.3, n=n, total=len(self.CHAPTERS), title=title, sub=sub)

    def mistake(self, k, n, label_text, play, p0, cams, ov):
        t0, t1 = self.seg(k)
        self.clip(f'07-{n}', t0, t1, play, [(t0, p0), (t1 - 0.15, self.DUR[play])], cams, self.markers(t0, t1) + ov)
        va = max(t0 + 0.1, self.S(k) - 0.3)
        self.item('verdict', va, t1, kind='mistake', label=f'MISTAKE #{n}', hold=1.4)
        self.item('caption', max(self.S(k), va + 0.35), t1, text=label_text, tone='red')

    markers = staticmethod(markers)

    # -------------------------------------------------------------------------------------------------------- build
    def build(self, words, voice, body, music=None, placeholder=False):
        self.words = words
        self.L = [[w for w in words if w['line'] == k] for k in range(self.NL)]
        self.OUT = r3(words[-6]['start'] - 0.35)
        END = r3(words[-1]['end'] + 4.0)
        self.shots, self.learn, self.SPEEDS, self.cut, self.keyscenes = [], [], {}, {}, []
        c = self
        c.item('intro', 0, c.S(0) - 0.15, **self.intro)
        body(c)
        # outro
        last = list(self.PL)[-1] if 'game' not in self.PL else 'game'
        self.cut['outro'] = self.OUT
        self.clip('11-end', self.OUT, END, last, [(self.OUT, self.DUR[last]), (END, self.DUR[last])], [key(self.OUT, CAM_MAIN), key(END, CAM_MAIN)])
        self.item('outro', self.OUT, END, line1='E2A LEARN', line2='MORE THAN A GAME')
        NCH = len(self.CHAPTERS)
        chs = [self.cut['ch%d' % n] for n in range(1, NCH + 1)]
        for n in range(1, NCH):
            self.item('tag', self.S(self.FIRST[n - 1]) + 1.0, chs[n] - 0.1, n=n, title=self.CHAPTERS[n - 1])
        self.item('legend2', self.S(0) + 0.3, self.cut['ch%d' % (NCH - 1)], off='OFFENSE 1–5', **{'def': self.legend_def})
        self.item('bug', self.S(0), self.OUT)
        self.item('progress', self.S(0), self.OUT, marks=[r3(x) for x in chs[1:]], end=r3(self.OUT))
        ep = {'id': self.ep_id, 'title': self.ep_title, 'fps': 30, 'voice': voice,
              'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
              'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words],
              'noSubtitles': False, 'subtitleBlock': True, 'subtitleCase': 'sentence', 'subtitleSize': 34, 'subtitleY': 1006,
              'keywords': [], 'subtitleHide': [[0.0, self.S(0) - 0.1], [self.OUT, END]],
              'shots': sorted(self.shots, key=lambda s: float(s['at'])), 'plays': {p['id']: p for p in self.PL.values()}}
        if placeholder:
            ep['timingPlaceholder'] = True
            ep['note'] = 'ANIMATIC ONLY: estimated word timings (132 wpm) + silent placeholder voice. Not a master.'
        if music:
            ep['music'] = {'src': music, 'volume': 1}
        chapters = [{'n': n, 'title': self.CHAPTERS[n - 1], 'start': r3(0.0 if n == 1 else chs[n - 1])} for n in range(1, NCH + 1)]
        meta = {'duration': END, 'placeholder_timing': placeholder, 'cuts': {k: r3(v) for k, v in self.cut.items()},
                'chapters': chapters, 'speeds': self.SPEEDS, 'scenes': self.keyscenes}
        fails = []
        for typ in ('caption', 'point'):
            its = sorted([x for x in self.learn if x['type'] == typ], key=lambda x: x['from'])
            for i, x in enumerate(its):
                need = len((x.get('text', '') + ' ' + x.get('sub', '')).split()) / 3.3 + 0.6
                if x['to'] - x['from'] < need:
                    nxt = its[i + 1]['from'] - 0.05 if i + 1 < len(its) else END
                    x['to'] = r3(min(x['from'] + need, max(x['to'], nxt)))
                if x['to'] - x['from'] < need - 0.02:
                    fails.append((typ, x['from'], round(x['to'] - x['from'], 2), round(need, 2), x.get('text')))
        assert not fails, ('SYS-7 reading time', fails)
        return {'episode': ep, 'learn': self.learn}, meta


def main(lesson, body):
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=None, help='default: <ep>/fit.words.json if the real take was fitted, else est.words.json (PLACEHOLDER)')
    ap.add_argument('--voice', default=None)
    ap.add_argument('--music')
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta')
    a = ap.parse_args()
    fit = os.path.join(lesson.D, 'fit.words.json')
    if a.words is None and os.path.exists(fit) and os.path.getsize(fit) > 2:
        a.words = fit
    ph = a.words is None or a.words.endswith('est.words.json')
    wpath = a.words or os.path.join(lesson.D, 'est.words.json')
    voice = a.voice or (PLACEHOLDER_VOICE if ph else None)
    assert voice, '--voice is required with real words'
    props, meta = lesson.build(json.load(open(wpath)), voice, body, a.music, placeholder=ph)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(props, open(a.out, 'w'))
    if a.meta:
        json.dump(meta, open(a.meta, 'w'), indent=1)
    print(json.dumps({'duration': meta['duration'], 'placeholder': ph, 'shots': len(props['episode']['shots']),
                      'chapters': [(c['n'], c['start']) for c in meta['chapters']]}))
