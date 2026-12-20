#!/usr/bin/env python3
"""Mix dropout audit (E2A Learn V004, 2026-12-20). Finds A-DROPOUT points in a FINAL mix / master audio track.

A-DROPOUT (operational definition used here, from the QC audits of E2AL-009/011/018-022/044-053/057/058): inside the
narrated part of the video the WHOLE mix (voice + music bed) falls to near digital silence for a short moment, while the
programme around it is playing. Cause found in V004: the ElevenLabs take is digital silence (< -80 dBFS) in its natural
pauses; in the intro section the synthesised E2A bed (music/e2a_music.py) plays only pads whose 0.35 s attack / 0.4 s
release leave a ~0.2 s hole at every bar line. When a narration pause meets a pad hole the mix drops to -60..-85 dBFS.
Elsewhere the bed covers the pauses (-35..-45 dBFS), so the drop is heard as a cut.

Detection: 10 ms RMS windows; a run of >= --min-ms below --thr dBFS whose surroundings (the 1.5 s before and after,
run excluded) have a median level above --ctx dBFS. Optional --music: the bed level inside the run (same timeline as the
master, e.g. public/e2alNNN/music.mp3) to attribute the cause. Optional --props: words around the run.

  python3 learn/tools/mix_dropout_audit.py master.m4a [--music music.mp3] [--props props.json] [--start 2.6] [--json out.json]
"""
import argparse, json, subprocess, sys
import numpy as np

SR = 48000
WIN = 0.01


def load(path, sr=SR, ss=None, t=None):
    cmd = ['ffmpeg', '-nostdin', '-v', 'error']
    if ss is not None:
        cmd += ['-ss', str(ss)]
    if t is not None:
        cmd += ['-t', str(t)]
    cmd += ['-i', path, '-vn', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32).copy()


def env_db(x, win=WIN, sr=SR):
    n = int(round(win * sr))
    m = len(x) // n
    return 20 * np.log10(np.sqrt((x[:m * n].astype(np.float64).reshape(m, n) ** 2).mean(1)) + 1e-9)


def find_dropouts(db, thr=-55.0, min_ms=40, ctx=-40.0, ctx_s=1.5, start_s=0.0, end_s=None, win=WIN):
    """Runs of env windows below thr (len >= min_ms) inside a playing programme (median of the context > ctx)."""
    m = len(db)
    end_i = m if end_s is None else min(m, int(end_s / win))
    low = db < thr
    out, i = [], max(0, int(start_s / win))
    k = int(ctx_s / win)
    while i < end_i:
        if not low[i]:
            i += 1
            continue
        j = i
        while j < m and low[j]:
            j += 1
        dur_ms = (j - i) * win * 1000
        if dur_ms + 1e-6 >= min_ms and i > 0 and j < m:
            pre, post = db[max(0, i - k):i], db[j:j + k]
            cpre, cpost = float(np.median(pre)), float(np.median(post))
            if min(cpre, cpost) > ctx:
                out.append({'t': round(i * win, 3), 'end': round(j * win, 3), 'ms': round(dur_ms),
                            'floor_db': round(float(db[i:j].min()), 1), 'mean_db': round(float(db[i:j].mean()), 1),
                            'ctx_pre_db': round(cpre, 1), 'ctx_post_db': round(cpost, 1),
                            'depth_db': round(min(cpre, cpost) - float(db[i:j].mean()), 1)})
        i = j
    return out


def words_of(props_path):
    p = json.load(open(props_path))
    ep = p.get('episode', p)
    return ep.get('words', [])


def context_words(words, t0, t1):
    before = [w for w in words if w['start'] < t0][-3:]
    after = [w for w in words if w['start'] >= t0][:3]
    return ' '.join(w['text'] for w in before) + ' | ' + ' '.join(w['text'] for w in after)


def fmt(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('audio')
    ap.add_argument('--music')
    ap.add_argument('--props')
    ap.add_argument('--thr', type=float, default=-55.0)
    ap.add_argument('--min-ms', type=float, default=40)
    ap.add_argument('--ctx', type=float, default=-40.0)
    ap.add_argument('--start', type=float, help='ignore runs before this second (default: first narrated word - 0.2 s)')
    ap.add_argument('--end', type=float, help='ignore runs after this second (default: last narrated word + 0.2 s)')
    ap.add_argument('--json')
    a = ap.parse_args()
    words = words_of(a.props) if a.props else []
    start = a.start if a.start is not None else (words[0]['start'] - 0.2 if words else 0.0)
    end = a.end if a.end is not None else (words[-1]['end'] + 0.2 if words else None)
    x = load(a.audio)
    db = env_db(x)
    res = find_dropouts(db, a.thr, a.min_ms, a.ctx, start_s=start, end_s=end)
    mdb = env_db(load(a.music)) if a.music else None
    for r in res:
        if mdb is not None:
            i0, i1 = int(r['t'] / WIN), int(r['end'] / WIN)
            seg = mdb[i0:i1] if i1 <= len(mdb) else mdb[i0:]
            r['music_mean_db'] = round(float(seg.mean()), 1) if len(seg) else None
            r['music_ctx_db'] = round(float(np.median(mdb[max(0, i0 - 150):i0 + 150])), 1)
            r['cause'] = 'bed hole + narration pause' if (r['music_mean_db'] is not None and r['music_mean_db'] < r['music_ctx_db'] - 10) else 'other'
        if words:
            r['words'] = context_words(words, r['t'], r['end'])
    rep = {'audio': a.audio, 'thr_db': a.thr, 'min_ms': a.min_ms, 'ctx_db': a.ctx, 'start_s': round(start, 3),
           'end_s': None if end is None else round(end, 3), 'duration_s': round(len(x) / SR, 3), 'dropouts': res}
    for r in res:
        print(f"{fmt(r['t'])}  {r['ms']:4d} ms  mean {r['mean_db']:6.1f}  ctx {r['ctx_pre_db']:6.1f}/{r['ctx_post_db']:6.1f}  "
              f"depth {r['depth_db']:5.1f}  {r.get('cause', '')}  {r.get('words', '')}")
    print(f"{len(res)} dropout(s)")
    if a.json:
        json.dump(rep, open(a.json, 'w'), indent=1)
    return 0


if __name__ == '__main__':
    sys.exit(main())
