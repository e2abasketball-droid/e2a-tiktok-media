#!/usr/bin/env python3
"""E2A LEARN - reusable DEFENSIVE ASSIGNMENT EXCHANGE overlays (additive, 2026-12-10, E2AL-060).

Reads a play written by scramkit.SCPlay (learnMeta.man, learnMeta.guardLog, learnMeta.exchange = {exchanges, calls}) and
returns Tactical3D overlay dicts for an episode edit. Every overlay carries PLAY times in 'pfrom' / 'pto' (the clip() helper
of the Learn gen scripts converts them to shot time through the remap), so the graphics stay locked to the action at any
playback speed (slow motion, freeze frames).

  links(pl, t, ...)            assignment connections (covLink defender -> his man) as they stand at play time t
  exchange_links(pl, ev, ...)  BEFORE (small on post = red mismatch link, init on out) and AFTER (init on post, small on out)
  exchange_arrows(pl, ev, ...) the two exchange routes (initiator in, small defender out), drawn as the players move
  call_pin(pl, ev, ...)        the 'SCRAM!' / 'SWITCH!' call bubble above the caller
  mismatch(pl, small, post)    the mismatch indicator: red link + BIG / SMALL pins
  entry_lane(post, passer)     the immediate scoring pass to protect (passLane, red = open, gold = protected)
  help_area(x, y)              a help area on the floor (soft disc)
  timing_chip(ev, g)           kwargs for the E2ALearn 'adv' card used as a timing chip (window open -> closed)

  from exchange_fx import links, exchange_links, exchange_arrows, call_pin, mismatch, entry_lane, help_area, timing_chip
"""
GOLD, WHITE, RED = '#C9A24D', '#FFFFFF', '#E5483A'
r3 = lambda x: round(float(x), 3)
E = lambda x, y: [r3(-x), r3(y)]          # coach frame (sx right, y from baseline) -> engine frame


def guard_at(pl, t):
    """{defender: attacker} at play time t (initial man assignments + the guard log)"""
    meta = pl.get('learnMeta', {})
    cur = dict(meta.get('man', {}))
    for g in sorted(meta.get('guardLog', []), key=lambda g: g['t']):
        if g['t'] <= t + 1e-6:
            cur[g['x']] = g['o']
    return cur


def exchanges(pl):
    return [e for e in pl.get('learnMeta', {}).get('exchange', {}).get('exchanges', []) if not e.get('before')]


def links(pl, t, pfrom, pto, ids=None, color=WHITE, hi=None, hi_color=GOLD):
    """assignment connections at play time t, shown pfrom -> pto (play times). hi = defenders drawn in hi_color"""
    out = []
    for x, o in sorted(guard_at(pl, t).items()):
        if ids and x not in ids:
            continue
        out.append({'type': 'covLink', 'a': x, 'b': o, 'color': hi_color if hi and x in hi else color, 'pfrom': r3(pfrom), 'pto': r3(pto)})
    return out


def exchange_links(pl, ev, before=0.9, after=1.4, color_before=RED, color_after=GOLD):
    """BEFORE: small -> post (the mismatch, red) and init -> out; AFTER (from each arrival): init -> post, small -> out"""
    t_go, ta, tsa = ev['t_go'], ev['t_arrive'], ev['t_small_arrive']
    return [
        {'type': 'covLink', 'a': ev['small'], 'b': ev['post'], 'color': color_before, 'pfrom': r3(t_go - before), 'pto': r3(ev['t_small_go'] + 0.15)},
        {'type': 'covLink', 'a': ev['init'], 'b': ev['out'], 'color': WHITE, 'pfrom': r3(t_go - before), 'pto': r3(t_go + 0.1)},
        {'type': 'covLink', 'a': ev['init'], 'b': ev['post'], 'color': color_after, 'pfrom': r3(ta - 0.05), 'pto': r3(ta + after)},
        {'type': 'covLink', 'a': ev['small'], 'b': ev['out'], 'color': color_after, 'pfrom': r3(tsa - 0.05), 'pto': r3(tsa + after)},
    ]


def exchange_arrows(pl, ev, color_init=GOLD, color_small=WHITE, hold=0.8):
    """the initiator's route in and the small defender's route out, drawn as they run (route 'consume')"""
    return [
        {'type': 'route', 'player': ev['init'], 't0': r3(ev['t_go']), 't1': r3(ev['t_arrive']), 'color': color_init, 'dashed': False,
         'consume': True, 'pfrom': r3(ev['t_go'] - 0.15), 'pto': r3(ev['t_arrive'] + hold)},
        {'type': 'route', 'player': ev['small'], 't0': r3(ev['t_small_go']), 't1': r3(ev['t_small_arrive']), 'color': color_small, 'dashed': True,
         'consume': True, 'pfrom': r3(ev['t_small_go'] - 0.1), 'pto': r3(ev['t_small_arrive'] + hold)},
    ]


def call_pin(pl, ev=None, text=None, dur=1.3, tone='gold', size=30, player=None, t=None):
    """the call bubble ('SCRAM!' by default) on the caller at the call time"""
    if ev is not None:
        player = player or ev['init']
        t = ev['t_call'] if t is None else t
        text = text or ('SWITCH!' if ev.get('pre') else 'SCRAM!')
    if t is None:
        return []
    return [{'type': 'pin', 'player': player, 'text': text, 'tone': tone, 'size': size, 'pfrom': r3(t - 0.05), 'pto': r3(t + dur)}]


def mismatch(small, post, pfrom, pto, big_label='BIG', small_label='SMALL', link=True):
    """mismatch indicator: red assignment link + BIG / SMALL pins (play times)"""
    out = [{'type': 'pin', 'player': post, 'text': big_label, 'tone': 'gold', 'size': 26, 'pfrom': r3(pfrom), 'pto': r3(pto)},
           {'type': 'pin', 'player': small, 'text': small_label, 'tone': 'red', 'size': 26, 'pfrom': r3(pfrom), 'pto': r3(pto), 'z': 0.0, 'dy': 78}]
    if link:
        out.append({'type': 'covLink', 'a': small, 'b': post, 'color': RED, 'pfrom': r3(pfrom), 'pto': r3(pto)})
    return out


def entry_lane(passer, post, pfrom, pto, open_=True):
    """the immediate scoring pass (passer -> post): red while it is open, gold when it is protected"""
    return [{'type': 'passLane', 'src': passer, 'dst': post, 'color': RED if open_ else GOLD, 'w': 1.4, 'pfrom': r3(pfrom), 'pto': r3(pto)}]


def help_area(x, y, pfrom, pto, r=1.3, color=GOLD):
    """a help area on the floor (coach coordinates)"""
    return [{'type': 'openSpace', 'at': E(x, y), 'r': r, 'color': color, 'pfrom': r3(pfrom), 'pto': r3(pto)}]


def timing_chip(g_from, g_to, g_gone=None, big='SCRAM', label='WINDOW OPEN', gone_label='TOO LATE'):
    """kwargs for the E2ALearn 'adv' card used as a timing chip (GLOBAL times): the bar depletes until g_gone, then turns
    red with gone_label. Use: item('adv', **timing_chip(a, b, gone))"""
    kw = {'fr': r3(g_from), 'to': r3(g_to), 'big': big, 'label': label}
    if g_gone is not None:
        kw.update(gone=r3(g_gone), goneLabel=gone_label)
    return kw


def full_exchange(pl, ev, call=True, arrows=True, links_=True):
    """the standard exchange package: call bubble + before/after links + arrows"""
    out = []
    if call and ev.get('called') and ev.get('t_call') is not None:
        out += call_pin(pl, ev)
    if links_:
        out += exchange_links(pl, ev)
    if arrows:
        out += exchange_arrows(pl, ev)
    return out


if __name__ == '__main__':
    import json, sys
    for f in sys.argv[1:]:
        pl = json.load(open(f))
        for ev in exchanges(pl):
            print(pl['id'], ev['kind'], len(full_exchange(pl, ev)), 'overlays')
