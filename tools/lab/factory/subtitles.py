#!/usr/bin/env python3
"""E2A Automated Video Factory: synced SRT from real word timings (E2A MINIMAL WHITE SUBTITLE STANDARD, owner 2026-12-11).

Input: a words JSON as stored next to the episodes (template/tactical/episodes/<id>.words.json = [{text,start,end}]),
or {'words': [...]}, or a raw ElevenLabs Scribe response (words with 'type': 'word' | 'spacing' | 'audio_event').
Rules (produccion/E2A_SUBTITLE_STANDARD.md + PremiumSubtitles look 'white'):
  - natural phrase groups: break after . ? ! : , (a comma only once the group has >= 4 words) and at pauses > 0.4 s; a group holds <= MAX_WORDS words and <= 2 lines
  - 1-2 lines per cue, each line <= LINE_CHARS characters, split at the most balanced word boundary
  - cue = first word start -> last word end + 0.35 s, never overlapping the next cue (gap 0.02 s); sentence case (CAPS emphasis
    words lower-cased, acronyms kept)
  - plain text only (white look: no colour tags, no karaoke, no keyword markup); trailing , ; dropped like the component
Audio events ("(laughs)"), bracketed v3/v4 tags ("[calm]") and empty tokens are ignored.

  python3 -I tools/lab/factory/subtitles.py words.json out.srt [--offset 0.0]
"""
import json
import re
import sys

LINE_CHARS = 28        # Inter 600 56 px in the 860 px subtitle box ~ 28 characters per line
MAX_LINES = 2
MAX_WORDS = 9
PAUSE_S = 0.4
MIN_WORDS_AT_COMMA = 4
TAIL_S = 0.35
MIN_GAP_S = 0.02
WEAK = {'and', 'or', 'but', 'so', 'the', 'a', 'an', 'to', 'of', 'in', 'on', 'at', 'for', 'with', 'his', 'he', 'if'}
_TAG = re.compile(r'^[\[(].*[\])]$')


def load_words(src, offset=0.0):
    """path / list / dict -> [{'text','start','end'}] (spoken words only, sorted, offset applied)"""
    W = json.load(open(src)) if isinstance(src, str) else src
    if isinstance(W, dict):
        W = W.get('words', [])
    out = []
    for w in W:
        if w.get('type') in ('spacing', 'audio_event'):
            continue
        t = str(w.get('text', '')).strip()
        if not t or _TAG.match(t):
            continue
        out.append({'text': t, 'start': float(w['start']) + offset, 'end': float(w['end']) + offset})
    out.sort(key=lambda w: w['start'])
    return out


def split_lines(words, line_chars=LINE_CHARS):
    """list of word strings -> 1 or 2 lines (most balanced split whose longer line is shortest)"""
    text = ' '.join(words)
    if len(text) <= line_chars or len(words) < 2:
        return [text]
    best = None
    for k in range(1, len(words)):
        a, b = ' '.join(words[:k]), ' '.join(words[k:])
        key = (max(len(a), len(b)), abs(len(a) - len(b)))
        if best is None or key < best[0]:
            best = (key, [a, b])
    return best[1]


def _fits(words, line_chars):
    lines = split_lines(words, line_chars)
    return len(lines) <= MAX_LINES and all(len(l) <= line_chars for l in lines)


def group_words(W, line_chars=LINE_CHARS, max_words=MAX_WORDS, pause=PAUSE_S):
    """phrase groups: sentence ends and pauses close a group; a word that would overflow 2 lines starts a new one"""
    groups, cur = [], []
    for i, w in enumerate(W):
        txt = w['text']
        if cur and (len(cur) >= max_words or not _fits([c['text'] for c in cur] + [txt], line_chars)):
            carry = []
            while len(cur) > 2 and cur[-1]['text'].lower() in WEAK:   # never end a forced break on "and", "the", "to"...
                carry.insert(0, cur.pop())
            groups.append(cur)
            cur = carry
        cur.append(w)
        nxt = W[i + 1] if i + 1 < len(W) else None
        soft = len(cur) >= MIN_WORDS_AT_COMMA and txt.endswith((',', ';'))     # a clause end closes a group that is long enough
        if soft or re.search(r'[.?!:…]["\')]?$', txt) or (nxt and nxt['start'] - w['end'] > pause):
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    return groups


ACRONYMS = {'NBA', 'FIBA', 'IQ', 'E2A', 'PNR', 'ACB', 'USA', 'MVP', 'OK', 'TV', 'I', 'A'}


def clean(t):
    return re.sub(r'[,;]+$', '', t)


def sentence_case(words):
    """scripts write emphasis in CAPS ("NEVER going PRO"): the white standard is sentence case, so ALL-CAPS words (not acronyms)
    become lower case and a word that starts a sentence is capitalised"""
    out, start = [], True
    for w in words:
        core = re.sub(r'[^A-Za-z]', '', w)
        if len(core) > 1 and core.isupper() and core not in ACRONYMS:
            w = w.lower()
        if start and w[:1].isalpha():
            w = w[0].upper() + w[1:]
        start = bool(re.search(r'[.?!]["\')]?$', w)) and not re.search(r'(\.\.\.|…)["\')]?$', w)   # "takes... to go" continues
        out.append(w)
    return out


def cues_from_words(W, **kw):
    """-> [(start, end, [line1, line2?])]"""
    groups = group_words(W, **kw)
    cased = iter(sentence_case([w['text'] for g in groups for w in g]))
    cues = []
    for g in groups:
        words = [next(cased) for _ in g]
        words[-1] = clean(words[-1])
        cues.append([g[0]['start'], g[-1]['end'] + TAIL_S, split_lines(words, kw.get('line_chars', LINE_CHARS))])
    for k in range(len(cues) - 1):
        cues[k][1] = min(cues[k][1], cues[k + 1][0] - MIN_GAP_S)
    return [tuple(c) for c in cues]


def srt_time(x):
    ms = int(round(max(0.0, x) * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


def to_srt(cues):
    return ''.join(f'{i}\n{srt_time(a)} --> {srt_time(b)}\n' + '\n'.join(lines) + '\n\n' for i, (a, b, lines) in enumerate(cues, 1))


def check_cues(cues, line_chars=LINE_CHARS):
    """standard checks -> list of problems (empty = OK)"""
    p = []
    for i, (a, b, lines) in enumerate(cues, 1):
        if b <= a:
            p.append(f'cue {i}: end <= start')
        if not 1 <= len(lines) <= MAX_LINES:
            p.append(f'cue {i}: {len(lines)} lines')
        if any(len(l) > line_chars for l in lines) and any(' ' in l for l in lines):
            p.append(f'cue {i}: line longer than {line_chars} chars')
        if any(re.search(r'<[^>]+>|\{\\', l) for l in lines):
            p.append(f'cue {i}: markup (the white standard is plain text)')
        if i < len(cues) and b > cues[i][0]:
            p.append(f'cue {i}: overlaps the next cue')
    return p


def placeholder_cues(lines, duration_s):
    """NOT synced: script lines spread over the duration by word count (only when there is no voice)"""
    tot = sum(len(t.split()) for _, t in lines) or 1
    t, cues, span = 0.3, [], duration_s - 0.6
    for _, txt in lines:
        dt = span * len(txt.split()) / tot
        cues.append((t, t + dt - 0.05, ['[PLACEHOLDER] ' + txt]))
        t += dt
    return cues


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('words')
    ap.add_argument('out')
    ap.add_argument('--offset', type=float, default=0.0)
    a = ap.parse_args()
    C = cues_from_words(load_words(a.words, a.offset))
    open(a.out, 'w').write(to_srt(C))
    probs = check_cues(C)
    print(f'{len(C)} cues -> {a.out}' + (f'; problems: {probs}' if probs else '; standard checks OK'))
    sys.exit(1 if probs else 0)
