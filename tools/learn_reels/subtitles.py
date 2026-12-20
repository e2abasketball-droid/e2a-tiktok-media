"""Caption blocks + SRT from narration words (reel time). Words come from the TTS alignment refined on the audio, and
are re-checked against real STT (Scribe) by qc / tools/e2a_script_integrity.py.

Rules (02-editing-retention.md sec. 4-5): 2-4 word bursts, break after punctuation, word-timed, never more than 4 words,
a block is on screen >= MIN_BLOCK s, blocks never overlap, formation names shown as digits (two-three -> 2-3)."""
import re

MAX_WORDS = 4
MIN_BLOCK = 0.3
MAX_BLOCK = 3.5
DISPLAY = [(r'\btwo-three\b', '2-3'), (r'\bthree-two\b', '3-2'), (r'\bone-three-one\b', '1-3-1'), (r'\bTwo-three\b', '2-3'),
           (r'\bThree-two\b', '3-2')]


def display(text):
    for a, b in DISPLAY:
        text = re.sub(a, b, text)
    return text


def groups(words, maxw=MAX_WORDS):
    """sizes of consecutive caption blocks (sum == len(words)): break after . , ? : ! ; or at maxw words"""
    g, n = [], 0
    for i, w in enumerate(words):
        n += 1
        if w['text'][-1:] in '.,?:!;' or n == maxw or i == len(words) - 1:
            g.append(n)
            n = 0
    return g


def blocks(words, maxw=MAX_WORDS, lead=0.0, tail=0.08):
    """[{'text', 'start', 'end'}] caption blocks; end = last word end + tail, clipped before the next block"""
    out, i = [], 0
    gs = groups(words, maxw)
    for k in gs:
        seg = words[i:i + k]
        i += k
        start = max(0.0, seg[0]['start'] - lead)
        end = seg[-1]['end'] + tail
        if i < len(words):
            end = min(end, words[i]['start'] - 0.01)
        end = max(end, start + MIN_BLOCK)
        out.append({'text': display(' '.join(w['text'] for w in seg)), 'start': round(start, 3), 'end': round(end, 3)})
    # never overlap after the MIN_BLOCK extension
    for a, b in zip(out, out[1:]):
        if a['end'] > b['start']:
            a['end'] = round(b['start'] - 0.001, 3)
    return out


def ts(t):
    ms = int(round(t * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


def srt(bl):
    return '\n'.join(f"{n}\n{ts(b['start'])} --> {ts(b['end'])}\n{b['text']}\n" for n, b in enumerate(bl, 1))


def check(bl, words=None):
    """timing problems of caption blocks (empty = OK)"""
    errs = []
    for k, b in enumerate(bl):
        d = b['end'] - b['start']
        if d <= 0:
            errs.append(f'block {k + 1} has no duration')
        elif d > MAX_BLOCK:
            errs.append(f'block {k + 1} on screen {d:.2f} s > {MAX_BLOCK}')
        if len(b['text'].split()) > MAX_WORDS:
            errs.append(f'block {k + 1} has {len(b["text"].split())} words > {MAX_WORDS}')
        if k and b['start'] < bl[k - 1]['end']:
            errs.append(f'block {k + 1} overlaps block {k}')
    if words is not None:
        a = ' '.join(display(w['text']) for w in words).split()
        b = ' '.join(x['text'] for x in bl).split()
        if a != b:
            errs.append('caption text differs from the narration words')
    return errs


def parse_srt(text):
    out = []
    for chunk in re.split(r'\n\s*\n', text.strip()):
        ln = chunk.strip().splitlines()
        if len(ln) < 3:
            continue
        m = re.match(r'(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)', ln[1])
        if not m:
            continue
        v = [int(x) for x in m.groups()]
        out.append({'start': v[0] * 3600 + v[1] * 60 + v[2] + v[3] / 1000, 'end': v[4] * 3600 + v[5] * 60 + v[6] + v[7] / 1000,
                    'text': ' '.join(ln[2:])})
    return out
