#!/usr/bin/env python3
"""E2A Learn V005 wave 2: PLACEHOLDER word timings for a new lesson that has NO voice take yet (no credits approved).

Same format as the fitted words of learn/tools/nlesson_voice.py ([{text, start, end, line}], the standard outro's six words
as line len(lines)), so the edit generator, SYS-7 reading checks and learn_qa run unchanged. Speech rate 132 wpm (median of
the 60 masters), word length by characters, punctuation gaps, the teaching pauses of the episode's voice-cfg.json, lead,
outro gap. Every entry carries "placeholder": true; the file name says it too. When the ONE Nathaniel take exists,
learn/tools/nlesson_voice.py writes fit.words.json and the edit re-anchors on the real words.
  python3 learn/episodes/E2AL-N03/est_words.py learn/episodes/E2AL-N05      (from template/) -> <ep>/est.words.json
"""
import json, os, sys

WPM = 132.0
REF_WORDS = [('E2A', 0.06, 0.70), ('Learn.', 0.86, 1.66), ('More', 1.78, 1.90), ('than', 1.98, 2.06),
             ('a', 2.14, 2.18), ('game.', 2.22, 2.84)]          # standard outro (learn/tools/nlesson_voice.py)


def estimate(ep):
    lines = json.load(open(os.path.join(ep, 'script.json')))['lines']
    cfg = json.load(open(os.path.join(ep, 'voice-cfg.json')))
    raw = []                                  # (k, word, base duration, gap after)
    for k, (_, text) in enumerate(lines):
        ws = text.split()
        for i, w in enumerate(ws):
            core = w.strip('.,:;!?')
            gap = 0.03
            if w.endswith(','):
                gap = 0.16
            elif w.endswith(('.', ':', '?', '!')):
                gap = 0.34
            if i == len(ws) - 1:
                gap = 0.34
            raw.append((k, w, 0.047 * len(core) + 0.094, gap))
    speech = sum(d + g for _, _, d, g in raw)
    scale = (len(raw) / WPM * 60.0) / speech  # speech span (without teaching pauses) = words / 132 wpm
    t = cfg['lead']
    out = []
    for i, (k, w, d, g) in enumerate(raw):
        out.append({'text': w, 'start': round(t, 3), 'end': round(t + d * scale, 3), 'line': k, 'placeholder': True})
        t += (d + g) * scale
        if i + 1 < len(raw) and raw[i + 1][0] != k:
            t += cfg['pauses'].get(str(k), 0.0)
    t = out[-1]['end'] + cfg['outro_gap']
    for w, a, b in REF_WORDS:
        out.append({'text': w, 'start': round(t + a, 3), 'end': round(t + b, 3), 'line': len(lines), 'placeholder': True})
    return out


if __name__ == '__main__':
    ep = sys.argv[1]
    w = estimate(ep)
    json.dump(w, open(os.path.join(ep, 'est.words.json'), 'w'))
    n = sum(1 for x in w if x['line'] < w[-1]['line'])
    print(f'{ep}: {n} words (+6 outro), voice ends {w[-7]["end"]:.1f} s, outro ends {w[-1]["end"]:.1f} s (PLACEHOLDER 132 wpm)')
