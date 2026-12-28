#!/usr/bin/env python3
"""E2A LEARN - V3 line mapping (corrections batch 01, 2026-12-11).

A V3 script.json keeps the V2 script's structure and adds "v3_map": one [kind, v2_index] per V3 line, kind = 'old'
(unchanged), 'chg' (reworded) or 'new' (inserted, v2_index None). Episode code written against V2 line indexes (the edit
generators' W(k, word) / S(k) anchors, _voice.py PAUSES / MID) keeps working through these helpers:

  old_index(L, script)    list of per-line word lists (V3 order) -> dict keyed by V2 index; inserted lines are keyed
                          '<previous V2 index>+<n>' (e.g. '29+1', '29+2')
  remap_pauses(P, MID, script, new_pause)
                          PAUSES {v2 line: s} -> {v3 line: s}: the pause that followed V2 line k now follows the last
                          inserted line of the block after k; inside an inserted block lines get `new_pause`.
                          MID {(v2 line, word): s} -> {(v3 line, word): s}; a MID pause whose word is gone from a reworded
                          line is dropped (returned in `dropped`).
"""
import re

norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())


def _keys(script):
    vm = script.get('v3_map')
    if not vm:
        return list(range(len(script['lines'])))
    keys, prev, n = [], -1, 0
    for kind, j in vm:
        if kind == 'add':          # E2AL-005 V5: a named inserted line (key = its name), the 'k+n' numbering is untouched
            keys.append(j)
            continue
        if kind == 'new':
            n += 1
            keys.append(f'{prev}+{n}')
        else:
            prev, n = j, 0
            keys.append(j)
    return keys


def old_index(L, script):
    keys = _keys(script)
    assert len(keys) == len(L), (len(keys), len(L))
    return {k: L[i] for i, k in enumerate(keys)}


def v3_of(script):
    """V2 index (or 'k+n') -> V3 index"""
    return {k: i for i, k in enumerate(_keys(script))}


def remap_pauses(P, MID, script, new_pause=0.35):
    vm = script.get('v3_map')
    if not vm:
        return dict(P), dict(MID), []
    n3 = len(vm)
    P3 = {}
    for i, (kind, j) in enumerate(vm):
        nxt_new = i + 1 < n3 and vm[i + 1][0] in ('new', 'add')
        if kind == 'new':
            # last line of an inserted block inherits the pause of the V2 line it follows
            if nxt_new:
                P3[i] = new_pause
            else:
                q = i
                while vm[q][0] in ('new', 'add'):
                    q -= 1
                if vm[q][1] in P:
                    P3[i] = P[vm[q][1]]
        else:
            if nxt_new:
                P3[i] = new_pause
            elif j in P:
                P3[i] = P[j]
    MID3, dropped = {}, []
    texts = script['lines']
    pos = {j: i for i, (kind, j) in enumerate(vm) if kind not in ('new', 'add')}
    for (k, word), s in MID.items():
        i = pos.get(k)
        if i is None or norm(word) not in [norm(w) for w in texts[i][1].split()]:
            dropped.append((k, word))
            continue
        MID3[(i, word)] = s
    return P3, MID3, dropped
