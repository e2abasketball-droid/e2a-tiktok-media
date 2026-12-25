#!/usr/bin/env python3
"""E2AL-036 V3 (Graphics Engine V3 via the Learn bridge): props = V2 props (../e2al036.props.json, 13 Dec, QA C-036-1..4)
+ the text fixes below. Same voice take, same timing, same plays. Writes e2al036.gev2.props.json next to this file.

  python3 learn/episodes/E2AL-036/gev2/fix.py      (from template/)
"""
import json, os

D = os.path.dirname(os.path.abspath(__file__))
p = json.load(open(os.path.join(D, '..', 'e2al036.props.json')))
done = []


def cap(old, **kw):
    hits = [x for x in p['learn'] if x.get('type') == 'caption' and x.get("text") == old]
    assert len(hits) == 1, (old, len(hits))
    hits[0].update(kw)
    done.append(old)


# F-1 (rules, FIBA Art. 25.2.1.2): the pivot foot may leave the floor on a pass or a shot (it must not come back down before the
# release); it is a travel only when it lifts before the ball leaves the hand to START A DRIBBLE. The voice says "before the
# release"; the caption names which release, so voice and screen agree with the rule (no new voice).
cap('LIFT THE PIVOT FOOT BEFORE THE RELEASE: TRAVELING', text='PIVOT FOOT UP BEFORE THE DRIBBLE STARTS: TRAVELING')
# F-2 (text): chapter 8 caption repeated its own title as the sub-line ("1-3-1 HALF-COURT TRAP" / "The 1-3-1 Half-Court Trap",
# open since V2). The sub now says what the voice teaches at that moment (line 36: the chaser and the wing defender trap the wing).
cap('1-3-1 HALF-COURT TRAP', sub='The chaser and the wing defender trap the wing')


def shot(sid):
    hits = [x for x in p['episode']['shots'] if x.get('id') == sid]
    assert len(hits) == 1, sid
    return hits[0]


def floor_text(sid, old, **kw):
    hits = [o for o in shot(sid).get('ov3') or [] if o.get('type') == 'floorText' and o.get("text") == old]
    assert len(hits) == 1, (sid, old)
    hits[0].update(kw)
    done.append(sid + " " + old)


def pin(sid, old, **kw):
    hits = [o for o in shot(sid).get('screen') or [] if o.get('type') == 'pin' and o.get("text") == old]
    assert len(hits) == 1, (sid, old)
    hits[0].update(kw)
    done.append(sid + " " + old)


# F-3 (same rule as F-1): the red pin over the pivot foot said "PIVOT FOOT UP = TRAVEL" in general.
pin('04-pivot', 'PIVOT FOOT UP = TRAVEL', text='PIVOT UP BEFORE THE DRIBBLE = TRAVEL')
# F-4 (picture, new engine): the floor words sat where the gev2 court now has things. OUT OF BOUNDS (x -8.4, outside the
# sideline) falls under the bottom edge / legend bar of the 01-lines camera: moved just inside the red sideline, reading along
# it, clear of the trap at y 2-3. FRONTCOURT / BACKCOURT (x 0) were painted over the big centre-circle E2A logo of the gev2
# floor (gold text on the logo, unreadable): moved to x +3.3 (empty floor above the logo), each fully on its own side of the
# centre line (y 14).
# The caption THE LINES ARE OUT OF BOUNDS (35.6 s) covers that spot, so the floor words end just before it (same words).
floor_text('01-lines', 'OUT OF BOUNDS', at=[-6.9, 6.0], to=4.15)
floor_text('01-center', 'FRONTCOURT', at=[3.3, 12.0], size=0.55)
floor_text('01-center', 'BACKCOURT', at=[3.3, 16.0], size=0.55)

out = os.path.join(D, 'e2al036.gev2.props.json')
json.dump(p, open(out, 'w'), separators=(',', ':'))
print('fixes', len(done), '->', out)
