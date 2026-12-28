#!/usr/bin/env python3
"""E2A event-driven movement states (reusable; first used by the 2-1-2 zone V2, owner brief 2026-11-30 17:19Z).

Why: in a zone every defender HOLDS his area until a basketball event gives him a reason to move (the ball leaving a
passer's hands, a catch, a cut, a teammate leaving his spot). This module makes that explicit and checkable:

  1. EVENTS are derived from the ball timeline (never from a fixed frame): `events_from_ball(ball_events, offset)` turns
     every pass / shot / layup into <PASSER>_PASS_RELEASE, <RECEIVER>_CATCH, <SHOOTER>_SHOT_RELEASE ... in owner time.
  2. A player's STATE PLAN is a list of (state, trigger, delay, reason). The state starts at events[trigger] + delay
     (the reaction time) and lasts until the next state starts. `resolve()` returns [state, t0, t1, trigger, reason].
  3. Track authors place movement knots with `at(plan, state)` (the start time of that state), so a defender's first
     step is TIED to the event, not to a hand-typed time.
  4. `causes(plan)` turns the plan into the validator's declared defensive causes, and the canonical file stores the
     resolved plan, so the validator can check (a) nobody moves in a HOLD state (ZONE_HOLD, BALL_TRACK, SET) and
     (b) every movement onset happens inside a moving state that started after its trigger.

States (owner list): ZONE_HOLD, BALL_TRACK, PASS_RECOGNITION, LATERAL_ADJUSTMENT, CLOSEOUT, HELP_ROTATION, RECOVERY,
CUT_PREPARATION, CUT_ACCELERATION, CATCH_PREPARATION, PASS_RELEASE, SHOT_PREPARATION, SHOT_RELEASE, LANDING (+ SET and
RELOCATE for offensive players who hold a spot or drift to a new one).
"""

STATES = ("ZONE_HOLD", "BALL_TRACK", "PASS_RECOGNITION", "LATERAL_ADJUSTMENT", "CLOSEOUT", "HELP_ROTATION", "RECOVERY",
          "CUT_PREPARATION", "CUT_ACCELERATION", "CATCH_PREPARATION", "PASS_RELEASE", "SHOT_PREPARATION", "SHOT_RELEASE",
          "LANDING", "SET", "RELOCATE", "DRIBBLE",
          # defensive states (2-1-2 zone DEFENSE brief 2026-11-30 19:23Z); additive, earlier plays are unchanged
          "PASS_ANTICIPATION", "HELP_POSITION", "HIGH_POST_DENIAL", "LOW_POST_PROTECTION", "WEAK_SIDE_RIM_HELP",
          "CUTTER_COMMUNICATION", "SHOT_CONTEST", "BOX_OUT", "REBOUND", "CRASH")
# states in which the player keeps his spot: only stance / weight shifts, no meaningful displacement
HOLD_STATES = ("ZONE_HOLD", "BALL_TRACK", "PASS_RECOGNITION", "SET", "CATCH_PREPARATION", "SHOT_PREPARATION", "PASS_RELEASE")
HOLD_MAX_M = 0.30          # max displacement allowed inside one hold state
REACTION_MIN_S = 0.15      # a defender cannot react to an event faster than this


def events_from_ball(ball, offset, extra=None):
    """ball events (engine seconds) -> {EVENT_NAME: owner seconds}. A second pass by the same player gets _2."""
    ev = {}

    def put(name, t):
        k, n = name, 2
        while k in ev:
            k, n = f"{name}_{n}", n + 1
        ev[k] = round(t - offset, 3)

    for e in ball:
        if e["type"] == "pass":
            put(f"{e['from']}_PASS_RELEASE", e["t0"])
            put(f"{e['to']}_CATCH", e["t1"])
        elif e["type"] in ("shot", "layup"):
            put(f"{e['player']}_SHOT_RELEASE", e["t0"])
            put(f"{e['player']}_{'MAKE' if e.get('make', True) else 'MISS'}", e["t1"])
        elif e["type"] == "hold" and e.get("rebound"):
            put(f"{e['player']}_REBOUND_SECURED", e["from"])
    ev.update(extra or {})
    return ev


def resolve(plan, events, end):
    """plan: [(state, trigger, delay, reason)]; trigger is an event name or a number (owner seconds)."""
    rows = []
    for st, trig, delay, why in plan:
        assert st in STATES, st
        tt = events[trig] if isinstance(trig, str) else float(trig)
        rows.append([st, round(tt + delay, 3), None, trig if isinstance(trig, str) else "time", why, round(tt, 3)])
    rows.sort(key=lambda r: r[1])
    for a, b in zip(rows, rows[1:]):
        a[2] = b[1]
    rows[-1][2] = round(end, 3)
    return rows


def at(rows, state, n=1):
    """start time of the n-th occurrence of `state` in a resolved plan"""
    hits = [r for r in rows if r[0] == state]
    return hits[n - 1][1]


def causes(rows):
    """declared causes for the validator: one per state change after the first (the reason names the trigger)"""
    return [{"t": r[5], "cause": f"{r[3]}: {r[4]}", "state": r[0]} for r in rows]


def export(plans):
    """{pid: resolved rows} -> JSON-friendly dict for the canonical file"""
    return {pid: [{"state": r[0], "from": r[1], "to": r[2], "trigger": r[3], "trigger_t": r[5], "reason": r[4]} for r in rows] for pid, rows in plans.items()}
