#!/usr/bin/env python3
"""E2A Script Integrity Validator (Coaching Challenge V3, 2026-12-10).

Born from the Triple Impact V2 B failure: eleven_v4 repeated the hook three times and, after the last line, started the
script again; the TTS *alignment* returned with the generation spread the INPUT text over the whole file and hid it.
So a take is only trusted after checking what was REALLY said:

  python3 tools/e2a_script_integrity.py --script script.json --audio take.mp3 --stt scribe_words.json \
      [--srt subs.srt] [--manifest out.json]

Checks (each PASS/FAIL, all reported):
  1. prompt   : the text sent to ElevenLabs = only the VOICEOVER lines (no markers, scene titles, timestamps, markdown,
                HOOK/SCENE/CTA/NARRATOR labels, braces, alternatives "A/B", URLs), tags short.
  2. words    : real STT words (Scribe on an UPLOADED file, never the TTS-node alignment) vs script, word by word
                (difflib): missing, extra, substituted. "2-3" == "two-three".
  3. repeats  : repeated 4-grams in the transcript that the script does not repeat (duplicated phrases / restarts).
  4. ending   : the last spoken sentence equals the script's last sentence and nothing is spoken after it.
  5. rate     : spoken words per second within 2.2-3.4 (Nathaniel ~2.8); far below = extra audio the STT may have missed.
  6. selfsim  : audio self-similarity scan (1.5 s windows); a repeated passage scores >= 0.70 (V2 B 0.77, clean takes ~0.6).
  7. subtitles: (optional) SRT text == script text.
Writes a manifest that ties the audio sha256 to the exact prompt and script version.
An automatic PASS does NOT replace human listening: the manifest always says perceptual_listening = PENDING (human).
"""
import argparse, difflib, hashlib, json, os, re, subprocess, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
NUM = {'2-3': 'two three', '3-2': 'three two', '2–3': 'two three', '3–2': 'three two'}
BAD = [r'VOICEOVER_SCRIPT', r'\bHOOK\b', r'\bSCENE\b', r'\bCTA\b', r'\bNARRATOR\b', r'\d+:\d+', r'#', r'\*\*', r'\{', r'\}',
       r'https?://', r'\[pause', r'\.\.\.', r'\n', r'\bOPTION [AB]\b', r'\bV\d\b']


def norm(t):
    t = t.lower()
    for k, v in NUM.items():
        t = t.replace(k, v)
    t = t.replace('-', ' ')
    return [w for w in re.sub(r"[^a-z' ]", ' ', t).split() if w]


def sentences(t):
    return [s.strip() for s in re.split(r'(?<=[.?!])\s+', t.strip()) if s.strip()]


def load(p, sr=16000):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.int16).astype(np.float32) / 32768


def selfsim(x, win=150, hop=50, gap=200):
    n, h = 400, 160; w = np.hanning(n)
    fr = np.lib.stride_tricks.sliding_window_view(x, n)[::h] * w
    S = np.abs(np.fft.rfft(fr, axis=1))[:, 5:120]
    B = np.log(S.reshape(len(S), -1, 5).mean(2) + 1e-6); B -= B.mean(1, keepdims=True)
    B /= np.linalg.norm(B, axis=1, keepdims=True) + 1e-9
    best = (0.0, 0, 0)
    for i in range(0, len(B) - win, hop):
        a = B[i:i + win].ravel()
        for j in range(i + gap, len(B) - win, 25):
            s = float(a @ B[j:j + win].ravel()) / win
            if s > best[0]:
                best = (s, i / 100, j / 100)
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--script', required=True); ap.add_argument('--audio', required=True); ap.add_argument('--stt')
    ap.add_argument('--srt'); ap.add_argument('--manifest'); ap.add_argument('--selfsim-max', type=float, default=0.70)
    a = ap.parse_args()
    import narrator
    sj = json.load(open(a.script))
    guard = None
    try:
        prompt = narrator.build_prompt(sj['lines'], sj.get('flow', 'continuous'))
    except SystemExit as e:      # legacy script that breaks a narrator guard (e.g. a long tag): still audit it
        guard = str(e); prompt = ' '.join(t for _, t in sj['lines'])
    text = re.sub(r'\[[^\]]*\]\s*', '', prompt).strip()
    rep = {'script': a.script, 'audio': a.audio}

    bad = [b for b in BAD if re.search(b, text)] + ([guard] if guard else [])
    rep['prompt'] = {'sent_to_elevenlabs': prompt, 'spoken_text': text, 'forbidden_hits': bad, 'verdict': 'PASS' if not bad else 'FAIL'}

    x = load(a.audio); dur = len(x) / 16000
    s, t1, t2 = selfsim(x)
    rep['selfsim'] = {'max': round(s, 2), 'at': [t1, t2], 'verdict': 'PASS' if s < a.selfsim_max else 'FAIL'}

    if a.stt:
        J = json.load(open(a.stt)); W = [w for w in (J['words'] if isinstance(J, dict) else J) if w.get('type', 'word') == 'word']
        heard = ' '.join(w['text'] for w in W)
        S, H = norm(text), norm(heard)
        sm = difflib.SequenceMatcher(a=S, b=H, autojunk=False)
        diffs = [{'op': op, 'expected': ' '.join(S[i1:i2]), 'heard': ' '.join(H[j1:j2])} for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal']
        rep['words'] = {'expected_n': len(S), 'heard_n': len(H), 'diffs': diffs, 'heard_text': heard, 'verdict': 'PASS' if not diffs else 'FAIL'}
        grams = lambda L: [' '.join(L[i:i + 4]) for i in range(len(L) - 3)]
        gs, gh = grams(S), grams(H)
        dup = sorted({g for g in gh if gh.count(g) > 1 and gh.count(g) > gs.count(g)})
        rep['repeats'] = {'extra_repeated_4grams': dup, 'verdict': 'PASS' if not dup else 'FAIL'}
        last_s = norm(sentences(text)[-1]); tail = H[-len(last_s):]
        rep['ending'] = {'expected_last': ' '.join(last_s), 'heard_last': ' '.join(tail), 'last_word_end_s': W[-1]['end'] if W else None,
                         'audio_end_s': round(dur, 2), 'verdict': 'PASS' if tail == last_s else 'FAIL'}
        span = (W[-1]['end'] - W[0]['start']) if W else 1
        r = len(H) / max(span, 1e-6)
        rep['rate'] = {'words_per_s': round(r, 2), 'verdict': 'PASS' if 2.2 <= r <= 3.4 else 'FAIL'}
    else:
        rep['words'] = rep['repeats'] = rep['ending'] = {'verdict': 'NOT RUN (no real STT words given)'}
        n = len(norm(text)); r = n / dur
        rep['rate'] = {'script_words_per_audio_s': round(r, 2), 'verdict': 'PASS' if 2.2 <= r <= 3.4 else 'FAIL'}

    if a.srt:
        st = ' '.join(l for l in open(a.srt).read().splitlines() if l and not l.strip().isdigit() and '-->' not in l)
        d = [op for op in difflib.SequenceMatcher(a=norm(text), b=norm(st), autojunk=False).get_opcodes() if op[0] != 'equal']
        rep['subtitles'] = {'diffs': len(d), 'verdict': 'PASS' if not d else 'FAIL'}

    rep['manifest'] = {'audio_sha256': hashlib.sha256(open(a.audio, 'rb').read()).hexdigest(),
                       'prompt_sha256': hashlib.sha256(prompt.encode()).hexdigest(), 'script_title': sj.get('title'),
                       'duration_s': round(dur, 3)}
    rep['perceptual_listening'] = 'PENDING (human)'
    checks = [k for k in ('prompt', 'words', 'repeats', 'ending', 'rate', 'selfsim', 'subtitles') if k in rep]
    rep['verdict'] = 'PASS' if all(rep[k]['verdict'] in ('PASS',) or rep[k]['verdict'].startswith('NOT RUN') for k in checks) else 'FAIL'
    for k in checks:
        print(f"{k:10s} {rep[k]['verdict']}")
    print('OVERALL', rep['verdict'], '| perceptual listening: PENDING (human)')
    if a.manifest:
        json.dump(rep, open(a.manifest, 'w'), indent=1)
    sys.exit(0 if rep['verdict'] == 'PASS' else 1)


if __name__ == '__main__':
    main()
