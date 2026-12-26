"""Editable subtitles from the real voice alignment (words.json) grouped by the on-screen caption windows (cues.json).
Writes: <out>.srt (full spoken words, platform captions) and <out>_onscreen.csv (styled on-screen text with times)."""
import json, sys, csv
words = json.load(open('/tmp/ose/edit/words.json'))
cues = json.load(open(sys.argv[1]))['cues']
out = sys.argv[2]
def ts(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'
wins = [c for c in cues if c['kind'] in ('caption', 'title')]
used = set(); blocks = []
for k, c in enumerate(wins):
    nxt = wins[k + 1]['start'] if k + 1 < len(wins) else 99.0   # windows made contiguous so no word falls in a gap
    ws = [i for i, w in enumerate(words) if (w['start'] + w['end']) / 2 < nxt and i not in used]
    while len(ws) > 1 and words[ws[-1]]['text'].lower() in ('and', 'a', 'the') and k + 1 < len(wins):
        ws.pop()   # a dangling conjunction/article reads better at the start of the next block
    if not ws: continue
    used.update(ws)
    a = max(c['start'], words[ws[0]]['start'] - 0.05); b = min(c['end'], words[ws[-1]]['end'] + 0.25) if c['kind'] != 'title' else c['end']
    if c['id'] == 'c21': b = 34.2
    blocks.append((a, b, ' '.join(words[i]['text'] for i in ws), c['id']))
missing = [words[i]['text'] for i in range(len(words)) if i not in used]
assert not missing, missing
with open(out + '.srt', 'w') as f:
    for k, (a, b, t, cid) in enumerate(blocks, 1):
        f.write(f'{k}\n{ts(a)} --> {ts(b)}\n{t}\n\n')
with open(out + '_onscreen.csv', 'w', newline='') as f:
    wr = csv.writer(f); wr.writerow(['cue', 'in_s', 'out_s', 'x', 'y', 'anchor', 'align', 'line', 'size_px', 'weight', 'text', 'orange_words', 'word_times_s'])
    for c in cues:
        if c['kind'] == 'caption':
            for li, l in enumerate(c['lines']):
                ws = l['words'] + (l['tail']['words'] if l.get('tail') else [])
                orange = [w['text'] for w in ws if (w.get('color') or l['color']) == 'orange'] + \
                         ([w['text'] for w in l['tail']['words']] if l.get('tail') and l['tail']['color'] == 'orange' else [])
                wr.writerow([c['id'], f"{c['start']:.3f}", f"{c['end']:.3f}", c['x'], c['y'], c['anchor'], c['align'], li + 1, l['size'], l['weight'],
                             ' '.join(w['text'] for w in ws), ' '.join(dict.fromkeys(orange)), ' '.join(f"{w['t']:.2f}" for w in ws)])
        elif c['kind'] == 'title':
            wr.writerow([c['id'], f"{c['start']:.3f}", f"{c['end']:.3f}", 540, 560, 'top', 'center', 1, 42, 600, 'E2A', '', f"{c['kicker']['t']:.2f}"])
            wr.writerow([c['id'], '', '', 540, 640, 'top', 'center', 2, 176, 800, 'SPAIN', 'SPAIN', f"{c['words'][0]['t']:.2f}"])
            wr.writerow([c['id'], '', '', 540, 830, 'top', 'center', 3, 106, 800, 'TEAM TOURS', '', ' '.join(f"{w['t']:.2f}" for w in c['words'][1:])])
        elif c['kind'] == 'end':
            wr.writerow([c['id'], f"{c['start']:.3f}", f"{c['end']:.3f}", 540, 820, 'top', 'center', 1, 44, 600, 'DM US', '', f"{c['cta_t']:.2f}"])
            wr.writerow([c['id'], '', '', 540, 880, 'top', 'center', 2, 132, 800, '"SPAIN"', 'SPAIN', f"{c['word_t']:.2f}"])
print(len(blocks), 'srt blocks')
