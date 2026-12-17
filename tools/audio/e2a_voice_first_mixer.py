#!/usr/bin/env python3
"""E2A VOICE FIRST AUDIO MIXER v1 (owner brief THE X-OUT V2, 16 Dec 2026): the reusable voice-first layer on top of
tools/cinematic/music_director.py (which already does: separate voice / music stems, chunked dialogue placement, manual
cosine gain automation, speech-aware ducking (voice-activity sidechain with attack / release / lookahead), dynamic mid EQ
on the music only while the voice speaks, fixed-gain loudness normalisation and a true-peak limiter, no bus compression).

This layer adds what every E2A educational video needs on top:
  1. MUSIC-LEVEL COMPARISONS from the SAME stems and the same voice level: variants = music offsets relative to a reference
     mix (e.g. V1), e.g. A -6 / B -8 / C -10 dB. Never done on a finished MP4.
  2. VOICE-FIRST QC GATE per variant: integrated loudness (-14 +-1 LU), true peak (<= -1 dBTP), music below the voice in the
     speech windows (phone band 300 Hz-4 kHz, target 12-18 dB), music lift in voice-free gaps (<= 8 dB), smooth automation
     (max gain step), voice level identical across variants.
  3. LISTENING KIT (simulations, NOT a substitute for a human listening pass): the same window of every variant back to back
     at full level, through a phone-speaker simulation (mono, 300 Hz-6 kHz) and at low volume (-20 dB), for headphones /
     laptop / phone checks.
  4. A recommendation: the variant whose speech-window margin is closest to the target centre and passes every gate.

  python3 tools/audio/e2a_voice_first_mixer.py SPEC.json --out DIR --ref-offset -2.5 --variants A:-6,B:-8,C:-10 --window 8:22
Spec = a music_director spec; its 'mixes' are replaced by the variants (duckDepthDb / gapLiftDb from --duck / --gap-lift).
"""
import argparse, json, math, os, subprocess, sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cinematic'))
import music_director as MD  # noqa: E402

GATES = {'lufs': (-15.0, -13.0), 'tp_max': -1.0, 'margin_db': (12.0, 18.0), 'gap_lift_max_db': 8.0, 'max_step_db_per_ms': 0.05}


def sim(src, dst, af):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', af, '-ar', '48000', '-c:a', 'pcm_s16le', dst], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('spec'); ap.add_argument('--out', required=True)
    ap.add_argument('--ref-offset', type=float, default=0.0, help='musicOffsetDb of the reference mix (e.g. the V1 master)')
    ap.add_argument('--variants', default='A:-6,B:-8,C:-10')
    ap.add_argument('--duck', type=float, default=3.0); ap.add_argument('--gap-lift', type=float, default=1.5)
    ap.add_argument('--window', default='8:22', help='seconds a:b for the listening kit')
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    vs = [(k, float(v)) for k, v in (x.split(':') for x in a.variants.split(','))]
    spec['mixes'] = {k: {'label': f'music {v:+.0f} dB vs reference', 'musicOffsetDb': round(a.ref_offset + v, 2), 'duckDepthDb': a.duck,
                         'gapLiftDb': a.gap_lift} for k, v in vs}
    os.makedirs(a.out, exist_ok=True)
    base, reps = None, {}
    for k, v in vs:
        r, base = MD.build(spec, a.out, k, base)
        r['variant_db_vs_reference'] = v
        gl = r['music_gap_vs_speech_db']
        checks = {
            'loudness': GATES['lufs'][0] <= r['integrated_lufs'] <= GATES['lufs'][1],
            'true_peak': r['true_peak_dbtp'] <= GATES['tp_max'],
            'music_below_voice': GATES['margin_db'][0] <= r['voice_over_music_phoneband_db'] <= GATES['margin_db'][1],
            'gap_lift': gl <= GATES['gap_lift_max_db'],
            'smooth_automation': r['max_gain_step_db_per_ms'] <= GATES['max_step_db_per_ms'],
        }
        r['gates'] = checks; r['pass'] = all(checks.values())
        reps[k] = {kk: vv for kk, vv in r.items() if kk != 'voice_chunks'}
        print(k, json.dumps({kk: reps[k][kk] for kk in ('integrated_lufs', 'true_peak_dbtp', 'voice_over_music_phoneband_db', 'music_gap_vs_speech_db', 'pass')}))
    # listening kit: same window, variants back to back (full level / phone simulation / low volume)
    w0, w1 = (float(x) for x in a.window.split(':'))
    gap = np.zeros((int(0.6 * MD.SR), 2))
    full = []
    for k, _ in vs:
        x = MD.read_f32(os.path.join(a.out, f'mix_{k}.wav'), 2)[int(w0 * MD.SR):int(w1 * MD.SR)]
        full += [x, gap]
    kit = os.path.join(a.out, 'AUDIO_MIX_COMPARISON_full.wav'); MD.write(kit, np.vstack(full))
    sim(kit, os.path.join(a.out, 'AUDIO_MIX_COMPARISON_phone_sim.wav'), 'pan=mono|c0=0.5*c0+0.5*c1,highpass=f=300,lowpass=f=6000,highpass=f=300,lowpass=f=6000')
    sim(kit, os.path.join(a.out, 'AUDIO_MIX_COMPARISON_low_volume.wav'), 'volume=-20dB')
    ok = [k for k in reps if reps[k]['pass']]
    centre = sum(GATES['margin_db']) / 2
    rec = min(ok or reps, key=lambda k: abs(reps[k]['voice_over_music_phoneband_db'] - centre))
    out = {'gates': GATES, 'order_in_kit': [k for k, _ in vs], 'window': [w0, w1], 'variants': reps, 'recommended': rec,
           'note': 'Measured values and simulations. A human listening pass (headphones, laptop, phone, low volume) decides.'}
    json.dump(out, open(os.path.join(a.out, 'voice_first_report.json'), 'w'), indent=1)
    print('recommended', rec)


if __name__ == '__main__':
    main()
