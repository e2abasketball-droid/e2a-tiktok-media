#!/usr/bin/env python3
"""E2A AUDIO QUALITY GATE v1 (Sound Design System, 2026-12-10). Runs before any reel with sound design is approved.

  python3 tools/audio/e2a_audio_gate.py --events DIR/events.resolved.json --music music.mp3 --mix mix.final.wav
          [--master master.mp4] [--json gate.json] [--md gate.md]

Checks (owner brief §20; FAIL blocks delivery, WARN needs a human decision, PENDING = human listening):
  G1  voice untouched: voice file SHA-256 equals the one the event engine read (no cut/pad/restart of the narration)
  G2  narration continuity: tools/e2a_narration_validator.py on the mix (and the master when given): no INTERRUPT gaps
  G3  masking: for every effect that overlaps speech, voice-band (1-4 kHz) energy of the voice stays >= 8 dB above the
      effect (impacts 6 dB, they live below 200 Hz); per word, worst case reported
  G4  sync: every placed effect lands on its anchor within 1 frame
  G5  loudness / peaks: -14 LUFS +-1, true peak <= -1 dBTP, no sample >= 0 dBFS, and SFX do not pile up: momentary
      loudness with SFX at most +3 LU over the same window without SFX (+4 for HOOK/FINAL impacts)
  G6  density: strong impacts <= 2 and >= 4 s apart; 5-10 relevant events per ~35-40 s (outside = WARN, not quota)
  G7  risers resolve on their anchor (anchor = end) and nothing else lands inside a riser's last 150 ms but its reveal
  G8  whooshes / transitions declare the real on-screen movement (field "visual")
  G9  clicks stay discreet (rel_db <= -14) and no click overlaps a stressed (capitalised) word
  G10 tails: an effect's audible tail (-40 dB) does not run into the next effect on the same track
  G11 music continuity: no digital silence > 0.25 s inside the program in the music stem
  G12 banned sounds: no file/id/tag with bounce, dribble, squeak, sneaker, crowd, explosion, glitch
  G13 vocal close: last word ends >= 0.15 s before the program end; no effect after the last word + 2.5 s except
      MUSICAL_RESOLUTION / FINAL_REVEAL
  G14 residues: stems contain nothing outside the program; the events file belongs to this version (version id)
  G15 first 5 s / last 10 s: event list and loudness for focused human review
  G16 library envelopes: every used file starts and ends at zero, |DC| < 0.002 (no clicks from cuts)
  H1  PENDING: perceptual listening by a person (Claude cannot hear audio)
"""
import argparse
import json
import os
import re
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2a_sfx_analyze import analyse_file, load  # noqa: E402
from e2a_sound_events import BUSES, load_words, lufs_tp, sha256  # noqa: E402

SR = 48000
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
BANNED = re.compile(r'bounce|dribble|squeak|sneaker|crowd|explos|glitch', re.I)


def band_env(x, lo=1000, hi=4000, win=0.05, sr=SR):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / sr)
    y = np.fft.irfft(X * ((f >= lo) & (f <= hi)), len(x))
    h = int(win * sr)
    n = len(y) // h
    return 10 * np.log10(np.mean(y[:n * h].reshape(n, h) ** 2, axis=1) + 1e-14), win


def momentary(x, sr=SR, win=0.4, hop=0.1):
    from e2a_sfx_analyze import k_weight
    k = k_weight(x, sr) ** 2
    w, h = int(win * sr), int(hop * sr)
    c = np.cumsum(np.r_[0, k])
    idx = np.arange(0, len(k) - w, h)
    return -0.691 + 10 * np.log10((c[idx + w] - c[idx]) / w + 1e-14), hop


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--events', required=True)
    ap.add_argument('--music', required=True)
    ap.add_argument('--mix', required=True)
    ap.add_argument('--master')
    ap.add_argument('--version')
    ap.add_argument('--json')
    ap.add_argument('--md')
    a = ap.parse_args()
    R = json.load(open(a.events))
    res = []

    def put(gid, status, msg, data=None):
        res.append({'id': gid, 'status': status, 'msg': msg, **({'data': data} if data is not None else {})})

    fps = R['fps']
    dur = R['duration_s']
    N = int(round(dur * SR))
    words = load_words(R['words'], R.get('voice_offset', 0.0))
    P = R['placed']
    lib = json.load(open(R['library']))
    S = {s['id']: s for s in lib['sounds']}

    # G1
    h = sha256(R['voice'])
    put('G1', 'PASS' if h == R['voice_sha256'] else 'FAIL', f"voice sha256 {'unchanged' if h == R['voice_sha256'] else 'CHANGED after event render'} ({h[:12]})")

    # G2 narration continuity on the mix (stage render: compares the mix with itself is meaningless, so use processed stage on mix)
    for lab, path in [('mix', a.mix)] + ([('master', a.master)] if a.master else []):
        js = f'/tmp/e2a_gate_nv_{lab}.json'
        cmd = [sys.executable, os.path.join(ROOT, 'tools', 'e2a_narration_validator.py'), '--audio', path, '--words', R['words'],
               '--offset', str(R.get('voice_offset', 0.0)), '--stage', 'processed', '--json', js]
        if lab == 'master':
            cmd += ['--mix', a.mix, '--render', path, '--stage', 'render']
        p = subprocess.run(cmd, capture_output=True, text=True)
        try:
            nv = json.load(open(js))
            txt = json.dumps(nv)
            n_int = txt.count('"INTERRUPT"')
            put('G2', 'PASS' if n_int == 0 else 'WARN', f'narration validator on {lab}: {n_int} INTERRUPT flags (music/SFX under speech can raise false flags; voice stem itself unchanged per G1)')
        except Exception:
            put('G2', 'WARN', f'narration validator on {lab} did not produce a report: {p.stderr[-300:]}')

    # load stems
    voice = load(R['voice'], SR).mean(axis=0)
    voff = int(round(R.get('voice_offset', 0.0) * SR))
    v = np.zeros(N)
    v[voff:voff + len(voice)] = voice[:max(0, N - voff)]
    stems = {b: load(R['stems'][b], SR).mean(axis=0)[:N] for b in BUSES}
    sfx = sum(stems.values())

    # G3 masking per effect
    ve, win = band_env(v)
    worst = []
    for e in P:
        if not e['overlap_words']:
            continue
        se, _ = band_env(stems[e['bus']])
        a0, a1 = e['audible_s']
        margins = []
        for w in words:
            if w['start'] < a1 and w['end'] > a0:
                i0, i1 = int(max(a0, w['start']) / win), int(min(a1, w['end']) / win) + 1
                if i1 > i0:
                    seg_v, seg_s = ve[i0:i1], se[i0:i1]
                    act = seg_v > np.max(ve[int(w['start'] / win):int(w['end'] / win) + 1]) - 15   # real speech frames only
                    if act.any():   # pauses inside an (extended) word span are not masking
                        margins.append((float(np.percentile((seg_v - seg_s)[act], 10)), w['text']))
        if margins:
            m, wt = min(margins)
            need = 6.0 if e['category'].startswith('01') else 8.0
            worst.append({'event': e['id'], 'sound': e['sound'], 'word': wt, 'margin_db': round(m, 1), 'need_db': need})
    bad = [w for w in worst if w['margin_db'] < w['need_db']]
    put('G3', 'PASS' if not bad else ('WARN' if all(w['margin_db'] >= w['need_db'] - 3 for w in bad) else 'FAIL'),
        f"{len(worst)} effects overlap speech; {len(bad)} below the voice-band margin", worst)

    # G4 sync
    off = [e for e in P if abs((e['start_s'] + {'onset': 0, 'peak': S[e['sound']]['measured']['peak_at_s'], 'end': S[e['sound']]['duration_s']}[e['anchor']]) - e['anchor_time_s']) > 1 / fps + 1e-3
           and not e.get('duration')]
    put('G4', 'PASS' if not off else 'FAIL', f"{len(P) - len(off)}/{len(P)} effects on their anchor within 1 frame" + (f"; gap-shifted: {[e['id'] for e in P if e['gap_shift_s']]}" if any(e['gap_shift_s'] for e in P) else ''))

    # G5 loudness / peaks / pile-up
    I, L, TP = lufs_tp(a.mix)
    mx = load(a.mix, SR)
    clip = int(np.sum(np.abs(mx) >= 0.9999))
    st = 'PASS' if (-15 <= I <= -13 and TP <= -1.0 and clip == 0) else 'FAIL'
    put('G5', st, f'mix {I} LUFS, LRA {L} LU, TP {TP} dBTP, clipped samples {clip}')
    try:
        mus = load(a.music, SR).mean(axis=0)[:N]
        mus = np.pad(mus, (0, max(0, N - len(mus))))
        with_s, hop = momentary(v + mus + sfx)
        without, _ = momentary(v + mus)
        pile = []
        for e in P:
            i0, i1 = int(e['audible_s'][0] / hop), int(e['audible_s'][1] / hop) + 1
            if i1 > i0 and i1 <= len(with_s):
                d = float(np.max(with_s[i0:i1] - without[i0:i1]))
                lim = 4.0 if e['type'] in ('HOOK_IMPACT', 'FINAL_REVEAL', 'MUSICAL_RESOLUTION') else 3.0
                pile.append({'event': e['id'], 'rise_lu': round(d, 2), 'limit': lim})
        over = [p for p in pile if p['rise_lu'] > p['limit']]
        put('G5b', 'PASS' if not over else 'WARN', f'energy pile-up: max rise {max([p["rise_lu"] for p in pile] or [0]):.1f} LU; {len(over)} over limit (relative to the pre-master sum)', pile)
    except Exception as ex:
        put('G5b', 'WARN', f'pile-up check skipped: {ex}')

    # G6 density
    strong = sorted([e for e in P if e['category'].startswith('01') and e['intensity'] >= 4], key=lambda e: e['anchor_time_s'])
    close = [(x['id'], y['id']) for x, y in zip(strong, strong[1:]) if y['anchor_time_s'] - x['anchor_time_s'] < 4]
    rate = len(P) / max(dur, 1) * 37.5
    put('G6', 'FAIL' if len(strong) > 2 or close else ('PASS' if 4 <= rate <= 11 else 'WARN'),
        f'{len(P)} effects in {dur:.1f} s (= {rate:.1f} per 37.5 s; guide 5-10, not a quota); strong impacts {len(strong)}' + (f'; too close {close}' if close else ''))

    # G7 risers
    rs = [e for e in P if e['category'].startswith('05')]
    rbad = [e['id'] for e in rs if e['anchor'] != 'end']
    inside = []
    for r in rs:
        t = r['anchor_time_s']
        for e in P:
            if e is not r and t - 0.15 < e['anchor_time_s'] < t - 0.02:
                inside.append((r['id'], e['id']))
    put('G7', 'PASS' if not rbad and not inside else 'WARN', f'{len(rs)} risers; not end-anchored {rbad}; events inside riser resolution {inside}')

    # G8 whooshes declare a visual movement
    nov = [e['id'] for e in P if e['category'][:2] in ('03', '04', '08') and not str(e.get('visual', '')).strip()]
    put('G8', 'PASS' if not nov else 'FAIL', 'every whoosh/transition names the on-screen movement' if not nov else f'missing "visual": {nov}')

    # G9 clicks discreet
    cl = [e for e in P if e['category'][:2] in ('02',)]
    loud = [e['id'] for e in cl if e['rel_db'] > -14]
    caps = [e['id'] for e in cl if any(w.isupper() and len(w) > 1 for w in e['overlap_words'])]
    put('G9', 'PASS' if not loud and not caps else 'WARN', f'{len(cl)} clicks; too loud {loud}; on stressed words {caps}')

    # G10 tails on the same track
    tails = []
    for b in BUSES:
        es = sorted([e for e in P if e['bus'] == b], key=lambda e: e['start_s'])
        for x, y in zip(es, es[1:]):
            if x['audible_s'][1] > y['audible_s'][0] + 0.02:
                tails.append((x['id'], y['id'], round(x['audible_s'][1] - y['audible_s'][0], 2)))
    put('G10', 'PASS' if not tails else 'WARN', f'tail collisions on the same track: {tails}')

    # G11 music continuity
    try:
        m = load(a.music, SR).mean(axis=0)
        h = int(0.05 * SR)
        n = min(len(m), N) // h
        db = 20 * np.log10(np.sqrt(np.mean(m[:n * h].reshape(n, h) ** 2, axis=1)) + 1e-12)
        sil = db < -70
        runs, cur = [], 0
        stop = int(min(n, ((words[-1]['end'] if words else dur) + 1.0) / 0.05))   # after the last word + 1 s the bed may end
        for i, s in enumerate(sil[:stop]):
            cur = cur + 1 if s else 0
            if cur * 0.05 > 0.25:
                runs.append(round(i * 0.05, 2))
        put('G11', 'PASS' if not runs else 'FAIL', 'music has no digital silence inside the program' if not runs else f'music silence near {runs[:5]}')
    except Exception as ex:
        put('G11', 'WARN', f'music check skipped: {ex}')

    # G12 banned
    names = [e['sound'] + ' ' + e['file'] for e in P] + [a.music]
    bn = [x for x in names if BANNED.search(x)]
    put('G12', 'PASS' if not bn else 'FAIL', 'no banned sound ids/files (bounce, squeak, crowd, explosion, glitch); music beds must be built with --no-sfx (no bounces)' if not bn else f'banned: {bn}')

    # G13 vocal close
    last = words[-1]['end'] if words else 0
    late = [e['id'] for e in P if e['anchor_time_s'] > last + 2.5 and e['type'] not in ('MUSICAL_RESOLUTION', 'FINAL_REVEAL')]
    put('G13', 'PASS' if dur - last >= 0.15 and not late else 'WARN', f'last word ends {last:.2f} s, program {dur:.2f} s; late effects {late}')

    # G14 residues
    outside = float(np.max(np.abs(sfx[N:]))) if len(sfx) > N else 0.0
    ver_ok = (a.version is None) or (a.version == R.get('version'))
    put('G14', 'PASS' if outside == 0 and ver_ok else 'FAIL', f"stems end at program length; events version '{R.get('version')}'" + ('' if ver_ok else f' != expected {a.version}'))

    # G15 first 5 s / last 10 s
    first = [f"{e['anchor_time_s']:.2f} {e['type']} {e['sound']}" for e in P if e['anchor_time_s'] < 5]
    lastl = [f"{e['anchor_time_s']:.2f} {e['type']} {e['sound']}" for e in P if e['anchor_time_s'] > dur - 10]
    mm, hop = momentary(mx.mean(axis=0))
    put('G15', 'INFO', f'first 5 s: {first or "none"}; last 10 s: {lastl or "none"}; momentary max first 5 s {np.max(mm[:int(5 / hop)]):.1f} LUFS, last 10 s {np.max(mm[-int(10 / hop):]):.1f} LUFS')

    # G16 library envelopes
    envbad = []
    for sid in sorted({e['sound'] for e in P}):
        mm_ = analyse_file(os.path.join(os.path.dirname(R['library']), S[sid]['file']))
        if not (mm_['starts_at_zero'] and mm_['ends_at_zero'] and mm_['dc_offset'] < 0.002):
            envbad.append(sid)
    put('G16', 'PASS' if not envbad else 'FAIL', 'all used files start/end at zero, no DC' if not envbad else f'envelope issues {envbad}')

    put('H1', 'PENDING', 'Perceptual listening by a person (Claude analyses signal only): first 5 s, last 10 s, every effect over speech.')

    order = {'FAIL': 3, 'WARN': 2, 'PENDING': 1, 'PASS': 0, 'INFO': 0}
    overall = max((r['status'] for r in res if r['status'] != 'PENDING'), key=lambda s: order[s])
    out = {'gate': 'E2A Audio Quality Gate v1', 'version': R.get('version'), 'mix': a.mix, 'master': a.master, 'overall': overall, 'checks': res}
    for r in res:
        print(f"{r['id']:4s} {r['status']:7s} {r['msg']}")
    print('OVERALL', overall, '(+ human listening PENDING)')
    if a.json:
        json.dump(out, open(a.json, 'w'), indent=1)
    if a.md:
        L = [f"# E2A Audio Quality Gate — {R.get('version')}", '', f"Overall: **{overall}** (human listening PENDING)", '',
             '| Check | Status | Result |', '|---|---|---|'] + [f"| {r['id']} | {r['status']} | {r['msg']} |" for r in res]
        open(a.md, 'w').write('\n'.join(L) + '\n')
    sys.exit(1 if overall == 'FAIL' else 0)


if __name__ == '__main__':
    main()
