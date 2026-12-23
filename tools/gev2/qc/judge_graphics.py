"""E2A Graphics Engine V2 / QC: graphics. More than two overlays at once, words nobody can read in the time they get, words outside the safe
area, cut by the frame, on top of each other or too small for a phone, red without a defensive error, unknown marks.
Overlays = "floor", "fx" and "labels" of every shot and "layers" of an edit. When the editing layer brings its own rules
(src/gev2/edit/lint.ts) its findings are added."""
import json
import os
import re
import subprocess
import tempfile

from piece import EDIT, TPL, find, runs, transition_frames

SAFE = dict(top=0.12, bottom=0.20, side=0.05, right_low=0.12)
MAX_AT_ONCE, TOGETHER = 2, 0.25          # overlays; s, shorter than that is one graphic handing over to the next
CAP_OK, CAP_MIN = 54 / 1920, 24 / 1920   # cap height as a share of the frame height: 18 px (LIMIT.px of vfx/lines.ts, less a little for the slope of the floor) and 8 px on a phone 360 px wide
OVERLAP = 0.08                           # share of the smaller word that another word may touch
# light that belongs to the scene, subtitles and marks are not one of the two graphics the eye follows
QUIET = {'ballTrail', 'subtitles', 'mark', 'goldReveal', 'logo', 'shade', 'tracker'}
TEXT = ('kicker', 'n', 'title', 'text', 'sub', 'line', 'label')
# events in which a defender is beaten, late or in the wrong place
ERRORS = {'advantage', 'help_commit', 'closeout', 'open_shooter', 'contested_catch', 'double_team', 'switch', 'rotation', 'mismatch', 'breakdown'}
NOT_ALLOWED = {'box': 'a box around the text', 'plate': 'a plate under the text', 'karaoke': 'karaoke words'}


def read_time(text):
    """shortest time (s) a text must stand still to be read: 0.9 s for a word, a little more for every letter"""
    return max(0.9, 0.45 + 0.055 * len(re.sub(r'\s+', ' ', text).strip()))


def is_red(c):
    """brand red or anything that reads as red"""
    if not isinstance(c, str):
        return False
    if c in ('error', 'red'):
        return True
    m = re.fullmatch(r'#([0-9a-fA-F]{6})', c.strip())
    if not m:
        return False
    r, g, b = (int(m.group(1)[i:i + 2], 16) for i in (0, 2, 4))
    return r > 130 and r > 1.9 * max(g, b) and abs(g - b) < 0.35 * r


def words_of(it):
    a = it.get('args') or {}
    w = [it.get('text')] + [a.get(k) for k in TEXT] + list(a.get('lines') or []) + [r.get('label') for r in a.get('rows') or [] if isinstance(r, dict)]
    return ' '.join(str(x) for x in w if isinstance(x, (str, int)) and str(x).strip())


def items_of(piece):
    """every overlay: {name, text, shot (index or None), runs [(second of the piece, second)], it, words: [(t, box)]}"""
    out = []
    for s, g in zip(piece.shots, piece.geo):
        lists = {'floor': s.spec.get('floor') or [], 'fx': s.spec.get('fx') or [], 'labels': s.spec.get('labels') or (s.spec.get('vfx') or {}).get('labels') or []}
        for kind, L in lists.items():
            for j, it in enumerate(L):
                a = g['air'][kind][j]
                box = [(f['c'] + s.start, w[1:]) for f in g['frames'] for w in f['words'] if kind == 'floor' and w[0] == j]
                out.append(dict(name=it.get('painter') or it.get('fx') or 'label', text=words_of(it), shot=s.i, runs=[(x + s.start, y + s.start) for x, y in a['runs']], it=it, words=box, missing=a['missing'], kind=kind))
    for it in piece.layers:
        t0, t1 = float(it.get('t0') or 0), float(it['t1']) if it.get('t1') is not None else piece.seconds
        out.append(dict(name=it.get('type', '?'), text='' if it.get('type') == 'subtitles' else words_of(it), shot=None, runs=[(t0, min(t1, piece.seconds))], it=it, words=[], missing=[], kind='layer'))
    return out


def idea(x):
    """what the eye takes as ONE graphic: the same beat, or the same effect over the same time (five rings under five players)"""
    b = x['it'].get('beat') or x['it'].get('idea') or (x['it'].get('args') or {}).get('beat')
    if b:
        return f"beat {b}"
    return (x['name'], round(x['runs'][0][0], 1), round(x['runs'][0][1], 1)) if x['runs'] else x['name']


def allowed_red(x, piece):
    """red is for a defensive error: the item says which one (args.why), names its event (args.event), or lies on the defender whom an event
    of the same moment catches out"""
    a = {**x['it'], **(x['it'].get('args') or {})}
    if isinstance(a.get('why'), str) and a['why'].strip():
        return True
    if x['shot'] is None:
        return False
    s, g = piece.shots[x['shot']], piece.geo[x['shot']]
    ev = [e for e in (s.intel or {}).get('events', []) if e['type'] in ERRORS]
    if a.get('event'):
        return any(e['id'] == a['event'] for e in ev)
    who = {i for i in [a.get('id'), a.get('at'), a.get('on'), a.get('a'), a.get('b'), *(a.get('ids') or [])] if isinstance(i, str) and i.startswith('X')}
    t = [f['t'] for f in g['frames'] if any(p <= f['c'] + s.start <= q for p, q in x['runs'])]
    return bool(t) and any(e['t0'] - 0.3 <= t[-1] and e['t1'] + 0.6 >= t[0] and who & {str(i) for i in e['players']} for e in ev)


def judge(piece):
    out, X = [], items_of(piece)
    step, n = 1 / piece.fps, int(round(piece.seconds * piece.fps))
    for x in X:
        sh = None if x['shot'] is None else x['shot'] + 1
        for m in x['missing']:
            out.append(find('graphics', 'FAIL', 'unknown mark', f"{x['name']}: mark \"{m}\" is not in the play", shot=sh))
        if not x['runs']:
            if not x['missing']:
                out.append(find('graphics', 'WARN', 'never seen', f"{x['name']} {x['text'][:30]!r} is never on the screen in this shot", shot=sh))
            continue
        t0, t1 = max(x['runs'], key=lambda r: r[1] - r[0])
        if x['text']:
            need, have = read_time(x['text']), t1 - t0
            if have < need - 1e-6:
                out.append(find('graphics', 'FAIL' if have < 0.65 * need else 'WARN', 'reading time', f"{x['name']} \"{x['text'][:40]}\" stands {have:.2f} s, needs {need:.2f} s", t=t0, shot=sh, value=have))
            if x['kind'] != 'layer' and len(x['text']) > 26:
                out.append(find('graphics', 'WARN', 'long text', f"\"{x['text'][:40]}\": words in the scene are short (26 letters at most)", t=t0, shot=sh, value=len(x['text'])))
        a = {**x['it'], **(x['it'].get('args') or {})}
        for k, v in NOT_ALLOWED.items():
            if a.get(k):
                out.append(find('graphics', 'FAIL', 'house rule', f"{x['name']}: {v} is not allowed", t=t0, shot=sh))
        if (a.get('error') or a.get('role') == 'error' or any(is_red(a.get(k)) for k in ('color', 'colour', 'fill', 'stroke'))) and not allowed_red(x, piece):
            out.append(find('graphics', 'FAIL', 'red', f"{x['name']} is red but no defensive error stands behind it (args.why, args.event, or a defender whom an event catches out)", t=t0, shot=sh))
        if x['words']:
            out += place(x, sh)
    # two overlays at a time
    air = [[] for _ in range(n)]
    for x in X:
        if x['name'] in QUIET:
            continue
        for p, q in x['runs']:
            for k in range(max(0, round(p * piece.fps)), min(n, round(q * piece.fps))):
                air[k].append(x)
    for a, b in runs(len({idea(x) for x in L}) > MAX_AT_ONCE for L in air):
        if (b - a) * step >= TOGETHER:
            L = max(air[a:b], key=lambda q: len({idea(x) for x in q}))
            names = {idea(x): x['name'] for x in L}
            out.append(find('graphics', 'FAIL', 'too many at once', f"{len(names)} overlays together for {(b - a) * step:.1f} s: {', '.join(names.values())} (two at most)", t=a * step, value=len(names)))
    out += collisions(X, piece)
    out += edit_rules(piece)
    k = [len({idea(x) for x in L}) for L in air]
    return out, {'overlays': len(X), 'most_at_once': max(k, default=0), 'words': [x['text'] for x in X if x['text']][:20]}


def place(x, sh):
    """a word on the floor: inside the frame, inside the safe area, large enough for a phone"""
    out, W = [], x['words']
    cut = [w for w in W if w[1][0] < 0 or w[1][2] > 1 or w[1][1] < 0 or w[1][3] > 1]
    out_ = [w for w in W if w[1][0] < SAFE['side'] or w[1][2] > 1 - (SAFE['right_low'] if w[1][3] > 0.5 else SAFE['side']) or w[1][1] < SAFE['top'] or w[1][3] > 1 - SAFE['bottom']]
    if len(cut) > 0.1 * len(W):
        out.append(find('graphics', 'FAIL', 'cut off', f"\"{x['text']}\" is cut by the edge of the frame for {100 * len(cut) / len(W):.0f} % of its time", t=cut[0][0], shot=sh))
    elif len(out_) > 0.2 * len(W):
        out.append(find('graphics', 'FAIL' if len(out_) > 0.6 * len(W) else 'WARN', 'safe area', f"\"{x['text']}\" is outside the safe area for {100 * len(out_) / len(W):.0f} % of its time", t=out_[0][0], shot=sh))
    h = sorted(w[1][4] for w in W)[len(W) // 2]
    if h < CAP_OK:
        out.append(find('graphics', 'FAIL' if h < CAP_MIN else 'WARN', 'small text', f"\"{x['text']}\" is {h * 640:.0f} px high on a phone 360 px wide (18 px at least)", t=W[0][0], shot=sh, value=h * 640))
    return out


def collisions(X, piece):
    out, T = [], [x for x in X if x['words']]
    for i, x in enumerate(T):
        bx = {round(t * piece.fps): b for t, b in x['words']}
        for y in T[i + 1:]:
            hit = []
            for t, b in y['words']:
                a = bx.get(round(t * piece.fps))
                if a:
                    w, h = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
                    if w > 0 and h > 0 and w * h > OVERLAP * min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1])):
                        hit.append(t)
            if len(hit) > 2:
                out.append(find('graphics', 'FAIL', 'words overlap', f"\"{x['text']}\" and \"{y['text']}\" lie on top of each other for {len(hit) / piece.fps:.1f} s", t=hit[0]))
    return out


def edit_rules(piece):
    """rules of the editing layer (zones, hooks, subtitles), when it is installed"""
    lint = os.path.join(EDIT, 'lint.ts')
    if not piece.layers or not os.path.exists(lint):
        return []
    f = tempfile.NamedTemporaryFile(suffix='.mts', delete=False, mode='w')
    f.write(f"import fs from 'node:fs';\nimport {{lintEdit}} from {json.dumps('file://' + lint)};\nconsole.log(JSON.stringify(lintEdit(JSON.parse(fs.readFileSync({json.dumps(piece.path)}, 'utf8')), {json.dumps(transition_frames())})));\n")
    f.close()
    try:
        r = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', f.name], capture_output=True, text=True, cwd=TPL)
        if r.returncode:
            return [find('graphics', 'WARN', 'not judged', 'the rules of the editing layer could not run: ' + r.stderr.strip()[-200:])]
        return [find('graphics', x['level'], x['rule'], x['text'], t=x['t']) for x in json.loads(r.stdout) if x['rule'] not in ('reading', 'two at a time', 'red')]
    finally:
        os.unlink(f.name)
