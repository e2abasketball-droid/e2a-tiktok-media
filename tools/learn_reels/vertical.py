"""9:16 reel edit template: a reel plan + reel-time narration words -> Tactical3D episode props ({"episode": ...}).

The basketball is NOT re-authored: every beat reuses one shot of the master (its validated play JSON, its play-time remap
and a max-2 subset of its ov3 overlays). What changes for mobile:
  * MOBILE-FIRST camera (Visual System V2, template/tactical/episodes/ti/v2/v2_lib.mcam): basket at the top (yaw 0),
    candidate C2 (pitch 38) or C3 (pitch 18), fitted with tactical_framing.fit_orbit on the beat's focus players at the
    beat's play times + the rim, inside the mobile safe box (title band top, caption band bottom, IG action rail right),
    with a gentle push-in (start 6 % wider).
  * one title / chip per beat (one visual idea at a time), hook title already on screen at frame 0, end card (question +
    CTA + 2026 logo) on the last beat.
  * word-timed caption blocks (tools/learn_reels/subtitles.py), one global voice/mix track, no SFX, autoSfx off.
Beats are anchored on narration phrases (first words of the beat, matched in the reel words), so the cut follows the take.

Plan format (template/learn/reels/<slug>/plan.json):
  {"slug", "episode": 9, "title", "voice": "learn-reels/<slug>/mix.final.wav", "end_card": {"lines": [...], "gold": [1]},
   "beats": [{"id", "anchor": "Help too early", "shot": "04-early", "start": 0.0 (master shot-local s), "speed": 1.0,
              "focus": ["O1", "X2"], "cam": "C2"|"C3", "keep": ["ring", "passDash"], "title": ["TOO EARLY"], "accent": "red",
              "chip": "...", "chip_tone": "gold"}]}
"""
import json
import math
import os
import re
import sys

from . import masters as M
from . import subtitles as SUB

sys.path.insert(0, os.path.join(M.REPO, 'template', 'scripts'))
from tactical_framing import body_pts, fit_orbit, project  # noqa: E402

ASPECT = 1080 / 1920
SAFE = (0.05, 0.11, 0.17, 0.21)      # left, right (IG action rail), top (title band), bottom (captions at y~1610)
RIM3 = [(0.0, 1.575, 3.05), (0.0, 1.2, 3.6)]
CAMS = {'C2': (0, 38, 38), 'C3': (0, 18, 40), 'C1': (-30, 40, 44)}
GOLD, RED, WHITE = '#C9A24D', '#E5483A', '#FFFFFF'
TITLE_Y, TITLE_SIZE, CHIP_Y = 150, 92, 300
SUB_Y = 1610
END_CARD_S = 2.6
# which master overlays explain a read best (first = kept first); markers are identification, not tactical
KEEP_PRIORITY = ['openSpace', 'covLink', 'closeout', 'shotWindow', 'defSep', 'passLane', 'route', 'passDash', 'ring',
                 'protect', 'tether', 'groupBand', 'zoneLinks', 'trapZone', 'lockRing', 'deny', 'screen', 'pin', 'floorText', 'prevMarks']
MAX_TACTICAL = 2
r3 = lambda x: round(float(x), 3)


# ------------------------------------------------------------------ time maps
def remap_at(rm, t):
    """piecewise-linear [[a, b], ...] evaluated at a (clamped)"""
    if t <= rm[0][0]:
        return rm[0][1]
    for (a0, b0), (a1, b1) in zip(rm, rm[1:]):
        if a0 <= t <= a1:
            return b0 + (b1 - b0) * (t - a0) / max(1e-9, a1 - a0)
    return rm[-1][1]


MIN_SPEED, MAX_SPEED = 0.45, 1.0


def beat_remap(master_shot, play_dur, d, play_from=None, play_to=None):
    """reel beat-local time [0, d] -> play time. The master's slow teaching remap (long holds) is NOT copied: the beat
    plays the same play-time window the master shot showed ([min, max] of its remap, or play_from / play_to) at a
    human speed in [MIN_SPEED, MAX_SPEED]; too long a window is cut at MAX_SPEED, too short a window is extended forward
    (the play is validated over its whole duration) and then holds its last frame."""
    pts = [b for _, b in master_shot['remap']]
    p0 = min(pts) if play_from is None else play_from
    p1 = max(pts) if play_to is None else play_to
    sp = (p1 - p0) / d
    if sp > MAX_SPEED:
        return [[0.0, r3(p0)], [r3(d), r3(p0 + d * MAX_SPEED)]]
    if sp >= MIN_SPEED:
        return [[0.0, r3(p0)], [r3(d), r3(p1)]]
    p1 = min(play_dur, max(p1, p0 + MIN_SPEED * d))
    if (p1 - p0) / d >= MIN_SPEED - 1e-6:
        return [[0.0, r3(p0)], [r3(d), r3(p1)]]
    t = (p1 - p0) / MIN_SPEED
    if t < 0.05:
        return [[0.0, r3(p0)], [r3(d), r3(p0)]]
    return [[0.0, r3(p0)], [r3(t), r3(p1)], [r3(d), r3(p1)]]


def inv_remap(rm, pt):
    """first beat time at which the remap reaches play time pt (clamped to the beat)"""
    if pt <= rm[0][1]:
        return rm[0][0]
    for (a0, b0), (a1, b1) in zip(rm, rm[1:]):
        if b0 <= pt <= b1 and b1 > b0:
            return a0 + (a1 - a0) * (pt - b0) / (b1 - b0)
    return None          # never reached inside the beat


def play_speeds(rm):
    return [round((b1 - b0) / max(1e-9, a1 - a0), 3) for (a0, b0), (a1, b1) in zip(rm, rm[1:])]


# ------------------------------------------------------------------ camera
def pos(play, pid, t):
    tr = play['tracks'][pid]
    if t <= tr[0][0]:
        return tr[0][1], tr[0][2]
    for a, b in zip(tr, tr[1:]):
        if b[0] >= t:
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u
    return tr[-1][1], tr[-1][2]


def px_height(cam, play, ids, ts):
    hs = []
    for t in ts:
        for i in ids:
            x, y = pos(play, i, t)
            a = project(cam, (x, y, 0.0), ASPECT)
            b = project(cam, (x, y, 1.95), ASPECT)
            hs.append(abs(b[1] - a[1]) / 2 * 1920)
    return round(sum(hs) / max(1, len(hs)), 1)


def fit_cam(play, ids, ts, cam='C2', safe=SAFE, dmax=40):
    yaw, pitch, fov = CAMS[cam]
    pts = [p for t in ts for i in ids for p in body_pts(pos(play, i, t))] + RIM3
    return {'type': 'orbit', **fit_orbit(pts, yaw, pitch, fov, ASPECT, safe=safe, dmin=6.0, dmax=dmax, z=0.6)}


def camera_keys(play, ids, rm, d, cam='C2', push=0.06):
    ts = sorted({r3(remap_at(rm, d * k / 6)) for k in range(7)})
    end = fit_cam(play, ids, ts, cam)
    start = dict(end, dist=r3(end['dist'] * (1 + push)))
    end['dist'] = r3(end['dist'])
    end['target'] = [r3(v) for v in end['target']]
    start['target'] = list(end['target'])
    return [{'at': 0.0, 'rig': start, 'ease': 'inOut'}, {'at': r3(d), 'rig': end, 'ease': 'linear'}], px_height(end, play, ids, ts)


def auto_focus(play, shot_ov3, rm, extra=()):
    """players the beat is about: everyone named by the reused overlays + the ball players of the played window
    (holders, passers, receivers, shooters) + the nearest defender of each of those attackers"""
    ids = []
    for o in shot_ov3:
        if o.get('type') in M.ID_OVERLAYS:
            continue
        for k in ('player', 'src', 'dst', 'a', 'b', 'defender', 'shooter', 'handler', 'screener'):
            if isinstance(o.get(k), str):
                ids.append(o[k])
        for k in ('ids', 'players', 'defenders'):
            if isinstance(o.get(k), list):
                ids += [x for x in o[k] if isinstance(x, str)]
    p0, p1 = rm[0][1], max(b for _, b in rm)
    for b in play.get('ball', []) or []:
        t0 = b.get('t0', b.get('from', 0))
        t1 = b.get('t1', b.get('to', 1e9))
        if t1 < p0 or t0 > p1:
            continue
        for k in ('player', 'from', 'to'):
            if isinstance(b.get(k), str):
                ids.append(b[k])
    ids += list(extra)
    known = {p['id']: p['team'] for p in play['players']}
    ids = [i for i in dict.fromkeys(ids) if i in known]
    tm = (p0 + p1) / 2
    for i in list(ids):
        if known[i] == 'O':
            x, y = pos(play, i, tm)
            ds = sorted((math.hypot(x - pos(play, j, tm)[0], y - pos(play, j, tm)[1]), j) for j, t in known.items() if t != 'O')
            if ds and ds[0][1] not in ids:
                ids.append(ds[0][1])
    return ids or list(known)


# ------------------------------------------------------------------ overlays
def pick_overlays(master_shot, rm, d, keep=None):
    """markers (all) + at most MAX_TACTICAL tactical overlays of the master shot, re-timed to the beat: the master
    visibility start (shot-local) -> play time (master remap) -> beat time (inverse of the beat remap). Tactical
    overlays then stay until the end of the beat (one idea per beat, no flicker between abutting overlays)."""
    out, tac = [], []
    mrm = master_shot['remap']
    for o in master_shot.get('ov3', []):
        o2 = json.loads(json.dumps(o))
        if o['type'] in M.ID_OVERLAYS:
            o2['from'], o2['to'] = -0.6, r3(d + 0.6)
            out.append(o2)
            continue
        fr = o.get('from', 0.0)
        lt = -0.6 if fr <= 0.05 else inv_remap(rm, remap_at(mrm, fr))
        if lt is None or lt > d - 0.8:      # not reached inside the beat: show it over the last 2 s
            lt = max(0.0, d - 2.0)
        o2['from'] = r3(lt)
        o2['to'] = r3(d + 0.6)
        tac.append(o2)
    order = keep or KEEP_PRIORITY
    rank = lambda o: (order.index(o['type']) if o['type'] in order else 99, o['from'])
    tac = [o for o in tac if not keep or o['type'] in keep]
    tac.sort(key=rank)
    return out + tac[:MAX_TACTICAL]


def max_concurrent(ov3):
    """max number of tactical overlays visible at the same time (QC: <= 2)"""
    ev = []
    for o in ov3:
        if o['type'] in M.ID_OVERLAYS:
            continue
        ev += [(o['from'], 1), (o['to'], -1)]
    cur = best = 0
    for _, v in sorted(ev, key=lambda e: (e[0], e[1])):
        cur += v
        best = max(best, cur)
    return best


# ------------------------------------------------------------------ screen graphics
def title(lines, fr, to, gold=(0,), accent=None, size=TITLE_SIZE, y=TITLE_Y, **kw):
    o = {'type': 'title', 'lines': list(lines), 'gold': list(gold), 'reveal': 'block', 'from': r3(fr), 'to': r3(to), 'y': y, 'size': size}
    if accent:
        o['accent'] = accent
    o.update(kw)
    return o


def chip(text, fr, to, tone='gold', y=CHIP_Y, size=50):
    return {'type': 'chip', 'text': text, 'tone': tone, 'align': 'center', 'size': size, 'from': r3(fr), 'to': r3(to), 'y': y, 'look': 'editorial'}


def logo(fr, to, y=1700, width=140):
    return {'type': 'logo', 'y': y, 'width': width, 'from': r3(fr), 'to': r3(to)}


# ------------------------------------------------------------------ anchors
def _n(s):
    return re.sub(r"[^a-z0-9']", '', s.lower())


def find_phrase(words, phrase, after=0):
    q = [_n(x) for x in phrase.split()]
    for i in range(after, len(words) - len(q) + 1):
        if [_n(words[i + k]['text']) for k in range(len(q))] == q:
            return i
    raise ValueError(f'anchor phrase not found in the take: {phrase!r}')


# ------------------------------------------------------------------ build
def build(plan, words, master_props):
    ep_m = master_props['episode']
    shots = {s['id']: s for s in ep_m['shots']}
    beats = plan['beats']
    t_end = r3(words[-1]['end'] + plan.get('end_card_s', END_CARD_S))
    idx, starts = 0, []
    for k, b in enumerate(beats):
        if k == 0:
            starts.append(0.0)
            continue
        idx = find_phrase(words, b['anchor'], idx)
        starts.append(r3(max(0.0, words[idx]['start'] - b.get('lead', 0.12))))
    shots_out, req, report = [], {}, []
    for k, b in enumerate(beats):
        at = starts[k]
        d = r3((starts[k + 1] if k + 1 < len(beats) else t_end) - at)
        ms = shots[b['shot']]
        play = ep_m['plays'][ms['play']]
        rm = beat_remap(ms, play['duration'], d, b.get('play_from'), b.get('play_to'))
        ov3 = pick_overlays(ms, rm, d, b.get('keep'))
        focus = b.get('focus') or auto_focus(play, ov3, rm, b.get('focus_add', ()))
        cam, px = camera_keys(play, focus, rm, d, b.get('cam', 'C2'))
        scr = []
        if b.get('title'):
            scr.append(title(b['title'], -0.6 if k == 0 else 0.0, d + (0.0 if k + 1 < len(beats) else 0.0), b.get('gold', [0]),
                             b.get('accent'), b.get('size', TITLE_SIZE), noIn=(k == 0)))
        if b.get('chip'):
            scr.append(chip(b['chip'], b.get('chip_from', 0.25), d, b.get('chip_tone', 'gold')))
        if k + 1 == len(beats) and plan.get('end_card'):
            ec = plan['end_card']
            t_q = r3(max(0.0, words[-1]['end'] - at - 0.2))
            for o in scr:      # the beat title gives way to the end-card question
                if o['type'] == 'title':
                    o['to'] = r3(min(o['to'], t_q))
            scr.append(title(ec['lines'], t_q, d + 0.6, ec.get('gold', [len(ec['lines']) - 1]), None, ec.get('size', 84), ec.get('y', 760), noOut=True))
            scr.append(chip(ec.get('cta', 'FOLLOW FOR MORE EUROPEAN BASKETBALL'), r3(t_q + 0.3), d + 0.6, 'white', 1560, 42))
            scr.append(logo(r3(t_q + 0.5), d + 0.6))
        s = {'id': b['id'], 'name': b.get('name', b['id']), 'at': r3(at), 'play': ms['play'], 'remap': rm, 'camera': cam,
             'ov3': ov3, 'screen': scr, 'sfx': []}
        if b.get('scrim_end') and k + 1 == len(beats):
            s['screen'].insert(0, {'type': 'scrim', 'opacity': 0.4, 'from': r3(max(0.0, words[-1]['end'] - at - 0.2)), 'to': r3(d + 0.6)})
        shots_out.append(s)
        req[b['id']] = {'ids': focus, 'from': 0.0, 'to': d}
        report.append({'beat': b['id'], 'master_shot': b['shot'], 'play': ms['play'], 'at': r3(at), 'dur': d, 'speeds': play_speeds(rm),
                       'cam': b.get('cam', 'C2'), 'focus': focus, 'player_px': px, 'tactical_overlays': [o['type'] for o in ov3 if o['type'] not in M.ID_OVERLAYS],
                       'max_concurrent_tactical': max_concurrent(ov3)})
    used = list(dict.fromkeys(s['play'] for s in shots_out))
    plays = {p: json.loads(json.dumps(ep_m['plays'][p])) for p in used}
    disp = [dict(w, text=SUB.display(w['text'])) for w in words]
    hide = [[r3(starts[-1] + max(0.0, words[-1]['end'] - starts[-1] - 0.2)), t_end]] if plan.get('end_card') else []
    ep = {'id': f"e2a-learn-reel-{plan['slug']}", 'title': plan['title'], 'fps': 30, 'voice': plan['voice'],
          'tail': r3(t_end - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': ep_m.get('env', 'cinema'),
          'athleteRenderer': ep_m.get('athleteRenderer', 'v33'), 'words': disp, 'subtitleGroups': SUB.groups(words),
          'subtitleBlock': True, 'subtitleCommas': True, 'subtitlePlate': True, 'subtitleY': SUB_Y, 'subtitleSize': 46,
          'subtitleHide': hide, 'keywords': plan.get('keywords', []), 'gradeBottom': 0.14, 'shots': shots_out, 'plays': plays}
    return {'episode': ep}, req, {'duration': t_end, 'frames': int(math.ceil(t_end * 30)), 'beats': report}
