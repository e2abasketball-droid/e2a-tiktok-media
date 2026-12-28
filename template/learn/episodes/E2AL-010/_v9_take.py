#!/usr/bin/env python3
"""E2AL-010 V9 (owner review 2026-12-28): the narration take rebuilt from its SOURCES with measured-pause cuts
(same method as E2AL-005 _v5_take.py, the E2AL-004 V6 root fix: every cut inside a MEASURED pause, no remnants).

  orig  public/e2al010/take-raw.mp3        the ONE original Nathaniel take (8 Dec, 4,998 cr): every unchanged line
  p3    public/e2al010/take-raw.v3.flac    the 4 V3 patch lines (11 Dec), copied sample for sample
  p9    public/e2al010/patch-v9.mp3        the 14 V9 lines (28 Dec, ONE generation, 596 cr, flow 7BlN3mCNtgQz3X23Q5ey;
                                           words = real Scribe STT of the take, patch-v9.stt.json)

Patch lines are gain-matched to the median active-speech RMS of the original lines and padded with 0.30 s of digital
silence. Nothing is time-stretched or pitch-shifted. Never regenerate any of the takes.
  python3 learn/episodes/E2AL-010/_v9_take.py      (from template/)
  -> public/e2al010/take-raw.v9.flac, learn/episodes/E2AL-010/e2al010.words.v9.json, v9-take.json (report)
"""
import json, os, re, sys
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'learn', 'tools'))
from v3_splice import load, measured_gap_cut, active_rms, segment, SR  # noqa: E402
import subprocess  # noqa: E402

norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
PAD = 0.30
FADE = 0.012


def stt_words(p):
    d = json.load(open(p))
    ws = d['words'] if isinstance(d, dict) else d
    out, intag = [], False
    for w in ws:
        if w.get('type', 'word') != 'word':
            continue
        t = w.get('text', w.get('w', '')).strip()
        if t.startswith('['):
            intag = True
        if t and not intag:
            out.append({'w': t, 's': float(w['start']), 'e': float(w['end'])})
        if intag and t.endswith(']'):
            intag = False
    return out


def match_patch(toks, texts):
    """map STT tokens onto the script words line by line (STT may split / merge numbers or spell 'E2A'): returns per
    line a list of {w (script word), s, e}. Tokens are consumed greedily by normalized character content."""
    out, i = [], 0
    for t in texts:
        seg = []
        for word in t.split():
            target, acc, s0, e0 = norm(word), '', None, None
            while i < len(toks) and len(acc) < len(target):
                nt = norm(toks[i]['w'])
                if s0 is None:
                    s0 = toks[i]['s']
                acc += nt
                e0 = toks[i]['e']
                i += 1
            assert acc == target or (target in ('e', 'two', 'a') and acc), (word, acc, t)
            seg.append({'w': word, 's': s0, 'e': e0})
        out.append(seg)
    assert i == len(toks), ('unused STT tokens', [x['w'] for x in toks[i:]])
    return out


def piece(x, a, b, gain=1.0, fade=True):
    y = x[int(round(a * SR)):int(round(b * SR))].astype(np.float32).copy() * gain
    if fade:
        n = int(FADE * SR)
        y[:n] *= np.linspace(0, 1, n)
        y[-n:] *= np.linspace(1, 0, n)
    return y


def main():
    sc = json.load(open(os.path.join(D, 'script.json')))
    v2 = json.load(open(os.path.join(D, 'script.V2.json')))['lines']
    v4 = json.load(open(os.path.join(D, 'script.V3.json')))
    lines, src = sc['lines'], sc['v9_src']
    x = load(os.path.join(T, 'public/e2al010/take-raw.mp3'))
    x3 = load(os.path.join(T, 'public/e2al010/take-raw.v3.flac'))
    px = load(os.path.join(T, 'public/e2al010/patch-v9.mp3'))
    OL = segment(json.load(open(os.path.join(D, 'e2al010.words.V2.json'))), [t for _, t in v2], 'orig')
    # V6 changed line 58 to 'D three' by a words-only splice; the V3 take still says 'D five' (line 58 is a p9 line in V9)
    W3 = segment(json.load(open(os.path.join(D, 'e2al010.words.v3.json'))), [t.replace('D three stops', 'D five stops') for _, t in v4['lines']], 'v3')
    # ---- orig: cut between every pair of V2 lines in the measured pause (root fix)
    ocut = [0.0] + [measured_gap_cut(x, OL[k - 1][-1]['e'], OL[k][0]['s']) for k in range(1, len(OL))] + [len(x) / SR]
    # ---- p3: the V3 patch pieces inside take-raw.v3.flac (v3-splice.json pieces are concatenated, patches padded 0.30 s)
    # located by their digital-silence pads (exact zeros >= 0.2 s on both sides), checked against the V3 word times
    # (010: lines 3 and 4 are adjacent patches, their pads merge, so the pieces are located from v3-splice.json: every
    #  piece's length in the V3 take = its cut length (+ 2 x 0.30 s pad for a patch); sample-accurate like v3_splice)
    spl = json.load(open(os.path.join(D, 'v3-splice.json')))['lines']
    z = (np.abs(x3) < 1e-7).astype(np.int8)
    dz = np.diff(np.concatenate([[0], z, [0]]))
    runs = [(a_ / SR, b_ / SR) for a_, b_ in zip(np.where(dz == 1)[0], np.where(dz == -1)[0]) if b_ - a_ > 0.2 * SR]
    p3, pos = {}, 0
    for r in spl:
        n0 = int(round(r['cut'][0] * SR)); n1 = int(round(r['cut'][1] * SR))
        if r['src'] == 'patch':
            a, b = (pos + int(PAD * SR)) / SR, (pos + int(PAD * SR) + n1 - n0) / SR
            # snap to the measured digital-silence pads (accumulated rounding drifts a few ms)
            ea = [r1 for r0, r1 in runs if abs(r1 - a) < 0.08 or (r1 - r0 > 0.5 and abs(r0 + PAD - a) < 0.08)]
            sb = [r0 for r0, r1 in runs if abs(r0 - b) < 0.08 or (r1 - r0 > 0.5 and abs(r1 - PAD - b) < 0.08)]
            a = min(ea, key=lambda v: abs(v - a)) if ea else a
            b = min(sb, key=lambda v: abs(v - b)) if sb else b
            l3 = r['line']
            assert a - 0.05 < W3[l3][0]['s'] and W3[l3][-1]['e'] < b + 0.3, (l3, a, b)
            p3[r['old']] = (a, b, l3)
            pos += int(PAD * SR) * 2 + n1 - n0
        else:
            pos += n1 - n0
    assert abs(pos - len(x3)) < 0.2 * SR, (pos, len(x3))
    # ---- p5: STT words, line segmentation, measured cuts
    ptexts = [lines[i][1] for i, s in enumerate(src) if s[0] == 'p9']
    PW = match_patch(stt_words(os.path.join(D, 'patch-v9.stt.json')), ptexts)
    pc = [0.0] + [measured_gap_cut(px, PW[j - 1][-1]['e'], PW[j][0]['s']) for j in range(1, len(PW))] + [len(px) / SR]
    # ---- p6: the delayed-trap patch (owner choice 16 Dec 11:31Z, ONE generation 168 cr), same method as p5
    PX = {'p9': (px, PW, pc)}
    if any(s_[0] == 'p6' for s_ in src):
        px6 = load(os.path.join(T, 'public/e2al010/patch-v5b.mp3'))
        PW6 = match_patch(stt_words(os.path.join(D, 'patch-v5b.stt.json')), [lines[i][1] for i, s_ in enumerate(src) if s_[0] == 'p6'])
        pc6 = [0.0] + [measured_gap_cut(px6, PW6[j - 1][-1]['e'], PW6[j][0]['s']) for j in range(1, len(PW6))] + [len(px6) / SR]
        PX['p6'] = (px6, PW6, pc6)
    JJ = {'p9': 0, 'p6': 0}
    # reference level for patch lines: active RMS of the original take's lines
    ref_all = np.median([active_rms(x[int(l[0]['s'] * SR):int(l[-1]['e'] * SR)]) for l in OL])
    parts, words, rep, t, j = [], [], [], 0.0, 0
    k = 0
    while k < len(lines):
        kind, old = src[k]
        if kind == 'orig':
            # a run of contiguous original lines is copied as ONE piece (no cut inside)
            k1 = k
            while k1 + 1 < len(lines) and src[k1 + 1][0] == 'orig' and src[k1 + 1][1] == src[k1][1] + 1:
                k1 += 1
            a0, b0 = ocut[old], ocut[src[k1][1] + 1]
            y = piece(x, a0, b0, fade=False)
            for kk in range(k, k1 + 1):
                for w in OL[src[kk][1]]:
                    words.append({'w': w['w'], 's': round(w['s'] - a0 + t, 3), 'e': round(w['e'] - a0 + t, 3), 'line': kk})
            rep.append({'lines': [k, k1], 'src': 'orig', 'v2': [old, src[k1][1]], 'cut': [round(a0, 4), round(b0, 4)]})
            k = k1 + 1
        elif kind == 'p3':
            a0, b0, l3 = p3[old]
            y = np.concatenate([np.zeros(int(PAD * SR), np.float32), piece(x3, a0, b0, fade=False), np.zeros(int(PAD * SR), np.float32)])
            w3 = W3[l3]
            for w in w3:
                words.append({'w': w['w'], 's': round(w['s'] - a0 + PAD + t, 3), 'e': round(w['e'] - a0 + PAD + t, 3), 'line': k})
            rep.append({'lines': [k, k], 'src': 'p3', 'v2': old, 'cut_v3': [round(a0, 4), round(b0, 4)]})
            k += 1
        else:
            qx, QW, qc = PX[kind]
            j = JJ[kind]
            a0, b0 = qc[j], qc[j + 1]
            g = ref_all / active_rms(qx[int(QW[j][0]['s'] * SR):int(QW[j][-1]['e'] * SR)])
            y = np.concatenate([np.zeros(int(PAD * SR), np.float32), piece(qx, a0, b0, g), np.zeros(int(PAD * SR), np.float32)])
            for w in QW[j]:
                words.append({'w': w['w'], 's': round(w['s'] - a0 + PAD + t, 3), 'e': round(w['e'] - a0 + PAD + t, 3), 'line': k})
            rep.append({'lines': [k, k], 'src': kind, 'v2': old, 'cut': [round(a0, 4), round(b0, 4)], 'gain_db': round(20 * np.log10(g), 2)})
            JJ[kind] += 1
            k += 1
        rep[-1]['out'] = [round(t, 4), round(t + len(y) / SR, 4)]
        parts.append(y)
        t += len(y) / SR
    out = np.concatenate(parts)
    peak = float(np.abs(out).max())
    assert peak < 1.0, peak
    segment([{'w': w['w']} for w in words], [tx for _, tx in lines], 'v9')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'flac',
                    os.path.join(T, 'public/e2al010/take-raw.v9.flac')], input=out.astype(np.float32).tobytes(), check=True)
    json.dump([{'w': w['w'], 's': w['s'], 'e': w['e']} for w in words], open(os.path.join(D, 'e2al010.words.v9.json'), 'w'))
    # cut levels (each cut must sit in silence: -50 dB or lower within +-15 ms)
    lv = lambda z, c: round(float(20 * np.log10(np.sqrt(np.mean(z[max(0, int((c - 0.015) * SR)):int((c + 0.015) * SR)] ** 2)) + 1e-9)), 1)
    loud = [(r['lines'], r.get('cut')) for r in rep if r['src'] == 'orig' and (lv(x, r['cut'][0]) > -50 or lv(x, r['cut'][1]) > -50)]
    loud += [(r['lines'], r['cut']) for r in rep if r['src'] in PX and (lv(PX[r['src']][0], r['cut'][0]) > -50 or lv(PX[r['src']][0], r['cut'][1]) > -50)]
    json.dump({'v9_take_s': round(len(out) / SR, 3), 'peak': round(peak, 4), 'loud_cuts': loud, 'pieces': rep},
              open(os.path.join(D, 'v9-take.json'), 'w'), indent=1)
    print('V9 take', round(len(out) / SR, 2), 's,', len(rep), 'pieces, loud cuts:', loud)


if __name__ == '__main__':
    main()
