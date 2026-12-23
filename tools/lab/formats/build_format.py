#!/usr/bin/env python3
"""E2A Innovation Lab S2 (formatsA): reusable FORMAT BUILDER -> props for the FormatReel composition.

Three new content formats, one command each (silent prototypes: on-screen English text, E2A minimal white subtitles, Anton titles):
  iq          "BASKETBALL IQ - What would you do?": freeze at the decision, 3 options, countdown, each option's consequence
              (tools/lab/research/decision_sim.py v3 ranking + explain-why), then the best read plays out (the play's own continuation)
  wrongright  "WRONG vs RIGHT": shared prefix shown once, the wrong execution, freeze + rewind (MG2 CorrectWrong), the right one;
              the defender at fault is DETECTED (largest deviation between the two plays) and is the only red element
  three       "ONE PLAY, THREE OUTCOMES": one PnR, three coverages (bbintel branches.py plays); shared setup shown once (prefix proof)

Owner rules enforced here (tests: tools/tests/test_lab_formats.py): hook 0-4 s, the same overhead framing for every case (one view
window computed over all plays of the episode), sequential comparisons only (no split screen), <= 2 tactical overlays at once,
red only on the defender at fault, closing question, 12-25 s.

  python3 -I tools/lab/formats/build_format.py --format iq --play horns-rp-b-stay-v3 --t 7.4 --out /tmp/iq.json
  python3 -I tools/lab/formats/build_format.py --format wrongright --out /tmp/wr.json   (default pair: LM_PAIR = lab-lm-wrong-v4 / -right-v4)
  python3 -I tools/lab/formats/build_format.py --format three --plays lab-s2-pnr-drop,lab-s2-pnr-switch,lab-s2-pnr-blitz --out /tmp/e.json
  add --validate (ball suite per play, 60 Hz) and/or --render OUT.mp4 (FormatReel, under /tmp/lab/render.lock, concurrency 2).
"""
import argparse
import json
import math
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel_layout as RL  # noqa: E402  (layout + label placement + text-collision / safe-area check)

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
TOOLS = os.path.dirname(LAB)
REPO = os.path.dirname(TOOLS)
TEMPLATE = os.path.join(REPO, 'template')
PLAYS = os.path.join(TEMPLATE, 'tactical', 'plays')
CHROME = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'
LOCK = '/tmp/lab/render.lock'
CACHE = '/tmp/lab/formatsA/dumps'
RIM = (0.0, 1.575)
FPS = 30
MAX_OVERLAYS = 2
DUR_RANGE = (12.0, 25.0)
HOOK_MAX = 4.0
TACTICAL = {'ring', 'lane', 'tape', 'arrow', 'shot'}
# THE LAST MAN demo pair = the clean lmpair plays (tools/lab/lmpair, gates PASS). The old lab-lm-wrong-v2 / lab-lm-right-v3 fail the
# standard gates (PIPELINE_P10.md) and are no longer the default anywhere in the formats (formatskin 2026-12-21).
LM_PAIR = ('lab-lm-wrong-v4', 'lab-lm-right-v4')


# ------------------------------------------------------------------------------------------------ data
def load_play(pid):
    return json.load(open(os.path.join(PLAYS, f'{pid}.json')))


def dump(pid, hz=FPS):
    """engine frames (template/scripts/dump-play-frames.mts), cached per play file mtime"""
    path = os.path.join(PLAYS, f'{pid}.json')
    os.makedirs(CACHE, exist_ok=True)
    out = os.path.join(CACHE, f'{pid}.{hz}.{int(os.path.getmtime(path))}.json')
    if not os.path.exists(out):
        subprocess.run(['node', '--experimental-strip-types', 'scripts/dump-play-frames.mts', path, out, str(hz)],
                       cwd=TEMPLATE, check=True, capture_output=True)
    return json.load(open(out))['frames']


def frame_at(frames, t):
    return min(frames, key=lambda f: abs(f['t'] - t))


def pos(frames, pid, t):
    p = frame_at(frames, t)['P'][pid]
    return (p[0], p[1])


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


# ------------------------------------------------------------------------------------------------ analysis (pure)
def view_window(frame_sets, margin=1.3, lo=8.5, hi=12.0, t0=0.0, t1=1e9):
    """ONE overhead framing for the whole episode: the court is shown from the endline (basket up) to ymax (metres),
    computed over every play shown in [t0, t1] (play seconds)."""
    ym = 0.0
    for frames in frame_sets:
        for f in frames:
            if not t0 - 1e-6 <= f['t'] <= t1 + 1e-6:
                continue
            for v in f['P'].values():
                ym = max(ym, v[1])
    return round(min(hi, max(lo, ym + margin)), 2)


def divergence(fa, fb, tol=0.05):
    """first time (s) at which any player differs by more than tol metres between two plays (None = identical)"""
    for a, b in zip(fa, fb):
        for pid, v in a['P'].items():
            w = b['P'].get(pid)
            if w and math.hypot(v[0] - w[0], v[1] - w[1]) > tol:
                return round(a['t'], 3)
    return None


def prefix_max_diff(frame_sets, T):
    """max position difference (m) between all plays up to T (shared-prefix proof, as bbintel branches.prefix_identical)"""
    worst = 0.0
    for fr in zip(*frame_sets):
        if fr[0]['t'] > T - 1e-6:
            break
        for f in fr[1:]:
            for pid, v in fr[0]['P'].items():
                w = f['P'][pid]
                worst = max(worst, abs(v[0] - w[0]), abs(v[1] - w[1]))
    return worst


def fault_defender(fa, fb, t0, t1):
    """defender whose path differs most between the wrong (fa) and right (fb) play in [t0, t1] -> (id, mean dev m, per-defender)"""
    acc = {}
    n = 0
    for a, b in zip(fa, fb):
        if a['t'] < t0 or a['t'] > t1:
            continue
        n += 1
        for pid, v in a['P'].items():
            if pid.startswith('X') and pid in b['P']:
                w = b['P'][pid]
                acc[pid] = acc.get(pid, 0.0) + math.hypot(v[0] - w[0], v[1] - w[1])
    if not n:
        return None, 0.0, {}
    dev = {k: round(v / n, 3) for k, v in acc.items()}
    who = max(dev, key=dev.get)
    return who, dev[who], dev


def first_faulty_defender(fa, fb, thr=0.8, after=0.0):
    """the defender who leaves his path in the other play FIRST (by thr metres) -> (id, time); the consequences
    (later rotations of other defenders) do not count as the fault"""
    best = (None, None)
    for pid in fa[0]['P']:
        if not pid.startswith('X') or pid not in fb[0]['P']:
            continue
        t = deviation_time(fa, fb, pid, thr, after)
        if t is not None and (best[1] is None or t < best[1]):
            best = (pid, t)
    return best


def sync_metrics(fa, fb, before, tol=0.05):
    """sync point + the two prefix numbers, with names that say what they measure (formatskin fix):
      sync_t                     latest time <= before at which every player matches in both plays within tol (the compare clips
                                 start here, so the rewind lands on the same picture)
      max_diff_to_sync_m         max player distance between the two plays over [0, sync_t]: what the shared hook claims is identical
      max_diff_to_error_onset_m  max over [0, before] (before = the fault's 0.3 m deviation onset): includes the divergence AFTER the
                                 sync point, so it is NOT a prefix-identity number (this is what the old max_diff_before_sync_m was)
      identical_until_t          last frame of the leading run where every player matches within 1 mm (the exact fork)"""
    sync, to_sync, worst, ident, run = 0.0, 0.0, 0.0, 0.0, True
    for a, b in zip(fa, fb):
        if a['t'] > before + 1e-6:
            break
        m = max(dist(v, b['P'][k]) for k, v in a['P'].items() if k in b['P'])
        worst = max(worst, m)
        run = run and m <= 1e-3
        if run:
            ident = round(a['t'], 3)
        if m <= tol:
            sync, to_sync = round(a['t'], 3), worst
    return {'sync_t': sync, 'max_diff_to_sync_m': round(to_sync, 3), 'max_diff_to_error_onset_m': round(worst, 3),
            'error_onset_t': round(before, 3), 'identical_until_t': ident}


def sync_point(fa, fb, before, tol=0.05):
    """-> (sync_t, max diff over [0, sync_t]) (see sync_metrics)"""
    m = sync_metrics(fa, fb, before, tol)
    return m['sync_t'], m['max_diff_to_sync_m']


def deviation_time(fa, fb, who, thr=0.8, after=0.0):
    """first time the given player is thr metres away from his path in the other play"""
    for a, b in zip(fa, fb):
        if a['t'] >= after and dist(a['P'][who], b['P'][who]) > thr:
            return round(a['t'], 3)
    return None


def holder_changes(frames, after=0.0):
    """[(t, new holder)] after `after` (catches)"""
    out, last = [], None
    for f in frames:
        h = f.get('h')
        if h and h != last:
            if f['t'] > after and last is not None:
                out.append((round(f['t'], 3), h))
            last = h
    return out


def overlay_peak(overlays):
    """max number of TACTICAL overlays visible at the same time"""
    ev = []
    for o in overlays:
        if o['k'] in TACTICAL:
            ev += [(o['start'], 1), (o['end'], -1)]
    cur = peak = 0
    for _, d in sorted(ev, key=lambda e: (e[0], e[1])):
        cur += d
        peak = max(peak, cur)
    return peak


def check_rules(props, frames_of=None):
    """owner-rule checks on a built episode -> list of error strings (empty = OK). With frames_of (play id -> engine frames)
    the layout is checked too: labels covering players / each other / text, text outside the frame or in the reel UI."""
    err = []
    d = props['duration']
    if not DUR_RANGE[0] <= d <= DUR_RANGE[1]:
        err.append(f'DURATION {d} s outside {DUR_RANGE}')
    hook = [t for t in props['titles'] if t.get('role') == 'hook']
    if not hook or hook[0]['start'] > 0.01 or hook[0]['end'] > HOOK_MAX + 1e-6:
        err.append('HOOK missing or not inside 0-4 s')
    if not any(t.get('role') == 'question' and t['end'] >= d - 0.05 for t in props['titles']):
        err.append('CLOSING QUESTION missing at the end')
    allov = list(props['overlays'])
    cmp_ = props.get('compare')
    if cmp_:
        for side in ('wrong', 'right'):
            allov += cmp_[side]['overlays']
    for scope in [props['overlays']] + ([cmp_['wrong']['overlays'], cmp_['right']['overlays']] if cmp_ else []):
        if overlay_peak(scope) > MAX_OVERLAYS:
            err.append(f'OVERLAYS {overlay_peak(scope)} at once (max {MAX_OVERLAYS})')
    fault = props['meta'].get('fault')
    for o in allov:
        if o.get('tone') == 'red' and not (o['k'] == 'ring' and o.get('who') == fault and str(fault).startswith('X')):
            err.append(f"RED used on {o.get('who')} ({o['k']}): red only on the defender at fault")
    if props.get('split'):
        err.append('SPLIT SCREEN not allowed')
    for c in props['captions']:
        if len(c['text']) > 84:
            err.append(f"CAPTION too long ({len(c['text'])} chars): {c['text'][:40]}")
    if frames_of is not None and props.get('plays'):
        err += RL.text_collisions(props, frames_of)
    return err


def finalize(props):
    """layout (board fills the space down to the text stack) + label placement (pills clear players, pills and text)"""
    props['layout'] = RL.layout_of(props)
    RL.place_labels(props, dump)
    return props


# ------------------------------------------------------------------------------------------------ text helpers
def num(pid):
    return pid[1:] if pid.startswith('O') else pid


def short_reason(o):
    """decision_sim v3 option -> (card tag, one caption line), plain English, no invented numbers (all from `why`)"""
    w = o['why']
    if o['id'] == 'shoot':
        st = w.get('status', 'contested')
        zone = {'three': 'three', 'mid': 'mid-range jumper', 'short': 'short jumper', 'rim': 'finish'}.get(w.get('zone'), 'shot')
        if 'nearest' in w:
            return st.upper(), f"{w['nearest']} is {w['d']:.1f} m away: a {st} {zone}."   # same rounding as the on-screen tape (x.x M)
        return st.upper(), f"A {st} {zone}."
    if o['id'] == 'drive':
        st = w.get('status', 'contested')
        helpers = w.get('helpers') or []
        if st == 'open' and helpers:
            first = min(helpers, key=lambda h: w['help_arrival_s'][h])
            return 'HELP ARRIVES', f"Open lane, but {first} helps in {w['help_arrival_s'][first]} s."
        if 'by' in w:
            return st.upper(), f"Drive lane {st}: {w['by']} is {w['clearance']} m off the line."
        return st.upper(), f'Drive lane {st}.'
    r = o['id'].split(':')[1]
    lane = w.get('lane', 'closed')
    rs = w.get('receiver_shot') or {}
    rd = w.get('receiver_drive') or {}
    if w.get('receiver_best') == 'shoot':
        zone = {'three': 'three', 'mid': 'mid-range shot', 'short': 'short shot', 'rim': 'finish at the rim'}.get(rs.get('zone'), 'shot')
        then = f"{rs.get('status', 'contested')} {zone}"
    else:
        then = f"{rd.get('status', 'contested')} drive"
    if lane == 'available':
        return 'LANE OPEN', f"Lane open. {num(r)} catches it: {then}."
    tag = {'threatened': 'LANE THREATENED', 'interceptable': 'CAN BE PICKED OFF', 'closed': 'LANE CLOSED'}.get(lane, lane.upper())
    by = w.get('by')
    return tag, (f"{by} is in the lane. Even on the catch: {then}." if by else f"Lane {lane}: {then}.")


def default_label(oid):
    if oid == 'shoot':
        return 'SHOOT IT'
    if oid == 'drive':
        return 'DRIVE'
    return f'PASS TO {num(oid.split(":")[1])}'


def outcome_text(title):
    """'... drop: X5 drops, X1 goes over the screen -> pull-up' -> ('DROP', 'X5 drops, X1 goes over the screen', 'PULL-UP JUMPER')"""
    tail = title.split('—')[-1].strip()
    cov, _, rest = tail.partition(':')
    desc, _, out = rest.partition('->')
    names = {'pull-up': 'PULL-UP JUMPER', 'post-finish': 'POST FINISH ON THE SWITCH', 'kick-out': 'KICK-OUT THREE',
             'roll': 'ROLL TO THE RIM', 'kick-out three': 'KICK-OUT THREE'}
    o = out.strip().lower()
    return cov.strip().upper(), desc.strip(), names.get(o, o.upper())


def x_ids(text):
    import re
    return list(dict.fromkeys(re.findall(r'\bX[1-5]\b', text)))


# ------------------------------------------------------------------------------------------------ builders
def base_props(fmt, eid, plays, ymax):
    return {'format': fmt, 'id': eid, 'fps': FPS, 'duration': 0, 'view': {'ymax': ymax},
            'plays': {p: load_play(p) for p in plays}, 'plates': [], 'overlays': [], 'titles': [], 'captions': [],
            'cards': [], 'countdown': [], 'fx': [], 'lowerThirds': [], 'compare': None, 'meta': {'plays': list(plays)}}


def build_iq(play, t, options=None, labels=None, hook=None, setup=None, question=None, lesson=None, expect=None, eid=None):
    sys.path.insert(0, os.path.join(LAB, 'research'))
    import decision_sim as ds
    ds.MODEL = ds.MODEL_NAMES['v3']
    pj = load_play(play)
    frames = dump(play)
    ranked = ds.options(pj, frame_at(frames, t))
    if not ranked:
        raise SystemExit(f'no ball holder at t={t} in {play}')
    best = ranked[0]
    if expect and best['id'] != expect:
        raise SystemExit(f'decision_sim v3 top = {best["id"]}, coached answer = {expect}: not a valid IQ question')
    byid = {o['id']: o for o in ranked}
    if options:
        chosen = [byid[o] for o in options]
        if best['id'] not in options:
            raise SystemExit(f'the best read {best["id"]} must be one of the options')
    else:  # best + the two most "tempting" alternatives of a different kind
        chosen = [best] + [o for o in ranked[1:] if o['id'] != best['id']][:2]
    holder = frame_at(frames, t)['h']
    labels = labels or {}
    letters = 'ABC'
    p = base_props('iq', eid or f'iq-{play}', [play], view_window([frames], t0=max(0.0, t - 3.6)))
    end_t = pj['marks'].get('make') or pj['marks'].get('finish') or pj['marks'].get('end') or pj['duration']
    end_t = min(pj['duration'], end_t + 0.4)
    H, Q0, CD = 3.6, 3.6, 5.2
    T0 = max(0.0, t - H)
    p['plates'].append({'start': 0, 'end': H, 'play': play, 't0': round(T0, 3), 't1': t})
    p['titles'].append({'start': 0, 'end': H, 'role': 'hook', 'kicker': 'BASKETBALL IQ', 'text': hook or 'WHAT WOULD YOU DO?'})
    p['captions'].append({'start': 0.3, 'end': H, 'text': setup or f'{num(holder)} has the ball. Watch the defence.'})
    focus = [holder] + [o['id'].split(':')[1] for o in chosen if o['id'].startswith('pass:')]
    QE = CD + 3.2                       # options + countdown 3-2-1
    CONS = 2.6                          # each wrong option's consequence
    alts = [o for o in chosen if o['id'] != best['id']]
    RV = QE + CONS * len(alts)
    cont = max(1.6, min(3.0, end_t - t))
    END = RV + 1.3 + cont
    CLOSE = 2.6
    D = round(END + CLOSE, 2)
    p['plates'].append({'start': H, 'end': RV + 1.3, 'play': play, 't0': t, 't1': t, 'dim': 0.55, 'focus': focus})
    p['plates'].append({'start': RV + 1.3, 'end': END, 'play': play, 't0': t, 't1': round(t + cont, 3)})
    p['plates'].append({'start': END, 'end': D, 'play': play, 't0': round(t + cont, 3), 't1': round(t + cont, 3), 'dim': 0.35})
    p['overlays'].append({'k': 'ring', 'who': holder, 'tone': 'gold', 'label': 'YOU', 'start': Q0, 'end': RV})
    p['titles'].append({'start': Q0, 'end': RV, 'role': 'ask', 'text': 'WHAT WOULD YOU DO?'})
    items = [{'key': letters[i], 'id': o['id'], 'label': labels.get(o['id'], default_label(o['id']))} for i, o in enumerate(chosen)]
    hl = []

    def option_overlay(o, s, e, tone):
        if o['id'].startswith('pass:'):
            r = o['id'].split(':')[1]
            return {'k': 'lane', 'from': holder, 'to': r, 'status': 'open' if o['why'].get('lane') == 'available' else 'closed',
                    'by': o['why'].get('by'), 'tone': tone, 'start': s, 'end': e}
        if o['id'] == 'shoot':
            return {'k': 'tape', 'a': holder, 'b': o['why'].get('nearest'), 'tone': 'white', 'label': 'CONTEST', 'start': s, 'end': e}
        return {'k': 'arrow', 'who': holder, 'to': list(RIM), 'tone': tone, 'label': 'DRIVE', 'start': s, 'end': e}

    for j, o in enumerate(alts):
        s = QE + j * CONS
        tag, line = short_reason(o)
        i = chosen.index(o)
        hl.append({'start': s, 'end': s + CONS, 'index': i, 'tag': tag, 'tone': 'bad'})
        p['overlays'].append(option_overlay(o, s + 0.1, s + CONS - 0.1, 'white'))
        p['captions'].append({'start': s + 0.2, 'end': s + CONS, 'text': f'{letters[i]}: {line}'})
    ib = chosen.index(best)
    tag, line = short_reason(best)
    hl.append({'start': RV, 'end': END, 'index': ib, 'tag': 'BEST READ', 'tone': 'best'})
    p['overlays'].append(option_overlay(best, RV, RV + 1.3 + min(1.2, cont), 'gold'))
    p['overlays'].append({'k': 'ring', 'who': holder, 'tone': 'gold', 'label': 'BEST READ', 'start': RV, 'end': RV + 1.3})
    p['captions'].append({'start': RV + 0.1, 'end': END, 'text': line})
    p['titles'].append({'start': RV, 'end': END, 'role': 'reveal', 'kicker': 'THE BEST READ', 'text': items[ib]['label']})
    p['cards'].append({'start': Q0 + 0.2, 'end': END, 'items': items, 'highlight': hl})
    p['countdown'].append({'start': CD, 'n': 3})
    p['titles'].append({'start': END, 'end': D, 'role': 'question', 'text': question or 'WOULD YOU HAVE SEEN IT?'})
    if lesson:
        p['captions'].append({'start': END + 0.2, 'end': D, 'text': lesson})
    p['duration'] = D
    p['meta'].update({'decision_t': t, 'holder': holder, 'model': 'decision_sim v3 (coaching heuristic, REVIEW_REQUIRED)',
                      'ranking': [{'id': o['id'], 'value': o['value'], 'explain': o['explain']} for o in ranked],
                      'options': [o['id'] for o in chosen], 'best': best['id'], 'expect': expect, 'fault': None})
    return p


def build_wrongright(wrong, right, fault=None, hook=None, setup=None, wrong_label=None, right_label=None, wrong_caption=None,
                     right_caption=None, why=None, question=None, eid=None, slow=0.75, lesson=None):
    fa, fb = dump(wrong), dump(right)
    pw, pr = load_play(wrong), load_play(right)
    D0 = divergence(fa, fb)
    if D0 is None:
        raise SystemExit('the two plays are identical: nothing to compare')
    end_common = min(pw['duration'], pr['duration'])
    _, _, devs = fault_defender(fa, fb, D0, end_common)
    auto, E_auto = first_faulty_defender(fa, fb)
    who = fault or auto
    E = deviation_time(fa, fb, who, 0.8) or D0
    SM = sync_metrics(fa, fb, deviation_time(fa, fb, who, 0.3) or E)
    S = SM['sync_t']
    D0_first = D0
    D0 = S
    # the man the fault leaves open = first catch after the error in the wrong play
    catches = holder_changes(fa, E)
    rcv, tcatch = (catches[0][1], catches[0][0]) if catches else (None, None)
    p = base_props('wrongright', eid or f'wr-{wrong}', [wrong, right], view_window([fa, fb], t0=max(0.0, S - 2.8)))
    # hook = shared prefix shown ONCE (identical in both plays up to D0)
    t0 = max(0.0, D0 - 2.8)
    H = 3.2
    p['plates'].append({'start': 0, 'end': H, 'play': wrong, 't0': round(t0, 3), 't1': D0})
    p['titles'].append({'start': 0, 'end': H, 'role': 'hook', 'kicker': 'WRONG VS RIGHT', 'text': hook or f'WATCH {who}.'})
    p['captions'].append({'start': 0.3, 'end': H, 'text': setup or 'Same play. Same moment. Two decisions.'})
    w_end = min(pw['duration'], (tcatch or E) + 1.1)
    r_end = min(pr['duration'], (tcatch or E) + 1.9)
    wl = round((w_end - D0) / slow, 3)     # clip seconds (slow = play seconds per clip second)
    rl = round((r_end - D0) / slow, 3)
    wrong_clip = {'plates': [{'start': 0, 'end': wl, 'play': wrong, 't0': D0, 't1': round(w_end, 3)}], 'overlays': []}
    right_clip = {'plates': [{'start': 0, 'end': rl, 'play': right, 't0': D0, 't1': round(r_end, 3)}], 'overlays': []}
    eL = max(0.0, (E - D0) / slow - 0.2)
    wrong_clip['overlays'].append({'k': 'ring', 'who': who, 'tone': 'red', 'label': wrong_label or 'THE ERROR', 'start': eL, 'end': wl + 5})
    right_clip['overlays'].append({'k': 'ring', 'who': who, 'tone': 'gold', 'label': right_label or 'THE FIX', 'start': eL, 'end': rl + 1})
    if rcv:
        wrong_clip['overlays'].append({'k': 'tape', 'a': rcv, 'b': who, 'tone': 'white', 'label': 'OPEN', 'start': eL + 0.3, 'end': wl + 5})
        right_clip['overlays'].append({'k': 'tape', 'a': rcv, 'b': who, 'tone': 'gold', 'label': 'CLOSEOUT', 'start': max(0, (tcatch - D0) / slow - 0.9), 'end': rl + 1})
    hold, rew = 0.8, 0.55
    C0 = H
    rs = C0 + wl + hold + rew          # right clip starts (absolute)
    C1 = rs + rl
    CLOSE = 2.6
    D = round(C1 + CLOSE, 2)
    p['compare'] = {'start': C0, 'end': C1, 'wrong': wrong_clip, 'right': right_clip, 'switchAt': wl, 'hold': hold, 'rewind': rew,
                    'why': why or '', 'wrongLabel': 'WRONG', 'rightLabel': 'RIGHT'}
    p['captions'].append({'start': C0 + 0.2, 'end': C0 + wl + hold, 'text': wrong_caption or f'{who} moves too early.'})
    p['captions'].append({'start': rs + 0.2, 'end': C1, 'text': right_caption or f'{who} reads it and recovers.'})
    p['plates'].append({'start': C1, 'end': D, 'play': right, 't0': round(r_end, 3), 't1': round(r_end, 3), 'dim': 0.35})
    p['titles'].append({'start': C1, 'end': D, 'role': 'question', 'text': question or 'WHICH ONE ARE YOU?'})
    if lesson:
        p['captions'].append({'start': C1 + 0.2, 'end': D, 'text': lesson})
    p['duration'] = D
    p['meta'].update({'first_divergence_t': D0_first, 'sync_t': S, 'max_diff_to_sync_m': SM['max_diff_to_sync_m'],
                      'max_diff_to_error_onset_m': SM['max_diff_to_error_onset_m'], 'error_onset_t': SM['error_onset_t'],
                      'identical_until_t': SM['identical_until_t'],
                      'fault': who, 'fault_auto': auto,
                      'mean_defender_dev_m': devs,
                      'error_t': E, 'open_man': rcv, 'catch_t': tcatch})
    return p


def build_three(plays, hook=None, setup=None, question=None, eid=None, lesson=None):
    if len(plays) != 3:
        raise SystemExit('three: exactly 3 branch plays')
    pj = [load_play(p) for p in plays]
    fr = [dump(p) for p in plays]
    T = pj[0]['marks'].get('decision') or pj[0]['marks'].get('screen')
    if any(abs((q['marks'].get('decision') or -1) - T) > 1e-6 for q in pj):
        raise SystemExit('three: the branches do not share the same decision mark')
    diff = prefix_max_diff(fr, T)
    if diff > 1e-3:
        raise SystemExit(f'three: prefix not shared ({diff:.4f} m before {T} s)')
    p = base_props('three', eid or f'three-{plays[0]}', plays, view_window(fr))
    H = 3.4
    setup_txt = pj[0]['title'].split('—')[0].strip()
    p['plates'].append({'start': 0, 'end': 2.6, 'play': plays[0], 't0': 0, 't1': T})
    p['plates'].append({'start': 2.6, 'end': H, 'play': plays[0], 't0': T, 't1': T})
    p['titles'].append({'start': 0, 'end': H, 'role': 'hook', 'kicker': 'ONE PLAY · THREE OUTCOMES', 'text': hook or 'SAME SCREEN. THREE COVERAGES.'})
    p['captions'].append({'start': 0.3, 'end': H, 'text': setup or setup_txt})
    t = H
    BR, HOLD, REW = 4.5, 0.9, 0.5
    out = []
    for i, (pid, q) in enumerate(zip(plays, pj)):
        cov, desc, res = outcome_text(q['title'])
        end = min(q['duration'], (q['marks'].get('release') or q['duration']) + 0.7)
        if i:
            prev, pend = plays[i - 1], out[-1]['end_t']
            p['plates'].append({'start': t, 'end': t + REW, 'play': prev, 't0': pend, 't1': T})
            p['fx'].append({'k': 'rewind', 'start': t, 'end': t + REW})
            t += REW
        p['plates'].append({'start': t, 'end': t + BR, 'play': pid, 't0': T, 't1': round(end, 3)})
        p['plates'].append({'start': t + BR, 'end': t + BR + HOLD, 'play': pid, 't0': round(end, 3), 't1': round(end, 3)})
        p['lowerThirds'].append({'start': t, 'end': t + 1.9, 'kicker': f'COVERAGE {i + 1}/3', 'title': cov})
        xs = x_ids(desc)[:2]
        for x in xs:
            p['overlays'].append({'k': 'ring', 'who': x, 'tone': 'white', 'label': cov if x == xs[0] else '', 'start': t + 0.1, 'end': t + 2.4})
        p['captions'].append({'start': t + 1.9, 'end': t + BR - 0.1, 'text': desc[0].upper() + desc[1:] + '.'})
        p['titles'].append({'start': t + BR - 0.4, 'end': t + BR + HOLD, 'role': 'outcome', 'kicker': cov, 'text': res})
        out.append({'play': pid, 'coverage': cov, 'outcome': res, 'end_t': round(end, 3), 'rate': round((end - T) / BR, 3)})
        t += BR + HOLD
    CLOSE = 2.6
    last = out[-1]
    p['plates'].append({'start': t, 'end': t + CLOSE, 'play': plays[-1], 't0': last['end_t'], 't1': last['end_t'], 'dim': 0.35})
    p['titles'].append({'start': t, 'end': t + CLOSE, 'role': 'question', 'text': question or 'WHICH COVERAGE WOULD YOU CALL?'})
    if lesson:
        p['captions'].append({'start': t + 0.2, 'end': t + CLOSE, 'text': lesson})
    p['duration'] = round(t + CLOSE, 2)
    p['meta'].update({'decision_t': T, 'prefix_max_diff_m': round(diff, 6), 'branches': out, 'fault': None})
    return p


# ------------------------------------------------------------------------------------------------ validation / render
def validate_plays(pids):
    """ball suite (tools/lab/run_ball_suite.py results(): e2a_ball_control + Lab ext) per play at 60 Hz"""
    sys.path.insert(0, LAB)
    import run_ball_suite as rbs
    res = {}
    with tempfile.TemporaryDirectory() as td:
        for pid in pids:
            path = os.path.join(PLAYS, f'{pid}.json')
            dp = os.path.join(td, f'{pid}.json')
            subprocess.run(['node', '--experimental-strip-types', 'scripts/dump-play-frames.mts', path, dp, '60'],
                           cwd=TEMPLATE, check=True, capture_output=True)
            r = rbs.results(path, dp)
            res[pid] = {'pass': sum(1 for v in r.values() if v), 'total': len(r), 'fail': sorted(k for k, v in r.items() if not v)}
    return res


def write_spans(target, props):
    """QC spans sidecar next to `target` (X.mp4 / X.json -> X.spans.json) = `spans.py derive --format formatreel` (keys = play ids)"""
    sys.path.insert(0, os.path.join(LAB, 'qc'))
    import spans as SP
    return SP.write_sidecar(target, props, 'formatreel')


def render(props_path, out_mp4):
    os.makedirs('/tmp/lab', exist_ok=True)
    cmd = ['flock', LOCK, 'npx', 'remotion', 'render', 'src/lab/formats/entry.tsx', 'FormatReel', out_mp4, f'--props={props_path}',
           '--gl=swangle', '--concurrency=2', '--timeout=240000', f'--browser-executable={CHROME}', '--muted', '--log=error']
    rc = subprocess.run(cmd, cwd=TEMPLATE).returncode
    if rc == 0 and os.path.exists(out_mp4):
        write_spans(out_mp4, props_path)
    return rc


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--format', required=True, choices=['iq', 'wrongright', 'three'])
    ap.add_argument('--out', required=True, help='props JSON for FormatReel')
    ap.add_argument('--id')
    ap.add_argument('--play'); ap.add_argument('--t', type=float)
    ap.add_argument('--options', help='iq: comma list of decision_sim option ids (pass:O5,shoot,...)')
    ap.add_argument('--labels', help='iq: id=LABEL;id=LABEL')
    ap.add_argument('--expect', help='iq: coached answer; the build fails if decision_sim v3 disagrees')
    ap.add_argument('--wrong', default=LM_PAIR[0]); ap.add_argument('--right', default=LM_PAIR[1]); ap.add_argument('--fault')
    ap.add_argument('--wrong-label'); ap.add_argument('--right-label'); ap.add_argument('--wrong-caption'); ap.add_argument('--right-caption')
    ap.add_argument('--why')
    ap.add_argument('--plays')
    ap.add_argument('--hook'); ap.add_argument('--setup'); ap.add_argument('--question'); ap.add_argument('--lesson')
    ap.add_argument('--validate', action='store_true', help='ball suite per play (60 Hz)')
    ap.add_argument('--clean', action='store_true', help='text-free twin (no titles, captions, cards, labels, logo): cover / QC frames')
    ap.add_argument('--render', metavar='MP4')
    a = ap.parse_args(argv)
    if a.format == 'iq':
        labels = dict(kv.split('=', 1) for kv in a.labels.split(';')) if a.labels else None
        p = build_iq(a.play, a.t, a.options.split(',') if a.options else None, labels, a.hook, a.setup, a.question, a.lesson, a.expect, a.id)
    elif a.format == 'wrongright':
        p = build_wrongright(a.wrong, a.right, a.fault, a.hook, a.setup, a.wrong_label, a.right_label, a.wrong_caption, a.right_caption,
                             a.why, a.question, a.id, lesson=a.lesson)
    else:
        p = build_three(a.plays.split(','), a.hook, a.setup, a.question, a.id, lesson=a.lesson)
    finalize(p)
    if a.clean:
        p['clean'] = True
    errs = check_rules(p, dump)
    p['meta']['rule_errors'] = errs
    if a.validate:
        p['meta']['ball_suite'] = validate_plays(p['meta']['plays'])
    os.makedirs(os.path.dirname(os.path.abspath(a.out)) or '.', exist_ok=True)
    json.dump(p, open(a.out, 'w'))
    write_spans(a.out, p)
    summary = {k: v for k, v in p['meta'].items() if k not in ('ranking',)}
    print(json.dumps({'id': p['id'], 'duration': p['duration'], 'view': p['view'], **summary}, indent=1))
    if errs:
        print('RULE ERRORS:', *errs, sep='\n  ')
        return 1
    if a.validate and any(v['fail'] for v in p['meta']['ball_suite'].values()):
        print('BALL SUITE FAIL'); return 1
    if a.render:
        return render(os.path.abspath(a.out), os.path.abspath(a.render))
    return 0


if __name__ == '__main__':
    sys.exit(main())
