#!/usr/bin/env python3
"""E2A Graphics Engine V2: places finished stems under an edit and brings the sum to the delivery level.

  python3 tools/gev2/audio_finish.py audio.json out.wav      (called by template/scripts/gev2-export.mjs)
audio.json = {"duration", "start", "total", "lufs": -14, "tp": -1, "tracks": [{"src", "from", "at", "dur"?, "gainDb", "fadeIn", "fadeOut"}]}
`from` = second of the file, `at` = second of the piece where it begins. Loudness as in tools/audio/e2a_sound_events.py: ONE fixed gain, then a
peak limiter; no compression and no loudness riding, so the dynamics of voice and music survive. Generates nothing.
"""
import json, os, subprocess, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'audio'))
from e2a_sound_events import lufs_tp  # noqa: E402  (the meter of the repository)


def place(spec, out):
    dur, start, total = spec['duration'], spec.get('start', 0.0), spec.get('total', spec['duration'])
    ins, fc, names = [], [], []
    for i, t in enumerate(spec['tracks']):
        at, frm = float(t.get('at', 0.0)), float(t.get('from', 0.0))
        length = min(total - at, float(t.get('dur', 1e9)))   # dur: only this many seconds of the file (bars of a track that are repeated)
        ins += ['-ss', f'{frm:.4f}', '-t', f'{length:.4f}', '-i', t['src']]
        fo = float(t.get('fadeOut', 0.4))
        fc.append(f'[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={float(t.get("gainDb", 0))}dB,afade=t=in:d={float(t.get("fadeIn", 0.05))},'
                  f'afade=t=out:st={max(0.0, length - fo):.4f}:d={fo},adelay={int(round(at * 1000))}:all=1,apad=whole_dur={total:.4f}[a{i}]')
        names.append(f'[a{i}]')
    fc.append(f'{"".join(names)}amix=inputs={len(names)}:duration=longest:normalize=0,atrim={start:.4f}:{start + dur:.4f},asetpts=PTS-STARTPTS')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-ar', '48000', '-c:a', 'pcm_f32le', out], check=True)


def finish(spec, out):
    tmp = out + '.sum.wav'
    place(spec, tmp)
    lufs, tp = float(spec.get('lufs', -14)), float(spec.get('tp', -1))
    i0, _, p0 = lufs_tp(tmp)
    gain, limit = round(lufs - i0, 2), tp - 0.6
    for _ in range(4):  # the limiter may take a little loudness away: correct the one gain, never the dynamics
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', f'volume={gain}dB,alimiter=limit={limit}dB:level=disabled:attack=1:release=60:asc=1', '-ar', '48000', '-c:a', 'pcm_s24le', out], check=True)
        i1, lra, p1 = lufs_tp(out)
        if p1 > tp:
            limit -= p1 - tp + 0.2
        elif abs(i1 - lufs) > 0.3:
            gain = round(gain + lufs - i1, 2)
        else:
            break
    os.remove(tmp)
    return {'source_lufs': i0, 'source_tp': p0, 'gain_db': gain, 'lufs': i1, 'lra': lra, 'true_peak': p1, 'pass': abs(i1 - lufs) <= 1 and p1 <= tp}


if __name__ == '__main__':
    print(json.dumps(finish(json.load(open(sys.argv[1])), sys.argv[2])))
