"""Offline motion matching with global optimisation: the whole track is known, so a Viterbi pass over the full database finds the
cheapest sequence (contiguous playback at 0.83x / 1x / 1.17x is almost free; jumps cost pose distance + a constant)."""
import numpy as np
from scipy.ndimage import maximum_filter1d

from library import DEF, HANDL, HANDR, HOR
from mx import gauss, wrap
from query import tag_cost, tag_table

STEP = 6                      # decision step (60 fps frames): 0.1 s
SIG = np.array([0.13, 0.07, 0.13, 0.24, 0.42])     # metres per horizon (-0.25, 0.15, 0.3, 0.5, 0.8 s), rig units
SIGY = np.radians([22, 16, 22, 30, 42])
RATES = ((6, 0.0), (5, 0.012), (7, 0.012))
SLOW = ((3, 0.0), (-3, 0.0))     # half speed, forwards / backwards: only inside quasi-static frames (holds)


class Matcher:
    def __init__(self, lib):
        self.L = lib
        L = lib
        self.F = np.concatenate([(L.tr / SIG[None, :, None]).reshape(L.n, -1), (L.dy / SIGY[None]), L.v / 0.55], 1).astype(np.float32)
        self.W = np.concatenate([np.repeat([.5, 1.0, 1.0, .8, .5], 2), [.3, .6, .8, .7, .4], [.9, .9]]).astype(np.float32)
        self.F = self.F * np.sqrt(self.W)[None]
        self.F2 = (self.F ** 2).sum(1)
        self.tab = tag_table(L.tag)
        # leaps are not locomotion: a jump may only come from an explicit jump event
        leap = np.clip((L.low - 0.13) / 0.08, 0, 1)
        for i in range(len(L.names)):
            a, b = L.start[i], L.start[i + 1]
            k = np.ones(25) / 1.0
            leap[a:b] = np.minimum(np.convolve(leap[a:b], k, 'same'), 1.0)
        self.leap = (6.0 * leap).astype(np.float32)
        # defensive holds: active hands (wide or high) are preferred over hands hanging between the knees
        lazy = np.clip((0.95 - L.spread) / 0.35, 0, 1) * ((L.tag & DEF) > 0)
        self.lazy = (1.3 * lazy).astype(np.float32)
        still = L.speed < 0.5
        self.upright = (2.2 * still * np.clip((24 - L.kflex) / 14, 0, 1)).astype(np.float32)      # locked knees: only when the play is over
        self.narrow = (2.6 * np.clip((0.46 - L.width) / 0.22, 0, 1)).astype(np.float32)            # a screener stands wide
        self.close = (1.5 * still * np.clip((0.33 - L.width) / 0.15, 0, 1)).astype(np.float32)      # nobody waits with his feet together
        # a ball held high in the capture looks like hands on the face without the ball: not for players off the ball
        self.high = (3.0 * np.clip((L.handtop + 0.16) / 0.22, 0, 1) * (L.handgap < 0.5)).astype(np.float32)
        self.bent = (3.0 * np.clip((L.lean - 24) / 14, 0, 1)).astype(np.float32)                    # nor a trunk bent over a low ball
        self.stoop = (3.0 * np.clip((L.lean - 38) / 10, 0, 1) * ((L.tag & DEF) == 0)).astype(np.float32)
        # never used: trunk almost level, trunk turned far against the hips, forearm through the trunk
        odd = np.maximum(np.maximum(np.clip((L.lean - 50) / 8, 0, 1), np.clip((L.twist - np.where(L.tag & DEF, 36, 30)) / 8, 0, 1)), L.armgap < 0.115)
        for i in range(len(L.names)):              # nor the quarter of a second around them
            a, b = L.start[i], L.start[i + 1]
            odd[a:b] = maximum_filter1d(odd[a:b], 31)
        self.odd = (6.0 * odd).astype(np.float32)
        self.deep = (3.0 * np.clip((0.97 - L.hips[:, 2]) / 0.10, 0, 1)).astype(np.float32)          # almost kneeling: not for attackers
        self.handR = ((L.tag & HANDR) > 0)
        self.handL = ((L.tag & HANDL) > 0)
        idx = np.arange(L.n)
        self.back = {k: np.where(idx - k >= L.first, idx - k, -1) for k, _ in RATES}
        for k, _ in SLOW:
            j = idx - k
            ok = (j >= L.first) & (j <= L.last)
            j = np.clip(j, 0, L.n - 1)
            self.back[k] = np.where(ok & L.qs & L.qs[j] & (L.clip[j] == L.clip), j, -1)
        self.legs = np.clip(L.lead / 0.35, -1, 1).astype(np.float32)      # which leg is in front (+1 left)
        self.phase = {}  # team -> leg signal per step of the players solved so far
        self.used = {}   # step -> list of frames in use by other players

    def targets(self, q, n):
        """query features per step, in the frame of the facing target and in rig units"""
        L = self.L
        r = gauss(q.root, 7) / q.sc
        y = q.yaw
        S = np.arange(0, n + STEP - 1, STEP)
        S = np.minimum(S, n - 1)
        c, s = np.cos(-y[S]), np.sin(-y[S])
        rot = lambda d: np.stack([c * d[:, 0] - s * d[:, 1], s * d[:, 0] + c * d[:, 1]], -1)
        P, Y = [], []
        for h in HOR:
            j = np.clip(S + h, 0, n - 1)
            P.append(rot(r[j] - r[S]))
            Y.append(y[j] - y[S])
        a, b = np.maximum(S - 3, 0), np.minimum(S + 3, n - 1)
        v = rot(r[b] - r[a]) / np.maximum(b - a, 1)[:, None] * L.fps
        F = np.concatenate([(np.stack(P, 1) / SIG[None, :, None]).reshape(len(S), -1), np.stack(Y, 1) / SIGY[None], v / 0.55], 1) * np.sqrt(self.W)[None]
        return S, F.astype(np.float32)

    def solve(self, q, n, hand=None, seed=0, lead=0, team='', jump=1.35, locks=None, wtag=1.0, K=420, SRC=90, verbose=False):
        """returns db frame per step and the jump flags. hand: +1 right / -1 left / 0 per frame; locks: list of (step from, step to, mask)"""
        L = self.L
        S, Q = self.targets(q, n)
        N_ = len(S)
        prof = tag_cost(q, n)
        rng = np.random.default_rng(1000 + seed)
        clipbias = rng.uniform(0, 0.55, len(L.names)).astype(np.float32)[L.clip]
        base = np.zeros(L.n, np.float32)
        base += clipbias + self.leap + self.lazy + self.odd
        blk = np.arange(L.n) // 9
        qnoise = rng.uniform(0, 1.0, (N_ // 6 + 2, blk.max() + 1)).astype(np.float32)
        qs = np.where(L.qs)[0]
        # how static the task is around each step: query displacement over the horizons
        stat = (np.abs(Q[:, :10]).max(1) < 0.45) & (np.abs(Q[:, 10:]).max(1) < 0.6)
        tail = np.clip(18 - (L.last - np.arange(L.n)), 0, 18) / 18.0      # do not run into the end of a clip
        dt = STEP / L.fps
        cost = None
        N = len(S)
        BK = np.zeros((N, L.n), np.int32)
        age = np.zeros(L.n, np.int16)
        q2 = (Q ** 2).sum(1)
        for i in range(N):
            loc = self.F2 + q2[i] - 2 * (self.F @ Q[i])
            loc = np.minimum(loc, 60) * 0.55
            if stat[i]:      # a hold: quasi-static frames may be used whatever their own small sway does
                loc[qs] = np.minimum(loc[qs], 0.25) + qnoise[i // 6][blk[qs]]
            loc = loc + base + wtag * self.tab[prof[S[i]]]
            if prof[S[i]] in ('ready', 'screen', 'hold', 'drib'):
                loc += self.upright
            if prof[S[i]] not in ('def', 'stance', 'defrun', 'hit', 'hitrun', 'hitset'):
                loc += self.deep
            if prof[S[i]] not in ('drib', 'hold'):
                loc += self.stoop
            if prof[S[i]] in ('ready', 'screen', 'relax', 'free'):
                loc += self.high
                if q.speed[S[i]] < 1.5:
                    loc += self.bent
            if prof[S[i]] == 'screen':
                loc += self.narrow
                if stat[i]:
                    loc += 15.0 * ~L.qs      # a set screener has both feet on the floor
            if prof[S[i]] in ('ready', 'relax', 'hold', 'drib'):
                loc += self.close
            if hand is not None and hand[S[i]] != 0:
                loc = loc + 0.9 * (self.handL if hand[S[i]] > 0 else self.handR)
            if stat[i] and lead:             # a waiting player shows the lead foot of his side of the court (five defenders are not five copies)
                loc = loc + 1.1 * np.clip(-lead * L.lead / 0.18, 0, 1).astype(np.float32)
            if q.speed[S[i]] > 1.4:          # team mates do not run in step
                for g in self.phase.get(team, ()):
                    if abs(g[i]) > 0.15:
                        loc = loc + (0.9 * np.clip(g[i] * self.legs, 0, 1)).astype(np.float32)
            for (f0, f1, w) in self.used.get(i, ()):
                loc[f0:f1] += w
            loc = (loc * dt).astype(np.float32)
            if locks is not None:
                for a, b, m in locks:
                    if a <= i <= b:
                        loc = loc + np.where(m, 0, 50.0).astype(np.float32)
            if i == 0:
                cost = loc
                BK[0] = -1
                age[:] = 5
                continue
            best = np.full(L.n, np.inf, np.float32)
            bk = np.full(L.n, -1, np.int32)
            for k, w in (RATES + SLOW if stat[i] else RATES):
                j = self.back[k]
                c = np.where(j >= 0, cost[j] + w, np.inf)
                m = c < best
                best[m] = c[m]; bk[m] = j[m]
            nage = np.minimum(age[np.maximum(bk, 0)] + 1, 30).astype(np.int16)
            # jumps
            src = np.argpartition(cost, SRC * 6)[:SRC * 6]
            src = src[np.argsort(cost[src])]
            keep, seen = [], set()
            for x in src:
                g = x // 4
                if g in seen:
                    continue
                seen.add(g); keep.append(x)
                if len(keep) >= SRC:
                    break
            src = np.array(keep)
            tgt = np.argpartition(loc, K)[:K]
            nxt = np.minimum(src + STEP, L.last[src])
            A, B = L.pose[nxt], L.pose[tgt]
            D = (A ** 2).sum(1)[:, None] + (B ** 2).sum(1)[None] - 2 * A @ B.T
            young = np.maximum(0, 3 - age[src]) * 0.8
            C = cost[src][:, None] + jump * 0.30 + 1.15 * np.maximum(D, 0) + young[:, None]
            if prof[S[i]] == 'screen' and prof[S[i - 1]] == 'screen':
                C += 8.0                     # a set screen: no change of pose, the feet stay where they are
            m = np.argmin(C, 0)
            cj = C[m, np.arange(len(tgt))]
            up = cj < best[tgt]
            best[tgt[up]] = cj[up]; bk[tgt[up]] = -2 - src[m[up]]     # negative = jump from
            nage[tgt[up]] = 0
            cost = best + loc + (0.6 * dt * tail).astype(np.float32)
            BK[i] = bk
            age = nage
        d = int(np.argmin(cost))
        total = float(cost[d])
        path, jumps = np.zeros(N, int), np.zeros(N, bool)
        for i in range(N - 1, -1, -1):
            path[i] = d
            b = BK[i, d]
            if i == 0:
                break
            if b <= -2:
                jumps[i] = True
                d = -2 - b
            else:
                d = b
        return S, path, jumps, total

    def claim(self, S, path, team=''):
        """mark the frames in use so that nobody else plays the same bar at the same time"""
        L = self.L
        self.phase.setdefault(team, []).append(np.where(L.speed[path] > 1.4, self.legs[path], 0.0))
        half = len(L.names) // 2
        for i, d in enumerate(path):
            rng = []
            m = d + L.n // 2 if d < L.n // 2 else d - L.n // 2       # the mirrored twin of the frame
            # a hold looks the same for a second or more of capture: the whole neighbourhood is taken
            for span, w0, w1 in (((5, 1.6, 0.6), (50, 1.4, 0.5)) if L.qs[d] else ((20, 2.5, 1.2),)):
                rng.append((max(L.first[d], d - span), min(L.last[d], d + span) + 1, w0))
                rng.append((max(L.first[m], m - span), min(L.last[m], m + span) + 1, w1))
            self.used.setdefault(i, []).extend(rng)
