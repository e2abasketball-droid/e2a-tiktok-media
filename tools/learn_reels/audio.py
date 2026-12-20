"""Reel audio = E2A AUDIO SYSTEM V2 (port of template/tactical/episodes/ti/v2/_audio-tiv2.sh + _voice-tiv2.py).

  1 voice  : ONE continuous Nathaniel take used AS IS (no inserted pauses, no gate, no cuts inside the narration);
             only a LEAD of silence before it and the END card after it (both outside the narration).
  2 words  : reel-time words = real Scribe STT words of the take (+ LEAD), tag words removed. The TTS alignment is
             never used as proof of what was said.
  3 polish : HPF 70 Hz, -1.5 dB @250 Hz, +1.5 dB @3.2 kHz, gentle de-esser, 2:1 compression (dynamics kept).
  4 music  : original E2A bed from music/e2a_music.py (in-house synth, owned; --no-sfx = no basketball one-shots, so no
             bounce), gentle ducking from template/audio-mix.json (duckDb 4 / pauseMinSec 1.0), continuous bed.
  5 master : sum, ONE fixed gain to -14 LUFS, peak limiter only for true peak <= -1 dBTP. No loudnorm, no bus compression.
"""
import json
import os
import re
import subprocess

import numpy as np

from . import masters as M

SR = 48000
LEAD = 0.25
END = 2.6
MUSIC_UNDER = 14.0     # LU the bed sits under the processed voice (brief range 12-16)


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw)


def decode(path, sr=SR):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, dtype=np.float32).copy()


def stt_words(scribe_words, offset=LEAD):
    """Scribe word list ([{text|word, start, end, type?}]) -> reel words: spoken words only (no spacing / audio events /
    [tag] words), shifted by the lead-in; overlapping ends clipped."""
    out = []
    for w in scribe_words:
        t = (w.get('text') or w.get('word') or '').strip()
        if w.get('type') in ('spacing', 'audio_event') or not t or t.startswith('[') or t.endswith(']'):
            continue
        out.append({'text': t, 'start': round(float(w['start']) + offset, 3), 'end': round(float(w['end']) + offset, 3)})
    for a, b in zip(out, out[1:]):
        if a['end'] > b['start']:
            a['end'] = b['start']
    return out


def voice_track(raw, out_wav, last_word_end, head=0.0, fps=30):
    """lead-in + the take as is (optional head trim before the first narrated word) + END, frame-exact length"""
    x = decode(raw)
    h = int(head * SR)
    x = x[h:]
    if h:
        f = int(0.005 * SR)
        x[:f] *= np.linspace(0, 1, f)
    dur = LEAD + (last_word_end - LEAD) + END
    n = int(round(dur * fps)) * SR // fps
    y = np.concatenate([np.zeros(int(LEAD * SR), np.float32), x])
    if len(y) > n:          # the take's own tail after the last word: fade 0.15 s to silence (never cut a word)
        k = int(0.15 * SR)
        y = y[:n]
        y[-k:] *= np.linspace(1, 0, k)
    y = np.pad(y, (0, max(0, n - len(y))))
    p = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', out_wav],
                       input=y.tobytes())
    p.check_returncode()
    return round(n / SR, 3)


def loudness(path):
    r = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    tail = r[r.rfind('Summary:'):]
    g = lambda k: float(re.search(rf'{k}:\s+(-?[\d.]+|-inf)', tail).group(1)) if re.search(rf'{k}:\s+(-?[\d.]+)', tail) else None
    return {'I': g('I'), 'LRA': g('LRA'), 'TP': g('Peak')}


def build_mix(folder, words_json, duration, track='cine_a', drop_at=None, payoff_at=None, target=-14.0):
    """folder holds voice.wav; writes voice.proc.wav, music.mp3, mix.final.wav; returns a report dict"""
    v, vp, mu, mx = (os.path.join(folder, f) for f in ('voice.wav', 'voice.proc.wav', 'music.mp3', 'mix.final.wav'))
    run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-af', 'highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,'
         'deesser=i=0.3:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=2:attack=6:release=180:knee=6:makeup=1', '-ar', str(SR), '-c:a', 'pcm_s24le', vp])
    cmd = ['python3', os.path.join(M.REPO, 'music', 'e2a_music.py'), '--words', words_json, '--story', 'tactical', '--track', track,
           '--out', mu, '--duration', str(duration), '--history', '', '--voice', vp, '--no-sfx', '--soft-edges']
    if drop_at is not None:
        cmd += ['--drop-at', str(drop_at)]
    if payoff_at is not None:
        cmd += ['--payoff-at', str(payoff_at)]
    run(cmd, env={**os.environ, 'E2A_MIX_OVERRIDE': '{"silenceBeforePayoff": 0}'})
    # e2a_music.py leaves the bed ~21 LU under the voice; 07-music-audio.md: voice ~12-16 LU over music -> fixed bed gain
    lv, lm = loudness(vp)['I'], loudness(mu)['I']
    mgain = round(min(12.0, max(0.0, (lv - MUSIC_UNDER) - lm)), 2)
    tmp = os.path.join(folder, 'sum.tmp.wav')
    run(['ffmpeg', '-v', 'error', '-y', '-i', vp, '-i', mu, '-filter_complex',
         f'[0:a]aformat=channel_layouts=stereo[v];[1:a]aformat=channel_layouts=stereo,volume={mgain}dB[m];[v][m]amix=inputs=2:duration=first:normalize=0',
         '-ar', str(SR), '-c:a', 'pcm_f32le', tmp])
    pre = loudness(tmp)
    gain = round(target - pre['I'], 2)
    run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', f'volume={gain}dB,alimiter=limit=-2.2dB:level=disabled:attack=1:release=60:asc=1',
         '-ar', str(SR), '-c:a', 'pcm_s24le', mx])
    os.remove(tmp)
    post = loudness(mx)
    return {'track': track, 'voice_lufs': lv, 'music_lufs_raw': lm, 'music_gain_db': mgain, 'voice_over_music_lu': round(lv - lm - mgain, 1),
            'pre_master': pre, 'gain_db': gain, 'master': post, 'duration': duration,
            'pass': post['I'] is not None and abs(post['I'] - target) <= 1.0 and post['TP'] <= -1.0}
