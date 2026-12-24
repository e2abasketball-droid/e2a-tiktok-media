"""BALL / possession STATE MACHINE. Every frame of a clip has exactly one state and at most one owner.

  none          nobody has it, ball live (fumble, airball, tip)       rim / board   touching the ring / the glass
  controlled    in the hand(s) of the owner, not dribbling             rebound       free ball coming off ring or glass to a catcher
  dribble_down  live dribble, from the top of the hand contact to the floor (push + free fall)
  dribble_up    live dribble, from the floor to the top of the next hand contact (free flight up + absorbing)
  pass          free flight released by a passer                       reception     first 0.15 s in the catcher's hands (absorbing)
  shot          free flight released by a shooter                      dead          after a make, a whistle or out of bounds
"""
import numpy as np

from gev2.ball.common import G, R, RIM, board_gap, hands, ring_gap, rle
from gev2.ball.dribble import detect_floors

STATES = ('none', 'controlled', 'dribble_down', 'dribble_up', 'pass', 'reception', 'shot', 'rim', 'board', 'rebound', 'dead')
OWNED = ('controlled', 'dribble_down', 'dribble_up', 'reception')
FREE = ('none', 'pass', 'shot', 'rebound', 'dead')

# state: (allowed next states, entry condition, exit condition)
MACHINE = {
    'none': (('controlled', 'reception', 'dribble_down', 'rebound', 'rim', 'board', 'dead'), 'no hand on the ball, ball live', 'a hand gains it, it reaches iron or glass, or it goes dead'),
    'controlled': (('dribble_down', 'pass', 'shot', 'none', 'reception', 'dead'), 'palm of the owner on the ball', 'pushed to the floor, released (pass / shot), handed over (reception by another player) or lost'),
    'dribble_down': (('dribble_up', 'controlled', 'pass', 'none'), 'ball going down from the owner\'s hand', 'floor contact, or gathered before the floor'),
    'dribble_up': (('dribble_down', 'controlled', 'pass', 'shot', 'none'), 'floor contact of a dribble', 'pushed down again, picked up, released from the hand or lost'),
    'pass': (('reception', 'none', 'rim', 'board', 'dead'), 'left the hands of a passer', 'touched by a hand, deflected, or out'),
    'reception': (('controlled', 'dribble_down', 'pass', 'shot', 'none'), 'palm of the catcher on an arriving ball', 'absorbed (0.15 s), pushed, passed on, shot or fumbled'),
    'shot': (('rim', 'board', 'dead', 'none', 'rebound'), 'left the hand(s) of a shooter toward the ring', 'iron, glass, through the ring (dead) or airball'),
    'rim': (('board', 'shot', 'none', 'rebound', 'dead'), 'ball surface on the ring', 'leaves the iron'),
    'board': (('rim', 'shot', 'none', 'rebound', 'dead'), 'ball surface on the glass', 'leaves the glass'),
    'rebound': (('controlled', 'reception', 'none', 'rim', 'board', 'dead'), 'free after iron or glass, a catcher under it', 'secured by a hand or lost'),
    'dead': (('controlled', 'reception'), 'after a make, a whistle, out of bounds', 'put in play again'),
}
CATCH_S = 0.15


def state_at(r, f):
    v = None
    for i, x in r or []:
        if i > f:
            break
        v = x
    return v


def expand(r, n):
    out = np.array([None] * n, object)
    for i, x in r or []:
        out[i:] = x
    return out


def check(states, owners):
    """structural check: known state in every frame, owner only (and always) in owned states, allowed transitions, one owner
    change only through pass / rebound / reception / loose ball. Returns [(frame, code, text)]"""
    bad = []
    for f, (s, o) in enumerate(zip(states, owners)):
        if s not in MACHINE:
            bad.append((f, 'NO_STATE', f'frame without a valid state: {s!r}'))
            continue
        if s in OWNED and o is None:
            bad.append((f, 'NO_OWNER', f'{s} without an owner'))
        if s not in OWNED and o is not None:
            bad.append((f, 'OWNER_IN_FLIGHT', f'{s} still owned by {o}'))
        if f == 0 or states[f - 1] not in MACHINE:
            continue
        p, po = states[f - 1], owners[f - 1]
        if s != p and s not in MACHINE[p][0]:
            bad.append((f, 'ILLEGAL_TRANSITION', f'{p} -> {s}'))
        if o != po and o is not None and po is not None and not (p in ('controlled', 'dribble_up') and s == 'reception'):
            bad.append((f, 'OWNER_JUMP', f'{po} -> {o} without a pass, a rebound or a loose ball ({p} -> {s})'))
    return bad


def palm_gaps(A, pid, X=None, H=None):
    h = H or hands(A, pid)
    X = A.ball.pos if X is None else X
    return {s: np.linalg.norm(h[s].palm - X, axis=1) - R for s in 'LR'}


def label(A, H=None, contact=0.045):
    """derives state and owner of every frame from the file alone (holder / flight lists, ball path, hands): used for files
    without `ball.state` (the V3.3 bakes) and to cross-check the ones that have it"""
    n, fps, X = A.n, A.fps, A.ball.pos
    hold, fl = expand(A.ball.holder_rle, n), expand(A.ball.flight_rle, n)
    st, ow = np.array(['none'] * n, object), np.array([None] * n, object)
    i = 0
    after = None            # last flight kind
    made = False
    while i < n:
        j = i
        while j < n and hold[j] == hold[i] and fl[j] == fl[i]:
            j += 1
        o, f = hold[i], fl[i]
        if f:
            st[i:j] = 'pass' if f == 'pass' else 'rebound' if f == 'reb' else 'shot'
            after = f
            if f != 'pass':
                k = i + np.where(ring_gap(X[i:j]) < 0.01)[0]
                st[k[k > i + 3]] = 'rim' if len(k) else st[i]
                e = X[min(j, n - 1)]
                made = bool(np.hypot(*(e - RIM)[:2]) < 0.2 and 2.6 < e[2] < 3.4)
        elif o:
            ow[i:j] = o
            st[i:j] = 'controlled'
            if after in ('pass', 'reb', 'shot') and i and hold[i - 1] is None:
                st[i:min(j, i + int(round(CATCH_S * fps)))] = 'reception'
            fls = detect_floors(X[:, 2], fps, i, j - 1)
            if fls:
                g = palm_gaps(A, o, None, H(o) if H else None)
                on = np.minimum(g['L'], g['R']) < contact
                k = [int(round(x * fps)) for x in fls]
                a = i + int(np.argmax(X[i:k[0] + 1, 2]))
                st[a:k[0]] = 'dribble_down'
                for p, q in zip(k, k[1:]):
                    m = p + int(np.argmax(X[p:q + 1, 2]))
                    st[p:m], st[m:q] = 'dribble_up', 'dribble_down'
                e = k[-1]
                c = next((x for x in range(e + 2, j) if on[x]), j)
                st[e:c] = 'dribble_up'
            after = None
        else:
            st[i:j] = 'dead' if made else 'none'
        i = j
    return st, ow


def contact_context(A, states, owners, tol=0.05, H=None):
    """entry conditions that can be measured: hand on the ball when `controlled` / `reception` starts, ball on the floor when
    `dribble_up` starts, iron / glass when `rim` / `board` starts, hand on the ball just before `pass` / `shot`"""
    X, fps, bad, cache = A.ball.pos, A.fps, [], {}

    def gap(pid):
        if pid not in cache:
            g = palm_gaps(A, pid, None, H(pid) if H else None)
            cache[pid] = np.minimum(g['L'], g['R'])
        return cache[pid]
    for f in range(1, A.n):
        s, p, o = states[f], states[f - 1], owners[f]
        if s == p and o == owners[f - 1]:
            continue
        w = slice(max(0, f - 2), min(A.n, f + 3))
        if s in ('controlled', 'reception') and o and gap(o)[w].min() > tol:
            bad.append((f, 'ENTRY', f'{s} by {o} starts with the ball {gap(o)[w].min() * 100:.0f} cm from the palm'))
        if s == 'dribble_up' and X[w, 2].min() > R + 0.06:
            bad.append((f, 'ENTRY', f'dribble_up starts {X[w, 2].min() - R:.2f} m above the floor'))
        if s in ('pass', 'shot') and owners[f - 1] and gap(owners[f - 1])[w].min() > tol:
            bad.append((f, 'ENTRY', f'{s} released {gap(owners[f - 1])[w].min() * 100:.0f} cm away from the palm of {owners[f - 1]}'))
        if s == 'rim' and ring_gap(X[w]).min() > 0.05:
            bad.append((f, 'ENTRY', 'rim contact away from the ring'))
        if s == 'board' and board_gap(X[w]).min() > 0.06:
            bad.append((f, 'ENTRY', 'board contact away from the glass'))
    return bad


def segments(states, owners, fps):
    r = rle(list(zip(states, owners)))
    n = len(states)
    return [{'state': s, 'owner': o, 't0': round(i / fps, 3), 't1': round((r[k + 1][0] if k + 1 < len(r) else n - 1) / fps, 3)} for k, (i, (s, o)) in enumerate(r)]


__all__ = ['STATES', 'MACHINE', 'OWNED', 'FREE', 'check', 'label', 'contact_context', 'state_at', 'expand', 'segments', 'palm_gaps', 'G']
