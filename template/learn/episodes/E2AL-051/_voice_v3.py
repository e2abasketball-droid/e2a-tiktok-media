#!/usr/bin/env python3
"""E2AL-051 V3 narration (owner review 20 Dec 2026). Three takes, NONE regenerated:
  orig   public/e2al051/take-raw.mp3      the ONE continuous Nathaniel take (10 Dec, 2,498 cr), Scribe words e2al051.words.json
  patch  public/e2al051/patch-v3.mp3      ONE Nathaniel generation (20 Dec, 139 cr, eleven_v4, same tag, flow
         P2Zm7RtidoRQTKvxL70B node 5F0BXgduHU29ubtjrido gen zQdHFFQW1L9Aj8HXG7Ke), words e2al051.patch-v3.words.json:
         three sentences that describe the corrected spacing (the post stays high, at the elbow).
  outro  public/e2al051/outro-e2al001-take.mp3 = the E2AL-001 take (8 Dec, flow T2CWnWdCm6T4brdarq6x): its last line
         "E2A Learn. More than a game." (owner: reuse the VIDEO 1 track; 051's own read had a ~0.3 s gap E2A | Learn).
Whole sentences are swapped; every cut is the quietest 20 ms inside a silence MEASURED in the audio (envelope < -50 dBFS),
never at alignment times. No time-stretch, no inserted pauses beyond each sentence's own breath.
  python3 learn/episodes/E2AL-051/_voice_v3.py      (from template/) -> public/e2al051/voice.wav, script.json lines,
  e2al051.fit.words.json, voice-fit-v3.json
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
P = lambda f: os.path.join(T, 'public/e2al051', f)
OUT = P('voice.wav')
LEAD, TAIL = 2.2, 3.0
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
FADE = int(0.006 * SR)

# (line index, old sentence, new sentence, patch sentence index)
SWAPS = [
    (22, 'The baseline runner arrives in the short corner, and the post seals at the block.',
         'The baseline runner arrives in the short corner, and the post stays high, at the elbow.', 0),
    (41, 'One in the short corner, one at the post.', 'One in the short corner, one high at the elbow.', 1),
    (47, 'Ball to the corner, the runner fills the short corner, and the post seals.',
         'Ball to the corner, the runner fills the short corner, and the post stays high, at the elbow.', 2),
]
OUTRO_OLD, OUTRO_NEW = 'E2A Learn. More than a game.', 'E2A Learn. More than a game.'
OUTRO_SRC = (250.45, 253.60)   # in the 001 take: silence before "E2A" (speech 250.70) .. end of file (speech ends 253.30)
# 001 take words, measured on its envelope (the TTS alignment there runs ~0.18 s late): E2A Learn 250.70-251.92 (one breath),
# More than a game 252.30-253.30
OUTRO_WORDS = [('E2A', 250.70, 251.30), ('Learn.', 251.36, 251.92), ('More', 252.30, 252.46), ('than', 252.50, 252.62),
               ('a', 252.66, 252.72), ('game.', 252.76, 253.30)]


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def env(x, hop=0.01):
    n = int(hop * SR)
    m = len(x) // n
    e = np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1)) + 1e-9
    return 20 * np.log10(e), hop


def quiet_cut(x, a, b, db=-50):
    """quietest 20 ms inside the measured silence (< db) between a and b (s); fails if there is none"""
    e, h = env(x)
    i0, i1 = int(a / h), int(b / h) + 1
    idx = [i for i in range(i0, min(i1, len(e))) if e[i] < db]
    assert idx, ('no measured silence', a, b)
    # the longest run of silent frames, its quietest frame
    runs, cur = [], [idx[0]]
    for i in idx[1:]:
        if i == cur[-1] + 1:
            cur.append(i)
        else:
            runs.append(cur); cur = [i]
    runs.append(cur)
    r = max(runs, key=len)
    mid = r[len(r) // 2]
    lo, hi = max(r[0], mid - 3), min(r[-1], mid + 3)
    j = min(range(lo, hi + 1), key=lambda i: e[i])
    return (j + 0.5) * h, round(float(e[j]), 1)


def speech_rms(x, a, b):
    e, h = env(x[int(a * SR):int(b * SR)])
    act = e[e > -40]
    return float(np.mean(act)) if len(act) else -99


def main():
    S = json.load(open(os.path.join(D, 'script.json')))
    lines = S['lines']
    orig, patch, o001 = load(P('take-raw.mp3')), load(P('patch-v3.mp3')), load(P('outro-e2al001-take.mp3'))
    ow = json.load(open(os.path.join(D, 'e2al051.words.json')))
    pw = [w for w in json.load(open(os.path.join(D, 'e2al051.patch-v3.words.json'))) if not w['text'].startswith(('[',)) and
          w['text'] not in ('confident', 'coaching', 'tone,', 'natural', 'energy]')]
    # script tokens -> orig word index (same order as _voice.py: Scribe words aligned 1:1, hyphen splits only)
    fit_v2 = json.load(open(os.path.join(D, 'e2al051.fit.words.json'))) if os.path.exists(os.path.join(D, 'e2al051.fit.words.v2.json')) is False else json.load(open(os.path.join(D, 'e2al051.fit.words.v2.json')))
    if not os.path.exists(os.path.join(D, 'e2al051.fit.words.v2.json')):
        json.dump(fit_v2, open(os.path.join(D, 'e2al051.fit.words.v2.json'), 'w'))
    toks = [dict(w, start=w['start'] - LEAD, end=w['end'] - LEAD) for w in fit_v2]   # take time, per script token
    lines_v2 = S.get('lines_v2') or [list(l) for l in lines]

    # token spans of the old sentences
    def span(k, sent):
        idx = [i for i, t in enumerate(toks) if t['line'] == k]
        words = [t['text'] for t in (toks[i] for i in idx)]
        sw = sent.split()
        for q in range(len(words) - len(sw) + 1):
            if [norm(a) for a in words[q:q + len(sw)]] == [norm(b) for b in sw]:
                return idx[q], idx[q + len(sw) - 1]
        raise AssertionError((k, sent))

    # patch sentence pieces (patch time) split in its measured silences
    ends = [i for i, w in enumerate(pw) if w['text'].endswith('.')]
    assert len(ends) == 3, ends
    pc = [0.0]
    for e_ in ends[:2]:
        pc.append(quiet_cut(patch, pw[e_]['end'] - 0.35, pw[e_ + 1]['start'] + 0.1)[0])
    pc.append(len(patch) / SR)
    psent = [(pc[i], pc[i + 1]) for i in range(3)]
    pidx = [(0 if i == 0 else ends[i - 1] + 1, ends[i]) for i in range(3)]

    # level: patch / outro speech matched to the orig take around each swap
    report = {'swaps': [], 'cuts': []}
    segs = []        # (array, [(text, t_in_array_start, end, line)])
    cur = 0.0
    events = []
    for k, old, new, j in SWAPS:
        a, b = span(k, old)
        c0, l0 = quiet_cut(orig, toks[a - 1]['end'] - 0.05, toks[a]['start'] + 0.05)
        c1, l1 = quiet_cut(orig, toks[b]['end'] - 0.05, toks[b + 1]['start'] + 0.05)
        events.append(('patch', c0, c1, a, b, k, j, l0, l1))
    a = [i for i, t in enumerate(toks) if t['line'] == 52 and norm(t['text']) == 'e2a'][0]
    c0, l0 = quiet_cut(orig, toks[a - 1]['end'] - 0.05, toks[a]['start'] + 0.05)
    events.append(('outro', c0, len(orig) / SR, a, len(toks) - 1, 52, None, l0, None))

    out, words = [], []
    pos = 0.0     # orig take position
    t = 0.0       # output time

    def emit(x, s, e, word_list):
        nonlocal t
        seg = x[int(round(s * SR)):int(round(e * SR))].copy()
        seg[:FADE] *= np.linspace(0, 1, FADE); seg[-FADE:] *= np.linspace(1, 0, FADE)
        for (txt, ws, we, ln) in word_list:
            words.append({'text': txt, 'start': round(LEAD + t + ws - s, 3), 'end': round(LEAD + t + we - s, 3), 'line': ln})
        out.append(seg)
        t += len(seg) / SR

    def orig_words(s, e):
        return [(w['text'], w['start'], w['end'], w['line']) for w in toks if w['start'] >= s - 1e-6 and w['end'] <= e + 0.05]

    ref = speech_rms(orig, 130, 160)
    g_patch = 10 ** ((ref - speech_rms(patch, 0, len(patch) / SR)) / 20)
    g_out = 10 ** ((speech_rms(orig, 325, 332.3) - speech_rms(o001, 250.6, 253.4)) / 20)
    for ev in events:
        kind, c0, c1, a, b, k, j, l0, l1 = ev
        emit(orig, pos, c0, orig_words(pos, c0))
        if kind == 'patch':
            s, e = psent[j]
            i0, i1 = pidx[j]
            emit(patch * g_patch, s, e, [(w['text'], w['start'] - 0.1, w['end'] - 0.1, k) for w in pw[i0:i1 + 1]])
            report['swaps'].append({'line': k, 'orig_cut': [round(c0, 3), round(c1, 3)], 'orig_cut_db': [l0, l1],
                                    'patch_piece': [round(s, 3), round(e, 3)], 'new': SWAPS[[x[3] for x in SWAPS].index(j)][2]})
            pos = c1
        else:
            s, e = OUTRO_SRC
            emit(o001 * g_out, s, e, [(w, ws, we, 52) for w, ws, we in OUTRO_WORDS])
            report['outro'] = {'orig_cut': round(c0, 3), 'orig_cut_db': l0, 'src_001': list(OUTRO_SRC), 'gain_db': round(20 * np.log10(g_out), 2)}
            pos = len(orig) / SR
    voice = np.concatenate([np.zeros(int(LEAD * SR), np.float32)] + out + [np.zeros(int(TAIL * SR), np.float32)])
    pk = float(np.abs(voice).max())
    assert pk < 0.99, pk
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', OUT],
                   input=voice.tobytes(), check=True)
    # script lines
    new_lines = [list(l) for l in lines_v2]
    for k, old, new, j in SWAPS:
        assert old in new_lines[k][1], (k, old)
        new_lines[k][1] = new_lines[k][1].replace(old, new)
    S['lines_v2'] = lines_v2
    S['lines'] = new_lines
    S['v3'] = 'owner review 20 Dec: lines 22/41/47 sentence swapped from patch-v3.mp3; line 52 "E2A Learn. More than a game." from the E2AL-001 take'
    json.dump(S, open(os.path.join(D, 'script.json'), 'w'), indent=1, ensure_ascii=False)
    # every script token must have exactly one timed word, in order
    sc_toks = [(k, w) for k, (_, text) in enumerate(new_lines) for w in text.split()]
    assert [norm(w) for _, w in sc_toks] == [norm(w['text']) for w in words], 'word list != script'
    for (k, _), w in zip(sc_toks, words):
        w['line'] = k
    json.dump(words, open(os.path.join(D, 'e2al051.fit.words.json'), 'w'))
    report.update({'voice_s': round(len(voice) / SR, 3), 'lead': LEAD, 'tail': TAIL, 'peak': round(pk, 4),
                   'patch_gain_db': round(20 * np.log10(g_patch), 2), 'words': len(words)})
    json.dump(report, open(os.path.join(D, 'voice-fit-v3.json'), 'w'), indent=1)
    print(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
