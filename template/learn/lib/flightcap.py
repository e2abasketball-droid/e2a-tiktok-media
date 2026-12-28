"""E2A Learn: PASS APEX CAP (2026-12-13, owner audit E2AL-006 S-HIGHPASS / SYS-2). Additive, opt-in, episode-called.

Why: the v33 renderer (src/t3d/realism-v3-3/motion33.ts flightAt) throws EVERY pass as a real gravity arc between the
body-derived release and catch points, so the apex is  z_mid + g T^2 / 8  (T = flight time). The play's `arc` is only
read by the legacy renderer: an overhead pass with arc 3.0 but 1.29 s of flight peaked at 3.63 m, a 1.83 s 'over the
first line' pass at 5.68 m (5-6 m 'moon balls' no coach throws against a press).

cap_flights(play) shortens every pass whose flight would peak above its authorised height:
  overhead -> its own `arc` (default 3.0 m; 3.4 for long passes / clear_lanes lobs; 3.6 only over the first line),
  chest / bounce / other -> `chest_cap` (3.0 m),
by moving the CATCH earlier (t1 = t0 + T_max): the release, the defence's reaction to it and everything the receiver
does after the catch keep their times (he simply catches a little earlier and holds). The hold that starts at the old
catch, the marks equal to it and the learnMeta steal catches move with it. Measure with learn/tools/apex_v33_audit.mts.
"""
import math

G = 9.81
# mean height of the release + catch points (measured on E2AL-006 v33 renders: overhead 1.57-1.59 m, chest 1.29 m),
# rounded UP so the cap holds with a small margin
Z_MID = {'overhead': 1.66, 'chest': 1.36, 'bounce': 1.36}


def t_max(apex, style):
    z = Z_MID.get(style, 1.36)
    return math.sqrt(max(0.05, 8.0 * (apex - z) / G))


def cap_flights(play, chest_cap=3.0, overhead_default=3.0, margin=0.04, extra_marks=None, min_fl=0.35):
    """edit the play DICT in place (after ball_rules). Returns [(index, old_t1, new_t1, target)] of the changed passes.
    `extra_marks` = another marks dict to keep in step (e.g. the plays-index record)."""
    out = []
    ball = play['ball']
    for i, e in enumerate(ball):
        if e.get('type') != 'pass' or e.get('style') in ('handoff', 'bounce'):
            continue
        style = e.get('style', 'chest')
        target = (e.get('arc') or overhead_default) if style == 'overhead' else chest_cap
        T = e['t1'] - e['t0']
        Tm = max(min_fl, t_max(target - margin, style))
        if T <= Tm + 1e-3:
            continue
        old, new = e['t1'], round(e['t0'] + Tm, 3)
        e['t1'] = new
        e['apexCap'] = round(target, 2)
        for h in ball[i + 1:]:
            if h.get('type') == 'hold' and abs(h['from'] - old) < 1e-6:
                h['from'] = new
                break
        for marks in (play.get('marks') or {}, extra_marks or {}):
            for k, v in list(marks.items()):
                if isinstance(v, (int, float)) and abs(v - old) < 1e-6:
                    marks[k] = new
        for ev in (play.get('learnMeta') or {}).get('events', []):
            if ev.get('type') == 'steal' and abs(ev.get('catch', -1) - old) < 1e-6:
                ev['catch'] = new
        out.append((i, old, new, target))
    return out
