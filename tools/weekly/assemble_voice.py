#!/usr/bin/env python3
"""E2A Weekly — splice voice segments from existing takes into one narration track (no regeneration).

Re-edits reuse takes: this cuts whole sentences at measured silences from one or more takes, joins them with
short equal-power fades and an optional pause, and remaps the word timings (real STT or TTS alignment) onto the
new timeline so build_v3/build_v4 can anchor scenes and captions.

plan.json:
{
  "sr": 48000,
  "takes": {"t1": {"wav": "/tmp/v2/voice/vo_main.wav", "words": "…/words.json"},
            "t2": {"wav": "/tmp/v4/voice/take.wav",  "words": "…/words_take2.json"}},
  "segments": [{"take": "t2", "a": 0.0, "b": 6.95, "label": "hookA", "gap": 0.0, "fade": 0.012}, …],
  "tail": 0.0
}
`gap` = silence inserted BEFORE the segment (seconds; keep small: the rule is no padding to reach a length).

Usage: assemble_voice.py plan.json --out voice.wav --words-out words.json [--report report.json]
"""
import argparse
import json
import subprocess
import wave

import numpy as np


def read_wav(path, sr):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 's16le', '-ac', '1', '-ar', str(sr), '-'],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def load_words(path):
    d = json.load(open(path))
    w = d['words'] if isinstance(d, dict) else d
    return [{'text': x.get('text', x.get('word')), 'start': float(x['start']), 'end': float(x['end'])} for x in w]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('plan')
    ap.add_argument('--out', required=True)
    ap.add_argument('--words-out', required=True)
    ap.add_argument('--report')
    a = ap.parse_args()
    plan = json.load(open(a.plan))
    sr = int(plan.get('sr', 48000))
    audio = {k: read_wav(v['wav'], sr) for k, v in plan['takes'].items()}
    words = {k: load_words(v['words']) for k, v in plan['takes'].items() if v.get('words')}

    out, out_words, segs, t = [], [], [], 0.0
    for s in plan['segments']:
        gap = float(s.get('gap', 0.0))
        if gap > 0:
            out.append(np.zeros(int(round(gap * sr)), np.float32)); t += gap
        x = audio[s['take']][int(round(s['a'] * sr)):int(round(s['b'] * sr))].copy()
        f = int(round(float(s.get('fade', 0.012)) * sr))
        if f > 0 and len(x) > 2 * f:
            ramp = np.sin(np.linspace(0, np.pi / 2, f)) ** 2
            x[:f] *= ramp; x[-f:] *= ramp[::-1]
        start = t
        for w in words.get(s['take'], []):
            mid = (w['start'] + w['end']) / 2
            if s['a'] <= mid < s['b']:
                out_words.append({'text': w['text'], 'start': round(start + max(0.0, w['start'] - s['a']), 3),
                                  'end': round(start + min(s['b'], w['end']) - s['a'], 3), 'seg': s.get('label', '')})
        out.append(x); t += len(x) / sr
        segs.append({'label': s.get('label', ''), 'take': s['take'], 'src': [s['a'], s['b']], 'out': [round(start, 3), round(t, 3)]})
    tail = float(plan.get('tail', 0.0))
    if tail > 0:
        out.append(np.zeros(int(round(tail * sr)), np.float32)); t += tail
    y = np.concatenate(out)
    pcm = (np.clip(y, -1, 1) * 32767).astype(np.int16)
    with wave.open(a.out, 'wb') as wv:
        wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(sr); wv.writeframes(pcm.tobytes())
    json.dump({'source': 'assemble_voice.py', 'duration': round(t, 3), 'words': out_words}, open(a.words_out, 'w'), indent=0)
    rep = {'duration': round(t, 3), 'segments': segs, 'words': len(out_words)}
    if a.report:
        json.dump(rep, open(a.report, 'w'), indent=1)
    print(json.dumps({'duration': rep['duration'], 'segments': len(segs), 'words': len(out_words)}))


if __name__ == '__main__':
    main()
