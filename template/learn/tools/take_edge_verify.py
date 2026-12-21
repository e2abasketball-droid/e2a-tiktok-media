#!/usr/bin/env python3
"""Take-edge verifier (E2A Learn V005, 21 Dec 2026). ORIGIN: copied from the 16 Dec cut-word audit
(/mnt/project-files/E2A_LEARN/AUDITORIA_AUDIO_PALABRAS_CORTADAS/herramientas/verify.py, validated there on 004 V4 -> 4
known remnants found, 004 V5 -> 0). Changes in V005: importable `verify_edges(master_path, take_paths)` returning the
records; `main()` unchanged in behaviour. 0 credits (no STT): evidence is by signal against the ElevenLabs take(s).

Edge-continuity audit of a final Learn master against the ElevenLabs take(s).

For every pause in the master narration (>= 0.2 s without strong voice) we take the 1.0 s of master audio that ENDS at
the pause (END edge) and the 1.0 s that STARTS after it (START edge), find it in the take by normalized
cross-correlation (8 kHz, speech band), and look at what the TAKE has right after the END edge / right before the START
edge. If the take is still speaking there, the master cut through a word:
  END   + take still voiced  -> word cut at the end of a piece; if the piece is a short isolated island = REMNANT
  START + take voiced before -> clipped onset (first word starts late)

  python3 verify.py master.wav take1 [take2 ...] --json out.json
"""
import argparse, json, subprocess, sys
import numpy as np

SR = 8000
HOP = 0.0025


def load(p, sr=SR):
    return np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(sr),
                                         '-af', 'highpass=f=200,lowpass=f=3600', '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def env_db(x, win):
    w = int(win * SR); h = int(HOP * SR)
    c = np.concatenate([[0], np.cumsum(x.astype(np.float64) ** 2)])
    idx = np.arange(0, len(x) - w, h)
    return 10 * np.log10((c[idx + w] - c[idx]) / w + 1e-12), idx


def lvl(x, a, b):
    a, b = max(0, int(a * SR)), min(len(x), int(b * SR))
    if b <= a:
        return -120.0
    return float(10 * np.log10(np.mean(x[a:b].astype(np.float64) ** 2) + 1e-12))


class Take:
    def __init__(self, path):
        self.path = path
        self.x = load(path)
        n = 1
        while n < len(self.x) + SR * 2:
            n *= 2
        self.n = n
        self.F = np.fft.rfft(self.x, n)
        self.c = np.concatenate([[0], np.cumsum(self.x.astype(np.float64) ** 2)])

    def find(self, w):
        L = len(w)
        r = np.fft.irfft(self.F * np.conj(np.fft.rfft(w, self.n)), self.n)[:len(self.x) - L]
        e = self.c[L:L + len(r)] - self.c[:len(r)]
        nc = r / (np.sqrt(e * np.sum(w.astype(np.float64) ** 2)) + 1e-9)
        nc[e < 1e-7 * L] = 0
        i = int(np.argmax(nc))
        return i / SR, float(nc[i])


def verify_edges(master_path, take_paths, master=None):
    """All END/START edges of the master's narration pauses with their flag (REMNANT / END-CUT / CLIPPED-ONSET /
    nomatch / ''). `master` = already loaded 8 kHz band-passed signal (optional)."""
    m = load(master_path) if master is None else master
    takes = [Take(p) for p in take_paths]
    e20, idx = env_db(m, 0.02)
    peak = np.percentile(e20, 97)
    v = e20 > peak - 22
    t = idx / SR + 0.01
    # islands of strong voice, gaps < 0.15 s merged
    runs, i, n = [], 0, len(v)
    while i < n:
        if v[i]:
            j = i
            while j < n and v[j]:
                j += 1
            if runs and t[i] - runs[-1][1] < 0.15:
                runs[-1][1] = t[j - 1]
            else:
                runs.append([t[i], t[j - 1]])
            i = j
        else:
            i += 1
    out = []
    WIN = 1.0
    for k in range(len(runs) - 1):
        a_end, b_start = runs[k][1], runs[k + 1][0]
        if b_start - a_end < 0.2:
            continue
        fl = lvl(m, a_end + 0.08, b_start - 0.08)            # pause floor (music)
        # refine END: walk forward while the 5 ms level is > floor + 6 dB
        te = a_end
        while te < b_start - 0.05 and lvl(m, te, te + 0.005) > fl + 6:
            te += 0.0025
        ts = b_start
        while ts > te + 0.05 and lvl(m, ts - 0.005, ts) > fl + 6:
            ts -= 0.0025
        isl = runs[k][1] - runs[k][0]
        gap_before = runs[k][0] - runs[k - 1][1] if k > 0 else 9
        for kind, w0 in (('END', te - WIN), ('START', ts)):
            w = m[int(w0 * SR):int((w0 + WIN) * SR)]
            best = max(((tk,) + tk.find(w) for tk in takes), key=lambda r: r[2])
            tk, pos, cc = best
            x = tk.x
            if kind == 'END':
                p = pos + WIN
                ref = max(lvl(x, p - s - 0.05, p - s) for s in np.arange(0, 0.6, 0.05))
                after = lvl(x, p + 0.005, p + 0.06)
                cont = after - ref
            else:
                p = pos
                ref = max(lvl(x, p + s, p + s + 0.05) for s in np.arange(0, 0.6, 0.05))
                after = lvl(x, p - 0.06, p - 0.005)
                cont = after - ref
            out.append(dict(kind=kind, t=round(te if kind == 'END' else ts, 3), take=tk.path.split('/')[-1],
                            take_t=round(p, 3), match=round(cc, 2), take_cont_db=round(cont, 1),
                            island_s=round(isl, 3), gap_before_s=round(gap_before, 2), pause_s=round(b_start - a_end, 2)))
    for o in out:
        o['flag'] = ''
        if o['match'] >= 0.45 and o['take_cont_db'] > -28:
            if o['kind'] == 'END':
                o['flag'] = 'REMNANT' if (o['island_s'] < 0.45 and o['gap_before_s'] >= 0.04) else 'END-CUT'
            else:
                o['flag'] = 'CLIPPED-ONSET'
        elif o['match'] < 0.45:
            o['flag'] = 'nomatch'
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('master')
    ap.add_argument('takes', nargs='+')
    ap.add_argument('--json')
    a = ap.parse_args()
    out = verify_edges(a.master, a.takes)
    for o in out:
        if o['flag']:
            tt = o['t']
            print('%-5s %7.3f (%d:%05.2f) %-13s take %s@%.2f match %.2f cont %.1f dB island %.2f s gapb %.2f pause %.2f' % (
                o['kind'], tt, tt // 60, tt % 60, o['flag'], o['take'], o['take_t'], o['match'], o['take_cont_db'],
                o['island_s'], o['gap_before_s'], o['pause_s']))
    print('edges', len(out), 'flags', {f: sum(o['flag'] == f for o in out) for f in ('REMNANT', 'END-CUT', 'CLIPPED-ONSET', 'nomatch')})
    if a.json:
        json.dump(out, open(a.json, 'w'), indent=1)


if __name__ == '__main__':
    main()
