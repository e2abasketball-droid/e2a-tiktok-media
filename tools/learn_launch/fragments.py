"""Resolve educational fragments (episode + first/last sentence) into exact in/out master timestamps.

in  = first word start - up to 0.40 s (never before the previous word's end + 0.05)
out = last word end + up to 0.50 s (never after the next word's start - 0.05)
Both points are therefore in a pause between words (never mid-word); the fragment = whole sentences of one chapter.

  python3 -m tools.learn_launch.fragments resolve docs/e2a-learn/launch/fragments_src.json docs/e2a-learn/launch/fragments.json
"""
import json
import re
import sys

from . import props_io as P


def norm(s):
    return re.sub(r'[^a-z0-9 ]', '', s.lower()).split()


def find_phrase(words, phrase, after=0.0):
    toks = norm(phrase)
    ws = [(i, norm(w['text'])) for i, w in enumerate(words)]
    flat = [(i, t) for i, tt in ws for t in tt]
    for k in range(len(flat) - len(toks) + 1):
        if [t for _, t in flat[k:k + len(toks)]] == toks and words[flat[k][0]]['start'] >= after - 1e-3:
            return flat[k][0], flat[k + len(toks) - 1][0]
    raise ValueError('phrase not found: %r' % phrase)


def resolve(item):
    n = int(item['episode'].split('-')[1])
    ep, src = P.load_props(n)
    W = ep['words']
    a, _ = find_phrase(W, item['first'], item.get('after', 0.0))
    _, b = find_phrase(W, item['last'], W[a]['start'])
    prev_end = W[a - 1]['end'] if a > 0 else 0.0
    nxt = W[b + 1]['start'] if b + 1 < len(W) else W[b]['end'] + 2
    t_in = round(max(prev_end + 0.05, W[a]['start'] - 0.40), 3)
    t_out = round(min(nxt - 0.05, W[b]['end'] + 0.50), 3)
    ch = P.chapters(ep)
    chap = [k for k, c in ch.items() if c['start'] - 0.01 <= W[a]['start'] < (c['end'] or 1e9)]
    chap_b = [k for k, c in ch.items() if c['start'] - 0.01 <= W[b]['start'] < (c['end'] or 1e9)]
    text = ' '.join(w['text'] for w in W[a:b + 1])
    out = dict(item)
    out.update({'in': t_in, 'out': t_out, 'duration_s': round(t_out - t_in, 2), 'chapters': sorted(set(chap + chap_b)),
                'first_word_s': W[a]['start'], 'last_word_end_s': W[b]['end'], 'gap_before_s': round(W[a]['start'] - prev_end, 3),
                'gap_after_s': round(nxt - W[b]['end'], 3), 'words': b - a + 1, 'narration': text, 'props': src,
                'ends_on_sentence': bool(re.search(r'[.?!]$', W[b]['text'])),
                'duration_ok': 20.0 <= t_out - t_in <= 45.0})
    return out


if __name__ == '__main__':
    if sys.argv[1] == 'resolve':
        src = json.load(open(sys.argv[2]))
        res = [resolve(i) for i in src['fragments']]
        for r in res:
            print('%s %s %.2f-%.2f (%.1f s) ch%s ok=%s sentence=%s' % (r['id'], r['episode'], r['in'], r['out'], r['duration_s'],
                                                                     r['chapters'], r['duration_ok'], r['ends_on_sentence']))
        json.dump({'schema': 'e2a.learn.launch.fragments/v1', 'note': src.get('note', ''), 'fragments': res},
                  open(sys.argv[3], 'w'), indent=2, ensure_ascii=False)
