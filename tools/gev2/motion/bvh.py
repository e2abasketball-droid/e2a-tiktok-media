"""BVH reader (CMU / cgspeed 2010 "MotionBuilder friendly" release): hierarchy + global rotations and joint positions (vectorised)."""
import numpy as np


class BVH:
    def __init__(self, path):
        txt = open(path, 'r', errors='replace').read()
        head, mot = txt.split('MOTION', 1)
        self.names, self.parent, off, self.chan = [], [], [], []
        stack = []
        end = 0
        for line in head.splitlines():
            t = line.split()
            if not t:
                continue
            if t[0] in ('ROOT', 'JOINT'):
                self.names.append(t[1]); self.parent.append(stack[-1] if stack else -1); off.append(None); self.chan.append([]); cur = len(self.names) - 1
            elif t[0] == 'End':
                end += 1
                self.names.append(self.names[stack[-1]] + '_end'); self.parent.append(stack[-1]); off.append(None); self.chan.append([]); cur = len(self.names) - 1
            elif t[0] == '{':
                stack.append(cur)
            elif t[0] == '}':
                stack.pop()
            elif t[0] == 'OFFSET':
                off[cur] = [float(x) for x in t[1:4]]
            elif t[0] == 'CHANNELS':
                self.chan[cur] = t[2:]
        self.offset = np.array(off, float)
        self.index = {n: i for i, n in enumerate(self.names)}
        lines = mot.strip().split('\n', 2)
        self.n = int(lines[0].split()[1])
        self.dt = float(lines[1].split()[2])
        nc = sum(len(c) for c in self.chan)
        self.data = np.array(lines[2].split(), dtype=np.float64)[:self.n * nc].reshape(-1, nc)
        self.n = len(self.data)

    def globals(self, stride=1, first=1):
        """global rotations (matrices) and positions of every joint; frame 0 (T-pose) is returned first, then first::stride"""
        idx = np.concatenate([[0], np.arange(first, self.n, stride)])
        D = self.data[idx]
        n = len(D)
        R = np.zeros((n, len(self.names), 3, 3))
        P = np.zeros((n, len(self.names), 3))
        c = 0
        for j, ch in enumerate(self.chan):
            L = np.broadcast_to(np.eye(3), (n, 3, 3)).copy()
            pos = np.broadcast_to(self.offset[j], (n, 3)).copy()
            for name in ch:
                v = D[:, c]; c += 1
                if name.endswith('position'):
                    pos[:, 'XYZ'.index(name[0])] = v
                else:
                    a = np.radians(v); s, k = np.sin(a), np.cos(a)
                    M = np.zeros((n, 3, 3)); M[:, 0, 0] = M[:, 1, 1] = M[:, 2, 2] = 1
                    ax = 'XYZ'.index(name[0]); b, d = (ax + 1) % 3, (ax + 2) % 3
                    M[:, b, b] = k; M[:, d, d] = k; M[:, b, d] = -s; M[:, d, b] = s
                    L = L @ M
            p = self.parent[j]
            if p < 0:
                R[:, j], P[:, j] = L, pos
            else:
                R[:, j] = R[:, p] @ L
                P[:, j] = P[:, p] + np.einsum('nij,nj->ni', R[:, p], pos)
        return R, P
