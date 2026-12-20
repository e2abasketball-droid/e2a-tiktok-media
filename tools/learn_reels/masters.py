"""Read-only access to the E2A Learn master props (the validated plays + narration words of the 60 masterclasses).

Props format (see /tmp/v004/COMMON.md): {episode:{fps, shots:[{id, at, play, remap, camera, ov3, screen}], plays:{...},
words:[{text,start,end}]}, learn:[{type:'chapter'|'caption'|'badge'|...}]}. Master time = seconds in the 16:9 master.
"""
import json
import os
import re

PROPS_DIR = os.environ.get('LEARN_PROPS_DIR', '/tmp/learnreg/props_cur')
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REGISTRY = os.path.join(REPO, 'docs', 'e2a-learn', 'E2A_LEARN_REGISTRY.json')

# overlay types that only identify players (not a tactical idea): never count toward the "max 2 tactical overlays" rule
ID_OVERLAYS = {'marker'}
END_PUNCT = '.?!'


def ep_id(n):
    return f'E2AL-{int(n):03d}'


def load(n, props_dir=None):
    with open(os.path.join(props_dir or PROPS_DIR, f'{int(n):03d}.json')) as f:
        return json.load(f)


def registry():
    try:
        with open(REGISTRY) as f:
            return {e['id']: e for e in json.load(f)}
    except (OSError, ValueError):
        return {}


def shot_len(shot):
    return float(shot['remap'][-1][0])


def shot_end(shot):
    return float(shot['at']) + shot_len(shot)


def chapters(props):
    """chapter cards of the master in order, with the master time range each chapter covers (to = next chapter start)"""
    ch = sorted((x for x in props.get('learn', []) if x.get('type') == 'chapter'), key=lambda x: x['from'])
    shots = props['episode']['shots']
    end = max(shot_end(s) for s in shots) if shots else 0.0
    out = []
    for i, c in enumerate(ch):
        t1 = ch[i + 1]['from'] if i + 1 < len(ch) else end
        out.append({'n': c.get('n', i + 1), 'title': c.get('title', ''), 'from': float(c['from']), 'to': float(t1)})
    return out


def shots_in(props, t0, t1, slack=0.6):
    """shots whose start lies inside [t0 - slack, t1 - slack)"""
    return [s for s in props['episode']['shots'] if t0 - slack <= s['at'] < t1 - slack]


def words_in(words, t0, t1):
    return [w for w in words if t0 <= w['start'] < t1]


def text_of(words):
    return ' '.join(w['text'] for w in words)


def sentences(words):
    """split narration words into sentences: [{'text', 'start', 'end', 'n'}]"""
    out, cur = [], []
    for w in words:
        cur.append(w)
        if w['text'] and w['text'][-1] in END_PUNCT:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return [{'text': text_of(s), 'start': s[0]['start'], 'end': s[-1]['end'], 'n': len(s)} for s in out]


def learn_items(props, t0, t1, types=None):
    return [x for x in props.get('learn', []) if t0 <= x.get('from', -1) < t1 and (types is None or x['type'] in types)]


def play_events(play):
    """counts of ball events in a play: passes, shots (shot/layup/dunk), dribble holds, named marks"""
    ev = {'pass': 0, 'shot': 0, 'hold': 0, 'marks': len(play.get('marks', {}) or {})}
    for b in play.get('ball', []) or []:
        t = b.get('type')
        if t == 'pass':
            ev['pass'] += 1
        elif t in ('shot', 'layup', 'dunk', 'floater'):
            ev['shot'] += 1
        elif t == 'hold':
            ev['hold'] += 1
    return ev


def tactical_overlays(shot):
    return [o for o in shot.get('ov3', []) if o.get('type') not in ID_OVERLAYS]


def norm_words(text):
    return [w for w in re.sub(r"[^a-z0-9' -]", ' ', text.lower()).replace('-', ' ').split() if w]
