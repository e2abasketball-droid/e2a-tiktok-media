#!/usr/bin/env python3
"""E2A Lab cine2: resolve a Tactical3D episode edit (tactical/episodes/<id>.json + <id>.words.json) into numeric shots.

Python port of the anchor maths the engine uses (src/tactical/edit.ts makeTacticalResolver + localResolver, src/t3d/Tactical3D.tsx
layout, src/tactical/play.ts mark): shot starts from narration anchors, '@end-0.5' local anchors, remap marks. Used to measure the
HAND-AUTHORED cameras of approved episodes with the same verifier as the smart camera (no engine change).

  from episode_resolve import resolve_episode
  shots = resolve_episode('template/tactical/episodes/chicago-action-v3.json')
  # -> [{'id', 'start', 'end', 'dur', 'play_id', 'play', 'remap' [[lt, pt]...], 'camera' [keys with numeric 'at']}]
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))


def _norm(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


def make_resolver(words):
    keys = [_norm(w['text']) for w in words]

    def T(a, off=0.0):
        if isinstance(a, (int, float)):
            return a + off
        s = a.strip()
        m = re.search(r'([+-]\d+(?:\.\d+)?)$', s)
        if m and re.search(r"[a-z>#'?.,:!]\s*$", s[:-len(m.group(1))], re.I):
            off += float(m.group(1)); s = s[:-len(m.group(1))].strip()
        at_end = s.endswith('>')
        if at_end:
            s = s[:-1].strip()
        phrase, _, occ = s.partition('#')
        want = int(occ) - 1 if occ else 0
        p = [w for w in (_norm(x) for x in phrase.split()) if w]
        seen = 0
        for i in range(len(keys) - len(p) + 1):
            if all(keys[i + k] == w for k, w in enumerate(p)):
                if seen == want:
                    return (words[i + len(p) - 1]['end'] if at_end else words[i]['start']) + off
                seen += 1
        raise KeyError(f'anchor not found in narration: {a!r}')
    return T


def local_resolver(T, start, end):
    def L(a):
        if isinstance(a, (int, float)):
            return float(a)
        s = str(a)
        if s.startswith('@end'):
            return end - start + (float(s[4:]) if s[4:] else 0.0)
        return T(s) - start
    return L


def mark(play, m):
    return float(m) if isinstance(m, (int, float)) else float(play['marks'][m])


def resolve_episode(ep_path, plays_dir=None):
    ep = json.load(open(ep_path))
    ep = ep.get('episode', ep)
    words = ep['words'] if isinstance(ep.get('words'), list) and ep['words'] else json.load(open(ep_path[:-5] + '.words.json'))
    plays_dir = plays_dir or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(ep_path))), 'plays')
    T = make_resolver(words)
    total = words[-1]['end'] + ep.get('tail', 0)
    starts = [0.0 if i == 0 else T(s['at']) for i, s in enumerate(ep['shots'])]
    out = []
    for i, s in enumerate(ep['shots']):
        end = starts[i + 1] if i + 1 < len(starts) else total
        pl = ep['plays'][s['play']] if 'play' in s else None
        play = pl if isinstance(pl, dict) else (json.load(open(os.path.join(plays_dir, pl + '.json'))) if pl else None)
        L = local_resolver(T, starts[i], end)
        rec = {'id': s.get('id', str(i)), 'start': round(starts[i], 4), 'end': round(end, 4), 'dur': round(end - starts[i], 4),
               'play_id': play.get('id') if play else None, 'play': play, 'name': s.get('name', '')}
        try:
            rec['remap'] = [[L(k[0]), mark(play, k[1])] for k in s.get('remap', [])] if play else []
            rec['camera'] = [{**k, 'at': L(k['at'])} for k in s.get('camera', [])] if isinstance(s.get('camera'), list) else None
        except (KeyError, TypeError, ValueError) as e:
            rec['error'] = str(e)
        out.append(rec)
    return out
