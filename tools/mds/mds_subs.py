#!/usr/bin/env python3
"""E2A MDS v1 — subtitle builder (module `subs`).

From REAL speech-to-text word timings ({"words":[{text,start,end,type}]}, ElevenLabs Scribe format) build readable
phrase groups for Remotion (`template/src/mds/subs/SubtitleTrack.tsx`) and an SRT.

Segmentation rules (E2A subtitle standard + broadcast practice):
  * break at sentence punctuation, prefer commas / pauses > 0.25 s, never in the middle of "number + unit"
    ("$15 million", "nine straight", "3 points", "20%")
  * max ~32 characters per line, max 2 lines, balanced lines, line 1 never ends on an article / preposition
  * min 0.8 s on screen (hold extends into the following silence, never over the next group)
  * reading speed <= 17 characters / second (extends into silence; otherwise flagged, never shortened text)
  * no orphan single words (merged into the neighbour when it fits)
  * emphasis CANDIDATES (numbers, names, key nouns): max 1 per group; styles decide whether to show them
  * the words are what was SAID: when a script is given, mismatches are REPORTED, never silently "corrected"

  python3 tools/mds/mds_subs.py WORDS.json --script SCRIPT.json --out subs.json --srt subs.srt \
      [--window 1.9:13.4] [--offset 0.19] [--fps 30] [--keys screen,rim]
"""
import argparse, difflib, json, re, sys

CFG = {
    'max_line': 32, 'max_lines': 2, 'pause_break': 0.25, 'min_dur': 0.8, 'max_cps': 17.0, 'hold': 0.15,
    'gap': 1 / 30 * 2, 'orphan_merge_gap': 0.6, 'min_group_chars': 10,
}
STOP_END = {'the', 'a', 'an', 'of', 'to', 'in', 'on', 'at', 'for', 'and', 'or', 'but', 'with', 'from', 'by', 'his', 'her',
            'their', 'its', 'my', 'your', 'our', 'is', 'are', 'was', 'if', 'that', 'this', 'as', 'into'}
NUM_WORDS = {'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9,
             'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16,
             'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50,
             'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}
SCALE = {'hundred', 'thousand', 'million', 'billion', 'percent', '%', 'points', 'point', 'rebounds', 'assists', 'wins',
         'straight', 'games', 'seconds', 'minutes', 'years', 'metres', 'meters', 'dollars', 'dollar', 'euros', 'steals', 'blocks'}
KEY_NOUNS = {'screen', 'screens', 'screener', 'cutter', 'rim', 'basket', 'shooter', 'defender', 'deception', 'separation',
             'threat', 'threats', 'help', 'helps', 'switch', 'zone', 'pick', 'roll', 'mistake', 'advantage', 'space',
             'read', 'weapon', 'twirl', 'stagger', 'corner', 'paint', 'layup', 'three', 'turnover'}
SENT_END = re.compile(r'[.!?]["\')\]]*$')
SOFT_END = re.compile(r'[,;:\u2014\u2013-]["\')\]]*$')


def norm(t):
    return re.sub(r"[^a-z0-9%$']", '', t.lower())


def is_number(t):
    n = norm(t).replace('$', '')
    return bool(re.fullmatch(r'\d+([.,]\d+)?(%|st|nd|rd|th|s)?', n)) or n in NUM_WORDS or n.split('-')[0] in NUM_WORDS


def load_words(path_or_obj, offset=0.0, window=None):
    d = json.load(open(path_or_obj)) if isinstance(path_or_obj, str) else path_or_obj
    raw = d['words'] if isinstance(d, dict) else d
    out = []
    for w in raw:
        if w.get('type', 'word') != 'word' or not str(w.get('text', '')).strip():
            continue
        s, e = float(w['start']) + offset, float(w['end']) + offset
        if window and (s < window[0] - 1e-6 or e > window[1] + 1e-6):
            continue
        out.append({'text': w['text'].strip(), 'start': round(s, 3), 'end': round(e, 3)})
    if window:
        for w in out:
            w['start'] = round(w['start'] - window[0], 3); w['end'] = round(w['end'] - window[0], 3)
    return out


def text_of(ws):
    return ' '.join(w['text'] for w in ws)


def glued(ws, i):
    """True if words i and i+1 must stay together (number + unit / scale, '$15 million')."""
    if i + 1 >= len(ws):
        return False
    a, b = ws[i]['text'], ws[i + 1]['text']
    if SENT_END.search(a) or SOFT_END.search(a):
        return False
    # number + unit / scale / counted noun stay together ("$15 million", "two first-round picks", "31 points")
    return is_number(a) and norm(b) not in STOP_END


def split_lines(ws, max_line):
    """Best 1- or 2-line split of a word list. Returns (lines, ok)."""
    full = text_of(ws)
    if len(full) <= max_line:
        return [full], True
    best, best_cost = None, 1e9
    for k in range(1, len(ws)):
        if glued(ws, k - 1):
            continue
        l1, l2 = text_of(ws[:k]), text_of(ws[k:])
        over = max(0, len(l1) - max_line) + max(0, len(l2) - max_line)
        cost = over * 100 + abs(len(l1) - len(l2)) * 1.0
        last = norm(ws[k - 1]['text'])
        if last in STOP_END:
            cost += 25
        if SOFT_END.search(ws[k - 1]['text']) or SENT_END.search(ws[k - 1]['text']):
            cost -= 12
        if len(l2) > len(l1) + 6:  # pyramid preference: line 2 not much longer than line 1 is fine, but cap it
            cost += 4
        if cost < best_cost:
            best, best_cost = [l1, l2], cost
    if best is None:
        return [full], False
    return best, all(len(l) <= max_line for l in best)


def fits(ws, cfg):
    lines, ok = split_lines(ws, cfg['max_line'])
    return ok and len(lines) <= cfg['max_lines']


def break_score(ws, i, cfg):
    """How good it is to end a group after word i (higher = better)."""
    if glued(ws, i):
        return -100
    t = ws[i]['text']
    gap = ws[i + 1]['start'] - ws[i]['end'] if i + 1 < len(ws) else 9
    s = 0.0
    if SENT_END.search(t):
        s += 10
    elif SOFT_END.search(t):
        s += 5
    if gap > cfg['pause_break']:
        s += 4 + min(4, gap * 4)
    if norm(t) in STOP_END:
        s -= 6
    return s


def segment(ws, cfg):
    groups, cur = [], []
    i = 0
    while i < len(ws):
        cur.append(i)
        cw = [ws[j] for j in cur]
        nxt = i + 1
        if nxt < len(ws) and not fits(cw + [ws[nxt]], cfg):
            # back off to the best break inside the current group (keep >= 1 word, prefer later good breaks)
            cands = [(break_score(ws, j, cfg) + (j - cur[0]) * 0.15, j) for j in cur]
            cands = [c for c in cands if c[0] > -50]
            _, j = max(cands) if cands else (0, cur[-1])
            groups.append(cur[:cur.index(j) + 1])
            cur = cur[cur.index(j) + 1:]
            i += 1
            continue
        if nxt >= len(ws):
            groups.append(cur); cur = []; break
        sc = break_score(ws, i, cfg)
        chars = len(text_of(cw))
        gap = ws[nxt]['start'] - ws[i]['end']
        if SENT_END.search(ws[i]['text']) and not glued(ws, i):
            groups.append(cur); cur = []
        elif sc >= 6 and chars >= cfg['min_group_chars']:
            groups.append(cur); cur = []
        elif gap > 0.6:  # long pause always closes the group (the voice stopped)
            groups.append(cur); cur = []
        i += 1
    if cur:
        groups.append(cur)
    return [[ws[j] for j in g] for g in groups]


def merge_orphans(groups, cfg):
    changed = True
    while changed:
        changed = False
        for gi, g in enumerate(groups):
            if len(g) != 1 or len(groups) == 1:
                continue
            prev = groups[gi - 1] if gi > 0 else None
            nxt = groups[gi + 1] if gi + 1 < len(groups) else None
            opts = []
            if prev and g[0]['start'] - prev[-1]['end'] < cfg['orphan_merge_gap'] and fits(prev + g, cfg) and not SENT_END.search(prev[-1]['text']):
                opts.append(('prev', g[0]['start'] - prev[-1]['end']))
            if nxt and nxt[0]['start'] - g[-1]['end'] < cfg['orphan_merge_gap'] and fits(g + nxt, cfg) and not SENT_END.search(g[-1]['text']):
                opts.append(('next', nxt[0]['start'] - g[-1]['end']))
            if prev and not opts and g[0]['start'] - prev[-1]['end'] < cfg['orphan_merge_gap'] and fits(prev + g, cfg):
                opts.append(('prev', 9))
            if not opts:
                continue
            side = min(opts, key=lambda o: o[1])[0]
            if side == 'prev':
                groups[gi - 1] = prev + g
            else:
                groups[gi + 1] = g + nxt
            del groups[gi]
            changed = True
            break
    return groups


def merge_short(groups, cfg):
    """A group that cannot stay min_dur on screen before the next one starts is merged with a neighbour if it fits."""
    gi = 0
    while gi < len(groups) - 1:
        g, n = groups[gi], groups[gi + 1]
        avail = n[0]['start'] - g[0]['start']
        if avail < cfg['min_dur'] and fits(g + n, cfg):
            groups[gi] = g + n; del groups[gi + 1]
            continue
        gi += 1
    if len(groups) > 1:
        g, p = groups[-1], groups[-2]
        if (g[-1]['end'] - g[0]['start'] < cfg['min_dur'] * 0.6 and g[0]['start'] - p[-1]['end'] < cfg['orphan_merge_gap']
                and fits(p + g, cfg)):
            groups[-2] = p + g; del groups[-1]
    return groups


def emphasis_index(ws, keys, first_in_sentence):
    """Index of the single most salient word of a group (number > name > key noun) or None."""
    best, rank = None, 0
    for i, w in enumerate(ws):
        n = norm(w['text']).replace('$', '')
        r = 0
        nxt = norm(ws[i + 1]['text']) if i + 1 < len(ws) else ''
        if is_number(w['text']) and (n not in {'one', 'a'} or nxt in SCALE):
            r = 3
        elif w['text'][:1].isupper() and not (i == 0 and first_in_sentence) and n not in STOP_END and n not in {"i", "i'm"}:
            r = 2
        elif n.rstrip("'s") in keys or n in keys:
            r = 1
        if r > rank:
            best, rank = i, r
    return best, rank


def time_groups(groups, cfg, fps):
    out = []
    for gi, g in enumerate(groups):
        lines, ok = split_lines(g, cfg['max_line'])
        start = g[0]['start']
        nxt_start = groups[gi + 1][0]['start'] if gi + 1 < len(groups) else None
        limit = (nxt_start - cfg['gap']) if nxt_start is not None else g[-1]['end'] + 1.5
        end = min(g[-1]['end'] + cfg['hold'], limit)
        chars = sum(len(l) for l in lines)
        need = max(cfg['min_dur'], chars / cfg['max_cps'])
        if end - start < need:
            end = min(start + need, limit)
        end = max(end, g[-1]['end'])
        flags = []
        if not ok or len(lines) > cfg['max_lines']:
            flags.append('too_long')
        if end - start < cfg['min_dur'] - 1e-6:
            flags.append('short')
        cps = chars / max(1e-3, end - start)
        if cps > cfg['max_cps'] + 1e-6:
            # the text is what was said; when the voice itself is faster than the reading target we only flag it
            flags.append('fast_speech' if end >= limit - 1e-6 else 'fast')
        if len(g) == 1:
            flags.append('single_word')
        out.append({'id': gi, 'start': round(start, 3), 'end': round(end, 3), 'from_f': int(round(start * fps)),
                    'to_f': int(round(end * fps)), 'lines': lines, 'text': ' '.join(lines),
                    'words': [dict(w) for w in g], 'cps': round(cps, 2), 'flags': flags})
    return out


def add_emphasis(groups, keys):
    sentence_start = True
    for g in groups:
        idx, rank = emphasis_index(g['words'], keys, sentence_start)
        for i, w in enumerate(g['words']):
            w['emph'] = (i == idx)
        g['emphasis'] = None if idx is None else {'index': idx, 'word': g['words'][idx]['text'],
                                                 'kind': {3: 'number', 2: 'name', 1: 'key_noun'}[rank]}
        sentence_start = bool(SENT_END.search(g['words'][-1]['text']))
    return groups


# ---------------------------------------------------------------- script comparison (report only)
def _num_norm(tok):
    return str(NUM_WORDS[tok]) if tok in NUM_WORDS else tok


def tokens_for_compare(text):
    toks = []
    for t in re.split(r'[\s\u2014\u2013]+', text):
        for p in t.split('-'):
            n = norm(p).replace('$', '')
            if n:
                toks.append(_num_norm(n))
    return toks


def load_script(path):
    if path.endswith('.json'):
        d = json.load(open(path))
        if isinstance(d, dict) and 'lines' in d:
            return ' '.join(l[-1] if isinstance(l, list) else (l.get('text', '') if isinstance(l, dict) else str(l)) for l in d['lines'])
        if isinstance(d, dict) and 'text' in d:
            return d['text']
        if isinstance(d, dict) and 'words' in d:
            return ' '.join(w['text'] for w in d['words'] if w.get('type', 'word') == 'word')
        return str(d)
    return open(path).read()


def compare_script(words, script_text, window_words_only=True):
    said = tokens_for_compare(' '.join(w['text'] for w in words))
    times = []
    for w in words:
        for _ in tokens_for_compare(w['text']):
            times.append(w['start'])
    ref = tokens_for_compare(script_text)
    if window_words_only and said:
        # align the said window inside the script (excerpts): best matching block range
        sm = difflib.SequenceMatcher(a=ref, b=said, autojunk=False)
        blocks = [b for b in sm.get_matching_blocks() if b.size]
        if blocks:
            a0 = max(0, blocks[0].a - blocks[0].b)
            a1 = min(len(ref), blocks[-1].a + blocks[-1].size + (len(said) - blocks[-1].b - blocks[-1].size))
            ref = ref[a0:a1]
    sm = difflib.SequenceMatcher(a=ref, b=said, autojunk=False)
    mism = []
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == 'equal':
            continue
        mism.append({'op': op, 'script': ' '.join(ref[a0:a1]), 'said': ' '.join(said[b0:b1]),
                     't': round(times[b0], 3) if b0 < len(times) else (round(times[-1], 3) if times else None)})
    return {'ratio': round(sm.ratio(), 4), 'mismatches': mism}


# ---------------------------------------------------------------- outputs
def srt_time(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'


def to_srt(groups):
    return '\n'.join(f"{i + 1}\n{srt_time(g['start'])} --> {srt_time(g['end'])}\n" + '\n'.join(g['lines']) + '\n'
                     for i, g in enumerate(groups))


def build(words, cfg=None, fps=30, keys=None, script_text=None):
    cfg = {**CFG, **(cfg or {})}
    keys = set(KEY_NOUNS) | set(k.lower() for k in (keys or []))
    groups = merge_short(merge_orphans(segment(words, cfg), cfg), cfg)
    groups = add_emphasis(time_groups(groups, cfg, fps), keys)
    rep = {'n_groups': len(groups), 'max_cps': max((g['cps'] for g in groups), default=0),
           'min_dur': round(min((g['end'] - g['start'] for g in groups), default=0), 3),
           'max_line_chars': max((len(l) for g in groups for l in g['lines']), default=0),
           'flagged': [{'id': g['id'], 'flags': g['flags'], 'text': g['text']} for g in groups if g['flags']]}
    out = {'meta': {'tool': 'mds_subs.py v1', 'fps': fps, 'cfg': cfg}, 'groups': groups, 'report': rep}
    if script_text:
        out['script_check'] = compare_script(words, script_text)
        rep['script_mismatches'] = len(out['script_check']['mismatches'])
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('words'); ap.add_argument('--out', required=True); ap.add_argument('--srt')
    ap.add_argument('--script'); ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--offset', type=float, default=0.0, help='seconds added to every word (STT vs final audio offset)')
    ap.add_argument('--window', help='a:b seconds (after offset): keep words inside and re-base to 0 (excerpts)')
    ap.add_argument('--keys', default='', help='extra key nouns for emphasis, comma separated')
    ap.add_argument('--max-line', type=int, default=CFG['max_line'])
    a = ap.parse_args(argv)
    win = tuple(float(x) for x in a.window.split(':')) if a.window else None
    words = load_words(a.words, a.offset, win)
    res = build(words, {'max_line': a.max_line}, a.fps, [k for k in a.keys.split(',') if k],
                load_script(a.script) if a.script else None)
    res['meta'].update({'source_words': a.words, 'offset': a.offset, 'window': win, 'script': a.script})
    json.dump(res, open(a.out, 'w'), indent=1, ensure_ascii=False)
    if a.srt:
        open(a.srt, 'w').write(to_srt(res['groups']))
    r = res['report']
    print(f"groups={r['n_groups']} max_cps={r['max_cps']} min_dur={r['min_dur']} max_line={r['max_line_chars']} "
          f"flagged={len(r['flagged'])} script_mismatches={r.get('script_mismatches', '-')}")
    for g in res['groups']:
        e = g['emphasis']['word'] if g['emphasis'] else ''
        print(f"  {g['start']:6.2f}-{g['end']:6.2f} {' / '.join(g['lines']):70s} cps={g['cps']:5.1f} emph={e} {','.join(g['flags'])}")
    for m in res.get('script_check', {}).get('mismatches', []):
        print(f"  MISMATCH t={m['t']} {m['op']}: script='{m['script']}' said='{m['said']}'")
    return res


if __name__ == '__main__':
    main()
