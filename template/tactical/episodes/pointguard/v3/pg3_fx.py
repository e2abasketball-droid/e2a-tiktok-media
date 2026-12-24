#!/usr/bin/env python3
"""E2A POINT GUARD VISION KIT (V003, reusable): thin wrappers that give the existing Tactical3D engine overlays the E2A V003
look and a common contract. Every element is computed PER FRAME by the engine from the real play (tracks, ball, marks):
nothing is a hand-placed line, so graphics stay glued to the floor and the players through cuts, freezes and camera moves.
`fr`/`to` are SHOT-local seconds (when the graphic is on screen); `t0`/`t1`/`pt` arguments are PLAY seconds (which part of
the real movement the graphic describes).

Colour code: GOLD = the ball handler / the advantage / the read we teach; BLUE_SOFT = the defender whose choice creates the
advantage (soft, never red: nobody made a mistake); WHITE = context. Use 1-2 per beat and remove each one once understood.

| kit name     | engine overlay | what it shows (data source)                                              | main parameters          |
|--------------|----------------|---------------------------------------------------------------------------|--------------------------|
| focus_ring   | ring (+edge)   | player focus ring under the real feet, navy border so it reads on wood   | size 0.85                |
| lock         | lockRing       | reticle that locks on a player (hook, catch of the open man)             | size 0.95                |
| def_mark     | ring           | soft blue / white marker under the defender who matters                  | size 0.8                 |
| vision       | focusArc       | short floor arcs from the handler to the players he reads (NOT eye data) | targets [[pt, id], ...]  |
| help_arrow   | arrow3d        | the helper's REAL route (play t0..t1), soft blue, drawn in 0.35 s        | width 0.17               |
| space        | spaceReveal    | free space around a player, sized by the real nearest-defender distance  | minFree 1.2, maxR 1.3    |
| advantage    | numAdvantage   | local 3 v 2: rings on the declared attackers / defenders (+ area in B)   | style triangle / area    |
| pass_lane    | corridor       | passer -> catch-spot lane, width = real clearance, gone at the release   | dstT = catch play time   |
| trail        | ballTrail      | short fading streak behind the REAL ball in flight (one ball)            | len 0.3                  |
| hoop         | glow (hoop)    | small gold accent on the rim when the shot goes in                       | r 0.8                    |
| screen       | screen         | screen marker at the planted screener                                    | n 2, flat                |
| depth        | separation     | drop depth: thin live line ball handler <-> big (no metres shown)        | color WHITE              |
| roll_lane    | arrow3d        | roller's real route to the rim, consumed from his feet as he runs        | consume, width 0.2       |
| route        | route          | thin white trail of a player's real path                                  | width 0.1                |
| motion       | motionTrail    | change of pace: short floor ribbon of the real last 0.5 s                 | len 0.5                  |
| contain      | focusArc       | containment arc under the defender toward his man                         | -                        |
| glow         | glow           | soft floor glow (fx B only)                                               | r, strength              |
"""

GOLD, WHITE, NAVY = '#C9A24D', '#FFFFFF', '#0B1C3D'
BLUE_SOFT = '#8DB2F0'
r3 = lambda x: round(float(x), 3)


def _t(o, fr, to):
    o['from'], o['to'] = r3(max(0.0, fr)), r3(to)
    return o


def focus_ring(p, fr, to, size=0.85, gold=True):
    return _t({'type': 'ring', 'player': p, 'size': size, 'color': GOLD if gold else WHITE, 'edge': True}, fr, to)


def lock(p, fr, to, size=0.95, color=GOLD):
    return _t({'type': 'lockRing', 'player': p, 'size': size, 'color': color}, fr, to)


def def_mark(p, fr, to, white=False, size=0.8):
    return _t({'type': 'ring', 'player': p, 'size': size, 'color': WHITE if white else BLUE_SOFT, 'edge': True}, fr, to)


def vision(p, targets, fr, to, color=GOLD):
    return _t({'type': 'focusArc', 'player': p, 'targets': [[r3(a), b] for a, b in targets], 'color': color}, fr, to)


def help_arrow(p, t0, t1, fr, to, color=BLUE_SOFT):
    return _t({'type': 'arrow3d', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'width': 0.17, 'draw': 0.35}, fr, to)


def space(p, defenders, fr, to, minFree=1.2, maxR=1.3):
    return _t({'type': 'spaceReveal', 'player': p, 'defenders': defenders, 'minFree': minFree, 'maxR': maxR}, fr, to)


def advantage(att, dfn, fr, to, area=False):
    return _t({'type': 'numAdvantage', 'attackers': att, 'defenders': dfn, 'style': 'area' if area else 'triangle',
               'green': GOLD, 'red': BLUE_SOFT, 'links': False, 'at': {'rings': 0.0, 'def': 0.15, 'area': 0.3}}, fr, to)


def pass_lane(src, dst, dstT, t1, defenders, fr, to):
    return _t({'type': 'corridor', 'src': src, 'dst': dst, 'dstT': r3(dstT), 't': r3(t1), 't1': r3(t1), 'defenders': defenders}, fr, to)


def trail(fr, to, ln=0.3):
    return _t({'type': 'ballTrail', 'len': ln}, fr, to)


def hoop(fr, to, color=GOLD):
    return _t({'type': 'glow', 'at': [0.0, 1.575], 'hoop': True, 'r': 0.8, 'color': color, 'strength': 0.7}, fr, min(to, fr + 1.2))


def screen(p, fr, to):
    return _t({'type': 'screen', 'player': p, 'n': 2, 'flat': True}, fr, to)


def depth(a, b, fr, to, color=WHITE):
    return _t({'type': 'separation', 'a': a, 'b': b, 'color': color}, fr, to)


def roll_lane(p, t0, t1, fr, to, color=GOLD):
    return _t({'type': 'arrow3d', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'width': 0.2, 'draw': 0.35, 'consume': True}, fr, to)


def route(p, t0, t1, fr, to, color=WHITE):
    return _t({'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': False, 'trail': True, 'width': 0.1,
               'decay': 30.0}, fr, to)


def motion(p, fr, to, color=GOLD):
    return _t({'type': 'motionTrail', 'player': p, 'len': 0.5, 'color': color}, fr, to)


def contain(d, man, fr, to, color=GOLD):
    return _t({'type': 'focusArc', 'player': d, 'targets': [[0.0, man]], 'color': color}, fr, to)


def glow(p, fr, to, r=1.0, strength=0.5, color=GOLD):
    return _t({'type': 'glow', 'player': p, 'r': r, 'strength': strength, 'color': color}, fr, to)


def extra_b(shot):
    """fx B (more impact) = A + a soft floor glow under every gold focus ring and a ripple-free trail on the ball handler"""
    out = []
    for o in shot['ov3']:
        if o['type'] in ('ring', 'lockRing') and o.get('color') == GOLD:
            out.append(glow(o['player'], o['from'], o['to'], r=0.9, strength=0.45))
    return out
