#!/usr/bin/env python3
"""E2A Basketball QA additions (Innovation Lab S2, team H qa3) - context-aware tactical / rules checks on a canonical play
and its sampler dump (template/scripts/dump-play-frames.mts: frames t, P{id:[x,y,vx,vy,heading,facing]}, B, h, fl).

Every check returns qc2 findings (qc2.X dicts) with the qc2 classes. The rule for the class is strict:
  ERROR      only when the data proves it (a FIBA rule with a number, measured geometry) AND no context exception applies
  HEURISTIC  an inference (which contact is a screen, which role word means which spot, which words name an event)
  HUMAN      what needs a coach / a listener
Context exceptions are explicit and reported in the note (zone, stay-home roles, slip/ghost screens, inbounds, shots).

Checks (FIBA 2024 articles cited where a rule exists):
  MOVING_SCREEN        screener speed at first contact with a screened defender (Art. 33.7: legal screen = stationary)
  SCREEN_TOO_CLOSE     screener centre closer than 0.45 m to the screened defender at contact (set into the body)
  OUT_OF_BOUNDS_HOLDER ball holder's centre beyond a boundary line (Art. 23)            ERROR (except inbound passer)
  PLAYER_OUT_OF_BOUNDS non-holder > 0.5 m beyond a line for > 0.3 s                    HEURISTIC
  STACKED_SPOTS        two offensive team-mates parked < 1.0 m apart for > 1.0 s (spacing collapse)   HEURISTIC
  FORMATION_OFF        a player > 1.5 m from the spot his declared role names (corner, wing, top, elbow, post ...)
  FORMATION_SIDE       role says left/right but the player starts on the other side (E2A convention: left = +x)
  DEFENDER_STATIC      defender neither moves nor turns while the ball and his man move (zone / stay-home exempt)
  THREE_SECONDS        offensive player in the restricted area > 3 s while his team controls the ball (Art. 26)
  BACKCOURT            team returns the ball to its backcourt after frontcourt control (Art. 30), full court only
  NARRATION_*          words JSON vs ball events and named players (see narration_vs_play)

  python3 -I tools/lab/qc/bb_checks.py --play lm2-right.json [--dump d.json] [--words words.json --edit-map plates-meta.json --map-play R]
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TEMPLATE = os.path.join(REPO, 'template')
SRC = 'bb_checks.py'

# ---- court geometry (metres, E2A play coordinates: x -7.5..7.5, y 0 at the endline, hoop at y 1.575)
SHOT_TYPES = {'shot', 'layup', 'dunk', 'floater', 'tip', 'hook', 'jumper'}
HALF_W = 7.5
HALF_L = 14.0
LANE_HALF_W = 2.45            # FIBA restricted area 4.9 m wide
LANE_Y = 5.8                  # free-throw line 5.8 m from the endline
HOOP = (0.0, 1.575)
# ---- tolerances (engineering; each is used in a note so the reader sees it)
SCREEN_CONTACT = 0.85         # centre distance that counts as screen contact (two torsos ~0.25 m radius + arms)
SCREEN_STILL = 0.6            # m/s: animation smoothing allowance for "stationary"
SCREEN_ERROR = 1.2            # m/s: clearly moving into the defender
SCREEN_TOO_CLOSE = 0.45
STATIC_SPEED = 0.15
STATIC_TURN = math.radians(15)
STATIC_WIN = 1.5
THREE_SEC_ERROR = 5.0           # s: beyond any count-start / reset ambiguity of a cut-in play


def X(cls, check, note, t0=0, t1=0, player=None, value=None, limit=None):
    return {'cls': cls, 'check': check, 'player': player, 't0': round(float(t0), 3), 't1': round(float(t1), 3),
            'value': value, 'limit': limit, 'note': note, 'source': SRC}


# ------------------------------------------------------------------ helpers
def arrays(D):
    fr = D['frames']
    t = np.array([f['t'] for f in fr], float)
    ids = list(fr[0]['P'].keys())
    P = {p: np.array([f['P'][p] for f in fr], float) for p in ids}
    holder = [f.get('h') for f in fr]
    fl = [f.get('fl') for f in fr]
    return t, P, holder, fl


def team(play, pid):
    for p in play.get('players', []):
        if p['id'] == pid:
            return p.get('team', pid[0])
    return pid[0]


def guards_map(play):
    return {p['id']: p.get('guards') for p in play.get('players', []) if p.get('guards')}


def role(play, pid):
    for p in play.get('players', []):
        if p['id'] == pid:
            return (p.get('role') or '')
    return ''


def speed(arr):
    return np.hypot(arr[:, 2], arr[:, 3])


def runs(mask):
    """[(i0, i1_exclusive)] of True runs"""
    out, i, n = [], 0, len(mask)
    while i < n:
        if mask[i]:
            j = i
            while j < n and mask[j]:
                j += 1
            out.append((i, j))
            i = j
        else:
            i += 1
    return out


def text_blob(play):
    """everything the author wrote about intent (roles, notes, marks, concept, claims), lower case"""
    parts = [str(play.get('concept') or ''), str(play.get('title') or ''), ' '.join(map(str, play.get('notes') or []))]
    parts += [p.get('role') or '' for p in play.get('players', [])]
    parts += list((play.get('marks') or {}).keys())
    parts += [c.get('says') or '' for c in play.get('claims') or []]
    return ' '.join(parts).lower()


def is_zone(play):
    z = play.get('zone')
    return bool(z) or bool(re.search(r'\bzone\b|\b2-3\b|\b3-2\b|\b1-3-1\b|\bmatch-?up\b', text_blob(play)))


def full_court(play, P):
    return play.get('court') == 'full' or any(float(a[:, 1].max()) > HALF_L + 0.5 for a in P.values())


def shot_windows(play):
    return [(b['t0'], b.get('t1', b['t0'] + 1.5) + 1.0) for b in play.get('ball', []) if b.get('type') in SHOT_TYPES]


def in_windows(t, wins):
    return any(a <= t <= b for a, b in wins)


# ------------------------------------------------------------------ 1. screens
def screens(play, D):
    """Infer screen contacts and test the screener. A contact is a screen when an offensive non-holder A comes within
    SCREEN_CONTACT of defender X who guards someone else (M), and M passes within 2.0 m of A within +/-1 s (the screen is
    used). Declared = a play mark with 'screen' within 0.8 s, a screens[] entry, or a claim naming A that says 'screen'."""
    t, P, holder, _ = arrays(D)
    G = guards_map(play)
    marks = play.get('marks') or {}
    blob = text_blob(play)
    smark = [v for k, v in marks.items() if 'screen' in k.lower() or 'pick' in k.lower()]
    claim_scr = {c.get('a') for c in play.get('claims') or [] if 'screen' in (c.get('says') or '').lower()}
    claim_scr |= {s for d in play.get('screens') or [] for s in d.get('screeners', [])}
    fps = 1.0 / max(1e-6, float(np.median(np.diff(t))))
    out, events = [], []
    offs = [p for p in P if team(play, p) == 'O']
    defs = [p for p in P if team(play, p) == 'X']
    for a in offs:
        for x in defs:
            m = G.get(x)
            if not m or m == a or m not in P:
                continue
            d = np.hypot(P[a][:, 0] - P[x][:, 0], P[a][:, 1] - P[x][:, 1])
            for i0, i1 in runs(d <= SCREEN_CONTACT):
                if i1 - i0 < max(2, int(0.2 * fps)):
                    continue
                if holder[i0] == a:
                    continue                      # a ball handler driving into a defender is a drive, not a screen
                w0, w1 = max(0, i0 - int(fps)), min(len(t), i1 + int(fps))
                dm = np.hypot(P[a][w0:w1, 0] - P[m][w0:w1, 0], P[a][w0:w1, 1] - P[m][w0:w1, 1]).min()
                if dm > 2.0:
                    continue
                # FIBA-relevant moment = when the screened defender's man uses the screen (closest approach to the screener)
                k = w0 + int(np.argmin(np.hypot(P[a][w0:w1, 0] - P[m][w0:w1, 0], P[a][w0:w1, 1] - P[m][w0:w1, 1])))
                k = min(max(k, i0), i1 - 1)
                tc = t[k]
                declared = (a in claim_scr) or any(abs(tc - v) <= 0.8 for v in smark)
                slip = bool(re.search(r'\bslip|\bghost|\bfake screen|\bflare\b', blob)) and declared
                h = max(1, int(0.1 * fps))
                v = float(np.median(speed(P[a])[max(i0, k - h):min(i1, k + h + 1)]))
                dmin = float(d[i0:i1].min())
                events.append({'screener': a, 'defender': x, 'user': m, 't': round(float(tc), 3), 'v': round(v, 2),
                               'declared': declared, 'min_d': round(dmin, 2)})
                if v > SCREEN_STILL and not slip:
                    cls = 'ERROR' if (declared and v > SCREEN_ERROR) else 'HEURISTIC'
                    out.append(X(cls, 'MOVING_SCREEN', f'{a} screens {x} (guarding {m}) moving {v:.2f} m/s when {m} uses the screen '
                                 f'(stationary <= {SCREEN_STILL}; ERROR > {SCREEN_ERROR} when the screen is declared; declared={declared}); '
                                 'FIBA Art. 33.7', tc, t[i1 - 1], a, round(v, 2), SCREEN_STILL))
                if dmin < SCREEN_TOO_CLOSE:
                    out.append(X('HEURISTIC', 'SCREEN_TOO_CLOSE', f'{a} set {dmin:.2f} m from {x} (centres; < {SCREEN_TOO_CLOSE} m '
                                 '= screen set into the body)', tc, t[i1 - 1], a, round(dmin, 2), SCREEN_TOO_CLOSE))
    return out, events


# ------------------------------------------------------------------ 2. positions
def bounds(play, D):
    t, P, holder, _ = arrays(D)
    L = 2 * HALF_L if full_court(play, P) else HALF_L
    inb = play.get('inbound') or {}
    inb_p, inb_t = inb.get('player'), float(inb.get('release', 0) or 0)
    fps = 1.0 / max(1e-6, float(np.median(np.diff(t))))
    out = []
    for p, a in P.items():
        beyond = np.maximum.reduce([np.abs(a[:, 0]) - HALF_W, -a[:, 1], a[:, 1] - L])  # metres beyond a line (>0 = outside)
        hold = np.array([h == p for h in holder])
        exempt = np.array([(p == inb_p and tt <= inb_t + 0.05) for tt in t])
        m = (beyond > 0.15) & hold & ~exempt
        for i0, i1 in runs(m):
            out.append(X('ERROR', 'OUT_OF_BOUNDS_HOLDER', f'{p} holds the ball {beyond[i0:i1].max():.2f} m beyond the boundary '
                         '(centre; > 0.15 m means a foot is on/over the line); FIBA Art. 23', t[i0], t[i1 - 1], p,
                         round(float(beyond[i0:i1].max()), 2), 0.15))
        m2 = (beyond > 0.5) & ~hold & ~exempt
        for i0, i1 in runs(m2):
            if (i1 - i0) / fps > 0.3:
                out.append(X('HEURISTIC', 'PLAYER_OUT_OF_BOUNDS', f'{p} {beyond[i0:i1].max():.2f} m out of bounds for '
                             f'{(i1 - i0) / fps:.2f} s without the ball', t[i0], t[i1 - 1], p, round(float(beyond[i0:i1].max()), 2), 0.5))
    return out


def stacked(play, D, dmax=1.0, tmin=1.0):
    t, P, _, _ = arrays(D)
    fps = 1.0 / max(1e-6, float(np.median(np.diff(t))))
    if re.search(r'\bstack|\bscreen the screener|\bstagger|\bdouble screen|\belevator|\bhandoff|\bhand-off|\bdho\b', text_blob(play)):
        return []   # stacks / staggers / hand-offs bring team-mates together on purpose
    offs = sorted(p for p in P if team(play, p) == 'O')
    out = []
    for i, a in enumerate(offs):
        for b in offs[i + 1:]:
            d = np.hypot(P[a][:, 0] - P[b][:, 0], P[a][:, 1] - P[b][:, 1])
            still = (speed(P[a]) < 0.5) & (speed(P[b]) < 0.5)
            for i0, i1 in runs((d < dmax) & still):
                if (i1 - i0) / fps >= tmin:
                    out.append(X('HEURISTIC', 'STACKED_SPOTS', f'{a} and {b} parked {d[i0:i1].min():.2f} m apart for '
                                 f'{(i1 - i0) / fps:.1f} s (spacing collapse; < {dmax} m, > {tmin} s)', t[i0], t[i1 - 1], f'{a}+{b}',
                                 round(float(d[i0:i1].min()), 2), dmax))
    return out


# spot regions: (name regex, test(x_abs, y) -> distance to the region in metres)
def _box(x0, x1, y0, y1):
    def f(ax, y):
        dx = max(x0 - ax, 0, ax - x1)
        dy = max(y0 - y, 0, y - y1)
        return math.hypot(dx, dy)
    return f


SPOTS = [  # order matters: more specific first
    (r'short corner', _box(2.5, 6.0, 0.0, 3.0)),
    (r'corner', _box(5.0, 7.5, 0.0, 3.2)),
    (r'high[- ]post|free[- ]throw line', _box(0.0, 2.5, 4.5, 7.0)),
    (r'low[- ]post|\bblock\b|\bpost\b', _box(1.2, 3.8, 0.3, 4.0)),
    (r'elbow', _box(1.2, 3.6, 4.4, 7.0)),
    (r'\bwing\b', _box(3.2, 7.5, 2.8, 9.0)),
    (r'\bslot\b', _box(1.0, 5.0, 5.8, 10.0)),
    (r'\btop\b|\bpoint\b|key top|\bhigh\b', _box(0.0, 3.2, 6.3, 12.5)),
]


def role_spot(r):
    s = r.lower().split(':')[0]
    s = re.split(r'[,;(]| then | to the | after ', s)[0]
    for pat, f in SPOTS:
        if re.search(pat, s):
            side = re.search(r'\b(left|right)\b', s)
            return pat, f, (side.group(1) if side else None)
    return None, None, None


def formation(play, D, at=None, tol=1.5):
    """FORMATION_OFF / FORMATION_SIDE at the formation time (mark 'setUp'/'align'/'set' if present, else t=0). Role text is
    parsed only up to the first ':' / comma (the rest describes the action, not the starting spot)."""
    t, P, _, _ = arrays(D)
    marks = play.get('marks') or {}
    if at is None:
        at = 0.0
        for k in ('formation', 'set', 'setUp', 'align'):
            if k in marks and marks[k] <= 1.0:
                at = float(marks[k])
                break
    i = int(np.argmin(np.abs(t - at)))
    out, checked = [], 0
    for p in P:
        if team(play, p) != 'O':
            continue
        r = role(play, p)
        pat, f, side = role_spot(r)
        if not f:
            continue
        checked += 1
        x, y = P[p][i, 0], P[p][i, 1]
        if y > HALF_L:                         # full court: mirror into the attacked half is not defined -> skip
            continue
        dd = np.array([f(abs(P[p][k, 0]), P[p][k, 1]) for k in range(len(t))])
        d = float(dd.min())                   # a role may name the spot the player goes TO: any time counts
        if d > tol:
            out.append(X('HEURISTIC', 'FORMATION_OFF', f'{p} role "{r[:50]}" names {pat.split("|")[0].strip(chr(92) + "b")} but '
                         f'never comes within {tol} m of that spot (closest {d:.1f} m; start ({x:.1f}, {y:.1f}))', t[i], t[-1], p,
                         round(d, 2), tol))
        if side and abs(x) > 1.0 and (side == 'left') != (x > 0):
            out.append(X('HEURISTIC', 'FORMATION_SIDE', f'{p} role says {side} but starts at x={x:.1f} (E2A convention from 859 '
                         'roles: left = +x, offence facing the basket)', t[i], t[i], p, round(float(x), 2)))
    return out, checked


# ------------------------------------------------------------------ 3. defence
STAY_RE = re.compile(r'stay|home|sag|zone|stunt|plug|hold|lock|deny the|fronts?\b|top-?lock|wall|protect|help side|helpside|'
                     r'nail|basket|rim', re.I)


def defender_static(play, D):
    """A defender who neither moves (< 0.15 m/s) nor turns (< 15 deg) for >= 1.5 s while BOTH the ball (holder moves or a
    pass flies) AND his own man move (> 1.5 m). Exempt: zone defence, roles that say stay / home / sag / help / protect ..."""
    t, P, holder, fl = arrays(D)
    G = guards_map(play)
    fps = 1.0 / max(1e-6, float(np.median(np.diff(t))))
    W = max(2, int(STATIC_WIN * fps))
    zone = is_zone(play)
    out, exempt = [], []
    bx = np.array([f['B'][0] for f in D['frames']])
    by = np.array([f['B'][1] for f in D['frames']])
    for x, m in G.items():
        if x not in P or m not in P:
            continue
        r = role(play, x)
        acts = ' '.join(json.dumps(a) for a in (play.get('actions') or {}).get(x, []) if isinstance(a, dict))
        if zone or STAY_RE.search(r) or re.search(r'stay|home|sag|zone', acts, re.I):
            exempt.append(x)
            continue
        sp = speed(P[x])
        fa = np.unwrap(P[x][:, 5])
        i = 0
        while i + W <= len(t):
            seg = slice(i, i + W)
            if sp[seg].max() < STATIC_SPEED and np.ptp(fa[seg]) < STATIC_TURN:
                man_move = float(np.hypot(np.ptp(P[m][seg, 0]), np.ptp(P[m][seg, 1])))
                ball_move = float(np.hypot(np.ptp(bx[seg]), np.ptp(by[seg])))
                if man_move > 1.5 and ball_move > 1.5:
                    j = i + W
                    while j < len(t) and sp[j] < STATIC_SPEED:
                        j += 1
                    out.append(X('HEURISTIC', 'DEFENDER_STATIC', f'{x} frozen (< {STATIC_SPEED} m/s, turns < 15 deg) for '
                                 f'{(j - i) / fps:.1f} s while {m} moves {man_move:.1f} m and the ball {ball_move:.1f} m', t[i], t[j - 1],
                                 x, round((j - i) / fps, 2), STATIC_WIN))
                    i = j
                    continue
            i += max(1, W // 4)
    return out, exempt


# ------------------------------------------------------------------ 4. rules
def three_seconds(play, D, limit=3.0):
    t, P, holder, fl = arrays(D)
    fps = 1.0 / max(1e-6, float(np.median(np.diff(t))))
    shots = shot_windows(play)
    out = []
    for p, a in P.items():
        if team(play, p) != 'O':
            continue
        inside = (np.abs(a[:, 0]) <= LANE_HALF_W) & (a[:, 1] <= LANE_Y) & (a[:, 1] >= 0)
        deep = (np.abs(a[:, 0]) <= LANE_HALF_W - 0.25) & (a[:, 1] <= LANE_Y - 0.25)
        live = np.array([not in_windows(tt, shots) and (fl[k] != 'shot') for k, tt in enumerate(t)])
        for i0, i1 in runs(inside & live):
            dur = (i1 - i0) / fps
            if dur <= limit:
                continue
            # FIBA 26.1.4: allowance for a player who is dribbling in to shoot / about to shoot -> the holder at the end
            if holder[min(i1, len(t) - 1)] == p or holder[i1 - 1] == p:
                cls, why = 'HEURISTIC', 'holder at the end of the count (Art. 26.1.4 allowance possible)'
            else:
                cls = 'ERROR' if deep[i0:i1].mean() > 0.9 and dur > THREE_SEC_ERROR else 'HEURISTIC'
                why = (f'deep in the lane > {THREE_SEC_ERROR} s: no timing ambiguity' if cls == 'ERROR' else 'count start / line contact uncertain')
            out.append(X(cls, 'THREE_SECONDS', f'{p} {dur:.2f} s in the restricted area with team control ({why}); FIBA Art. 26',
                         t[i0], t[i1 - 1], p, round(dur, 2), limit))
    return out


def backcourt(play, D):
    t, P, holder, fl = arrays(D)
    if not full_court(play, P):
        return [], False
    out, front = [], {}
    for k, h in enumerate(holder):
        if not h or team(play, h) != 'O':
            continue
        y = P[h][k, 1]
        if y < HALF_L - 0.15:
            front['O'] = True
        elif y > HALF_L + 0.15 and front.get('O'):
            out.append(X('ERROR', 'BACKCOURT', f'{h} holds the ball in the backcourt (y={y:.2f} > {HALF_L}) after the offence '
                         'controlled it in the frontcourt; FIBA Art. 30', t[k], t[k], h, round(float(y), 2), HALF_L))
            break
    return out, True


# ------------------------------------------------------------------ 5. narration vs play
NUM = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5}
COUNT_NOUNS = r'defenders?|shooters?|passes?|seconds?|players?|points?|steps?|options?|reads?|men|guys|feet|metres?|meters?|times?|ways?|of'
HYPO = re.compile(r"\b(if|would|could|don'?t|can'?t|won'?t|never|no|deny|difficult|hard|take away|takes away|without|stop|prevent|"
                  r"before|guess|instead|wants?|tries|try|until|or)\b", re.I)
EV = {
    'pass': re.compile(r'\b(pass(es|ed)?|kicks?( out)?|swings?|skips?|dumps?|hits|finds|feeds?|throws?)\b|\bball (goes|moves|swings) to\b', re.I),
    'shot': re.compile(r'\b(shoots?|shot|layup|lay-up|dunks?|scores?|knocks? down|buries|fires)\b', re.I),
    'drive': re.compile(r'\b(drives?|attacks? the (basket|rim|baseline|paint)|gets? downhill)\b', re.I),
    'screen': re.compile(r'\b(screens?|sets? a (screen|pick)|picks?)\b', re.I),
    'rotate': re.compile(r'\b(clos(es|e) out|recovers?|rotates?|leaves the|helps?|steps? up|slides?|drops?)\b', re.I),
}
DEST = {'corner': 'corner', 'wing': r'\bwing\b', 'top': r'\btop\b|\bpoint\b', 'post': r'post|block', 'elbow': 'elbow'}


def sentences(words):
    ws = [w for w in words if w.get('type', 'word') == 'word']
    S, cur = [], []
    for w in ws:
        cur.append(w)
        if re.search(r'[.!?;:,]$', w['text']):
            S.append(cur)
            cur = []
    if cur:
        S.append(cur)
    return [{'text': ' '.join(w['text'] for w in s), 't0': s[0]['start'], 't1': s[-1]['end']} for s in S]


def named_players(text):
    """capitalised number words / ids used as names ('Four pops', 'to Five', 'O3'), not counts ('two shooters')"""
    out = set()
    for m in re.finditer(r'\b([OX][1-5])\b', text):
        out.add(m.group(1))
    for m in re.finditer(r'\b(One|Two|Three|Four|Five)\b(?!\s+(%s)\b)' % COUNT_NOUNS, text):
        pre = text[:m.start()].rstrip()
        if m.start() == 0 or pre.endswith(('to', 'for', 'and', ',', '.')) or text[m.end():].lstrip()[:1].islower():
            out.add('O%d' % NUM[m.group(1).lower()])
    return out


def role_named(play, text):
    """a multi-word role phrase ('low man', 'on the ball') said in the sentence that appears in exactly ONE player's role"""
    out = set()
    low = text.lower()
    for ph in ('low man', 'on the ball', 'help side', 'point guard', 'roll man', 'the screener', 'the cutter'):
        if ph in low:
            who = [p['id'] for p in play.get('players', []) if ph in (p.get('role') or '').lower()]
            if len(who) == 1:
                out.add(who[0])
    return out


def time_mapper(edit_map, play_key):
    """video t -> list of play t, from plates-meta.json {'map':[{'edit':[a,b], 'play':'R', 'remap':[[u,p],...]}]} where u is
    the time inside the shot. Shots of another play are skipped."""
    segs = [s for s in edit_map.get('map', []) if (play_key is None or s.get('play') == play_key)]

    def f(tv):
        res = []
        for s in segs:
            a, b = s['edit']
            if a - 1e-6 <= tv <= b + 1e-6:
                u = tv - a
                R = s['remap']
                us, ps = [r[0] for r in R], [r[1] for r in R]
                res.append(float(np.interp(u, us, ps)))
        return res
    return f


def play_events(play, D):
    t, P, holder, fl = arrays(D)
    ev = []
    for b in play.get('ball', []):
        if b.get('type') == 'pass':
            ev.append({'kind': 'pass', 't0': b['t0'], 't1': b['t1'], 'players': {b['from'], b['to']}, 'to': b['to']})
        elif b.get('type') in SHOT_TYPES:
            ev.append({'kind': 'shot', 't0': b['t0'], 't1': b.get('t1', b['t0'] + 1), 'players': {b['player']}})
        elif b.get('type') == 'hold' and b.get('dribble'):
            p = b['player']
            i0, i1 = int(np.argmin(np.abs(t - b['from']))), int(np.argmin(np.abs(t - b['to'])))
            if i1 > i0:
                d0 = math.hypot(P[p][i0, 0] - HOOP[0], P[p][i0, 1] - HOOP[1])
                d1 = math.hypot(P[p][i1, 0] - HOOP[0], P[p][i1, 1] - HOOP[1])
                if d0 - d1 > 1.5 or (abs(P[p][i1, 0]) > 4 and P[p][i1, 1] < P[p][i0, 1] - 1.5):
                    ev.append({'kind': 'drive', 't0': b['from'], 't1': b['to'], 'players': {p}})
    fps = 1.0 / max(1e-6, float(np.median(np.diff(t))))
    W = max(2, int(fps))
    for p in P:
        if team(play, p) != 'X':
            continue
        for i in range(0, len(t) - W, max(1, W // 2)):
            if math.hypot(P[p][i + W, 0] - P[p][i, 0], P[p][i + W, 1] - P[p][i, 1]) >= 1.0:
                ev.append({'kind': 'rotate', 't0': t[i], 't1': t[i + W], 'players': {p}})
    _, sev = screens(play, D)
    for s in sev:
        ev.append({'kind': 'screen', 't0': s['t'] - 0.3, 't1': s['t'] + 0.6, 'players': {s['screener'], s['user']}})
    return ev


def spot_of(x, y):
    for name, pat in DEST.items():
        for rp, f in SPOTS:
            if re.search(pat, rp) or re.search(rp, name):
                if f(abs(x), y) <= 1.0:
                    return name
    return None


def narration_vs_play(play, D, words, mapper=None, win=1.5):
    """Each sentence that ASSERTS an event (pass / shot / drive / screen) must have that event in the play within +/- win s
    of the words (play time via `mapper`, identity if None). Hypothetical / negated / conditional sentences ('make the corner
    pass difficult', 'if he helps ...') are skipped and listed. A destination word ('to the corner') must match the receiver's
    spot at the catch; a named player ('Four pops', 'to Five') must take part in the event. All HEURISTIC: words are
    language, not geometry."""
    t, P, _, _ = arrays(D)
    evs = play_events(play, D)
    out, skipped, checked = [], [], 0
    for s in sentences(words):
        kinds = [k for k, rx in EV.items() if rx.search(s['text'])]
        if not kinds:
            continue
        if HYPO.search(s['text']):
            skipped.append(s['text'])
            continue
        tp = [s['t0'], s['t1']] if mapper is None else (mapper(s['t0']) + mapper(s['t1']))
        if not tp:
            skipped.append(s['text'] + ' (no play mapped at this video time)')
            continue
        lo, hi = min(tp) - win, max(tp) + win
        names = named_players(s['text']) | role_named(play, s['text'])
        for k in kinds:
            checked += 1
            hit = [e for e in evs if e['kind'] == k and e['t1'] >= lo and e['t0'] <= hi]
            if not hit:
                out.append(X('HEURISTIC', 'NARRATION_EVENT_MISSING', f'"{s["text"]}" says {k} but the play has no {k} between '
                             f'play t {lo:.2f}-{hi:.2f}', s['t0'], s['t1'], None, k))
                continue
            if k == 'pass':
                m = re.search(r'\bto the (corner|wing|top|post|elbow)\b|\b(corner|wing) pass\b', s['text'], re.I)
                if m:
                    want = (m.group(1) or m.group(2)).lower()
                    got = []
                    for e in hit:
                        i = int(np.argmin(np.abs(t - e['t1'])))
                        got.append(spot_of(P[e['to']][i, 0], P[e['to']][i, 1]))
                    if want not in got:
                        out.append(X('HEURISTIC', 'NARRATION_DEST_MISMATCH', f'"{s["text"]}" says the pass goes to the {want}; '
                                     f'receiver spot(s) at the catch: {got}', s['t0'], s['t1'], None, want))
            if names and not any(names & e['players'] for e in hit):
                out.append(X('HEURISTIC', 'NARRATION_PLAYER_MISMATCH', f'"{s["text"]}" names {sorted(names)} but the {k} '
                             f'involves {sorted(set().union(*[e["players"] for e in hit]))}', s['t0'], s['t1'], ','.join(sorted(names)), k))
    return out, {'checked_assertions': checked, 'skipped_hypothetical': skipped}


# ------------------------------------------------------------------ runner
def run_all(play, D, words=None, mapper=None):
    F, info = [], {}
    r, ev = screens(play, D)
    F += r
    info['screens_inferred'] = ev
    F += bounds(play, D)
    F += stacked(play, D)
    r, n = formation(play, D)
    F += r
    info['formation_roles_checked'] = n
    r, ex = defender_static(play, D)
    F += r
    info['defender_static_exempt'] = ex
    F += three_seconds(play, D)
    r, fc = backcourt(play, D)
    F += r
    info['backcourt_checked'] = fc
    if words is not None:
        r, ni = narration_vs_play(play, D, words, mapper)
        F += r
        info['narration'] = ni
        F.append(X('HUMAN', 'NARRATION_MEANING', 'a coach confirms that what the narrator says is what the play shows '
                   '(the automatic check only sees event words, destinations and player numbers)'))
    return F, info


def dump_play(play_path, out, hz=30):
    subprocess.run(['node', '--experimental-strip-types', 'scripts/dump-play-frames.mts', os.path.abspath(play_path), out, str(hz)],
                   cwd=TEMPLATE, check=True, capture_output=True)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--play', required=True)
    ap.add_argument('--dump')
    ap.add_argument('--words')
    ap.add_argument('--edit-map', help='plates-meta.json (video time -> play time)')
    ap.add_argument('--map-play', help='play key in the edit map (e.g. R)')
    ap.add_argument('--out')
    a = ap.parse_args()
    pp = a.play if os.path.exists(a.play) else os.path.join(TEMPLATE, 'tactical', 'plays', a.play + '.json')
    play = json.load(open(pp))
    dp = a.dump or dump_play(pp, os.path.join(tempfile.mkdtemp(prefix='bb_'), 'd.json'))
    D = json.load(open(dp))
    words = None
    if a.words:
        w = json.load(open(a.words))
        words = w['words'] if isinstance(w, dict) else w
    mapper = time_mapper(json.load(open(a.edit_map)), a.map_play) if a.edit_map else None
    F, info = run_all(play, D, words, mapper)
    rep = {'play': play.get('id'), 'findings': F, 'info': info,
           'counts': {c: sum(f['cls'] == c for f in F) for c in ('ERROR', 'HEURISTIC', 'HUMAN')}}
    if a.out:
        json.dump(rep, open(a.out, 'w'), indent=1, default=float)
    print(json.dumps({'play': rep['play'], 'counts': rep['counts']}))
    for f in F:
        print(f"{f['cls']:9s} {f['check']:24s} {f['t0']:6.2f} {f['player'] or '':8s} {f['note'][:150]}")
    sys.exit(1 if rep['counts']['ERROR'] else 0)


if __name__ == '__main__':
    main()
