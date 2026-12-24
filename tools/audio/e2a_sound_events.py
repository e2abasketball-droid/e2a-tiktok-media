#!/usr/bin/env python3
"""E2A SOUND EVENT SYSTEM v1 (2026-12-10): places library sounds on audiovisual events, renders SFX stems, mixes.

The narration is NEVER modified: the voice file is only read (to anchor events on words and measure its level);
its SHA-256 is recorded so the Audio Quality Gate can prove the voice that reaches the mix is the same file.
No silence is inserted anywhere. Effects follow the voice, the voice never waits for effects.

Tracks (adapted to the real offline pipeline: stems summed by ffmpeg, then one fixed gain + limiter):
  TRACK 1 voice (continuous, untouched)   -> voice.proc.wav from the episode's own voice step
  TRACK 2 music                           -> music.* from music/e2a_music.py or tools/audio/*
  TRACK 3 impacts             (01)        -> stem_impacts.wav
  TRACK 4 whooshes            (03, 04)    -> stem_whooshes.wav
  TRACK 5 clicks / graphic FX (02, 06, 09)-> stem_clicks_fx.wav
  TRACK 6 risers / transitions(05, 07, 08, 10) -> stem_risers_transitions.wav
  + sfx_sum.wav (3-6 summed) for the mix step. All stems are exactly the program length.

Commands
  render  python3 tools/audio/e2a_sound_events.py render EVENTS.json --out DIR
  mix     python3 tools/audio/e2a_sound_events.py mix --voice V.wav --music M.mp3 [--sfx DIR/sfx_sum.wav] --out MIX.wav
            [--lufs -14] [--limit -2.2] [--music-db 0]   (same chain as the V2 episode audio scripts: amix normalize=0,
            ONE fixed gain to the target, peak limiter only for true peak <= -1 dBTP; no loudnorm, no bus compression)
  types   list event types and their default sounds

Event file (JSON). Times: "t" seconds | "frame" (with top-level fps) | "at_word" (+ "occurrence", "edge" start|end)
| "at_phrase" (multi-word, unique). Per event (all optional except the time and type):
  type, sound, anchor (onset|peak|end), offset (s), rel_db (vs narrator speech loudness), gain_db (extra trim),
  fade_in, fade_out (s), duration (s, truncates with fade_out), priority (1 = highest), voice_mode (feature|under|gap_only),
  under_db (default -3), enabled (false = keep in file but silent), visual (what moves on screen; required for whooshes),
  note. Top level: version, fps, voice, words, voice_offset, duration, library, density{max_events, max_impacts,
  merge_window_s, max_risers}.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2a_sfx_analyze import k_weight, load  # noqa: E402

SR = 48000
DEFAULT_LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'template', 'public', 'sfx', 'e2a', 'library.json')

TYPES = {  # event type -> default sound (editor may override per event)
    'HOOK_IMPACT': 'impact_hook_sub_a',
    'PLAYER_HIGHLIGHT': 'click_precise_a',
    'FORMATION_REVEAL': 'whoosh_quick_a',
    'SCREEN_IMPACT': 'impact_soft_screen',
    'DEFENSIVE_SHIFT': 'transition_soft_swell',
    'PASS_REVEAL': 'riser_2s',
    'SPACE_REVEAL': 'reveal_air',
    'DECISION_FREEZE': 'shutter_a',
    'SECOND_READ': 'whoosh_deep_rewind',
    'TACTICAL_TRANSITION': 'whoosh_deep_a',
    'FINAL_REVEAL': 'resolve_hit_a',
    'OPTION_ACCENT': 'accent_option_1',
    'THREAT_TAG': 'click_tag_on',
    'GRAPHIC_MOVE': 'whoosh_quick_a',
    'MUSICAL_RESOLUTION': 'resolve_hit_a',
    'NET': 'net_swish_a',
}
BUS = {'01': 'impacts', '03': 'whooshes', '04': 'whooshes', '02': 'clicks_fx', '06': 'clicks_fx', '09': 'clicks_fx',
       '05': 'risers_transitions', '07': 'risers_transitions', '08': 'risers_transitions', '10': 'risers_transitions', '11': 'clicks_fx'}
BUSES = ['impacts', 'whooshes', 'clicks_fx', 'risers_transitions']


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def norm_tok(s):
    return re.sub(r"[^a-z0-9']", '', s.lower())


def load_words(path, offset=0.0):
    W = json.load(open(path))
    W = W['words'] if isinstance(W, dict) else W
    out = []
    for q in W:
        if q.get('type', 'word') not in ('word', None):
            continue
        if not str(q.get('text', '')).strip():
            continue
        out.append({'text': q['text'], 'tok': norm_tok(q['text']), 'start': q['start'] + offset, 'end': q['end'] + offset})
    # TTS alignments sometimes give ~0 s word lengths: extend each word to the next start (capped) for overlap tests
    for i, w in enumerate(out):
        nxt = out[i + 1]['start'] if i + 1 < len(out) else w['end'] + 0.4
        if w['end'] - w['start'] < 0.08:
            w['end'] = min(nxt, w['start'] + 0.45)
    return out


def resolve_time(ev, words, fps):
    if 't' in ev:
        return float(ev['t'])
    if 'frame' in ev:
        return float(ev['frame']) / fps
    edge = ev.get('edge', 'start')
    if 'at_word' in ev:
        tok = norm_tok(ev['at_word'])
        hits = [w for w in words if w['tok'] == tok]
        k = int(ev.get('occurrence', 1)) - 1
        if len(hits) <= k:
            raise SystemExit(f"event {ev.get('id')}: word '{ev['at_word']}' occurrence {k + 1} not found")
        return hits[k][edge]
    if 'at_phrase' in ev:
        toks = [norm_tok(x) for x in ev['at_phrase'].split() if norm_tok(x)]
        seq = [w['tok'] for w in words]
        found = [i for i in range(len(seq) - len(toks) + 1) if seq[i:i + len(toks)] == toks]
        k = int(ev.get('occurrence', 1)) - 1
        if len(found) <= k:
            raise SystemExit(f"event {ev.get('id')}: phrase '{ev['at_phrase']}' not found (occurrence {k + 1})")
        i = found[k]
        return words[i]['start'] if edge == 'start' else words[i + len(toks) - 1]['end']
    raise SystemExit(f"event {ev.get('id')}: needs t, frame, at_word or at_phrase")


def speech_loudness(voice, words, sr=SR):
    """Median K-weighted loudness of 400 ms windows that contain speech (the narrator's reference level)."""
    m = voice.mean(axis=0)
    k = k_weight(m, sr)
    vals = []
    for w in words:
        a = int(w['start'] * sr)
        b = a + int(0.4 * sr)
        if b <= len(k):
            vals.append(10 * np.log10(np.mean(k[a:b] ** 2) + 1e-12))
    return float(np.median(vals)) if vals else -20.0


def write_wav(st, path, sr=SR):
    raw = np.clip(st, -4, 4).T.astype('<f4').tobytes()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', path],
                   input=raw, check=True)


def fade(st, fin, fout):
    st = st.copy()
    ni, no = int(fin * SR), int(fout * SR)
    if ni > 1:
        st[:, :ni] *= np.sin(np.linspace(0, np.pi / 2, ni)) ** 2
    if no > 1:
        st[:, -no:] *= np.cos(np.linspace(0, np.pi / 2, no)) ** 2
    return st


def audible_span(st, start, floor_db=-40):
    e = np.max(np.abs(st), axis=0)
    thr = np.max(e) * 10 ** (floor_db / 20)
    idx = np.where(e > thr)[0]
    if not len(idx):
        return start, start
    return start + idx[0] / SR, start + idx[-1] / SR


def overlaps(a, b, words):
    return [w['text'] for w in words if w['start'] < b and w['end'] > a]


def render(cfg_path, out_dir):
    cfg = json.load(open(cfg_path))
    base = os.path.dirname(os.path.abspath(cfg_path))
    P = lambda p: p if os.path.isabs(p) else os.path.normpath(os.path.join(base, p))
    lib_path = P(cfg['library']) if 'library' in cfg else os.path.normpath(DEFAULT_LIB)
    lib = json.load(open(lib_path))
    lib_root = os.path.dirname(lib_path)
    S = {s['id']: s for s in lib['sounds']}
    fps = float(cfg.get('fps', 30))
    voice_path = P(cfg['voice'])
    voice = load(voice_path, SR)
    voff = float(cfg.get('voice_offset', 0.0))
    words = load_words(P(cfg['words']), voff)
    dur = float(cfg.get('duration', voice.shape[1] / SR + voff))
    N = int(round(dur * SR))
    vref = speech_loudness(voice, load_words(P(cfg['words']), 0.0))
    dens = {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 1.0, 'max_risers': 2, **cfg.get('density', {})}

    evs, log = [], []
    for i, ev in enumerate(cfg['events']):
        e = dict(ev)
        e.setdefault('id', f'ev{i + 1}')
        if e.get('enabled', True) is False:
            log.append({**e, 'status': 'disabled'})
            continue
        typ = e.get('type', 'GRAPHIC_MOVE')
        sid = e.get('sound') or TYPES.get(typ)
        if sid not in S:
            raise SystemExit(f"event {e['id']}: unknown sound '{sid}'")
        s = S[sid]
        e['sound'] = sid
        e['bus'] = BUS[s['category'][:2]]
        e['t_event'] = resolve_time(e, words, fps)
        e.setdefault('priority', 3)
        evs.append(e)

    # ---- density / priority: the editor decides what deserves emphasis; the system only enforces the ceilings
    evs.sort(key=lambda e: (e['priority'], e['t_event']))
    kept = []
    for e in evs:
        same = [k for k in kept if k['bus'] == e['bus'] and abs(k['t_event'] - e['t_event']) < dens['merge_window_s']]
        cat = S[e['sound']]['category']
        if e['bus'] == 'whooshes' and same:
            log.append({**e, 'status': 'merged', 'reason': f"whoosh within {dens['merge_window_s']} s of {same[0]['id']} (one sound for the joint move)"})
            continue
        if cat.startswith('01') and sum(S[k['sound']]['category'].startswith('01') and S[k['sound']]['intensity'] >= 4 for k in kept) >= dens['max_impacts'] and S[e['sound']]['intensity'] >= 4:
            log.append({**e, 'status': 'dropped', 'reason': f"max {dens['max_impacts']} strong impacts"})
            continue
        if cat.startswith('05') and sum(S[k['sound']]['category'].startswith('05') for k in kept) >= dens['max_risers']:
            log.append({**e, 'status': 'dropped', 'reason': f"max {dens['max_risers']} risers"})
            continue
        if len(kept) >= dens['max_events']:
            log.append({**e, 'status': 'dropped', 'reason': f"max {dens['max_events']} events"})
            continue
        kept.append(e)

    stems = {b: np.zeros((2, N)) for b in BUSES}
    placed = []
    for e in sorted(kept, key=lambda e: e['t_event']):
        s = S[e['sound']]
        x = load(os.path.join(lib_root, s['file']), SR)
        if e.get('duration'):
            x = x[:, :int(float(e['duration']) * SR)]
            x = fade(x, 0, float(e.get('fade_out') if e.get('fade_out') is not None else max(0.03, s['release_s'])))
        elif e.get('fade_out'):
            x = fade(x, 0, float(e['fade_out']))
        if e.get('fade_in'):
            x = fade(x, float(e['fade_in']), 0)
        anchor = e.get('anchor', s['default_anchor'])
        a_off = {'onset': 0.0, 'peak': s['measured']['peak_at_s'], 'end': x.shape[1] / SR}[anchor]
        start = e['t_event'] + float(e.get('offset', 0.0)) - a_off
        mode = e.get('voice_mode', s['default_voice_mode'])
        span = audible_span(x, start)
        ov = overlaps(span[0], span[1], words)
        shifted = 0.0
        if mode == 'gap_only' and ov:
            best = None
            for d in np.arange(-0.2, 0.2001, 0.01):
                if not overlaps(span[0] + d, span[1] + d, words):
                    if best is None or abs(d) < abs(best):
                        best = d
            if best is None:
                log.append({**e, 'status': 'dropped', 'reason': 'gap_only: no gap within 0.2 s', 'overlap_words': ov})
                continue
            start += best
            shifted = float(best)
            span = (span[0] + best, span[1] + best)
            ov = []
        rel = float(e.get('rel_db', s['default_rel_db_vs_voice']))
        g_db = vref + rel - s['measured']['k_loud_db'] + float(e.get('gain_db', 0.0))
        if mode == 'under' and ov:
            g_db += float(e.get('under_db', -3.0))
        x = x * 10 ** (g_db / 20)
        i0 = int(round(start * SR))
        a, b = max(0, i0), min(N, i0 + x.shape[1])
        if b <= a:
            log.append({**e, 'status': 'dropped', 'reason': 'outside program'})
            continue
        seg = x[:, a - i0:b - i0]
        if b - a < x.shape[1]:   # cut by program edges: never leave a hard edge
            seg = fade(seg, 0.003 if a > i0 else 0, 0.01 if b < i0 + x.shape[1] else 0)
        stems[e['bus']][:, a:b] += seg
        placed.append({k: v for k, v in e.items() if k not in ('t',)} | {
            'status': 'placed', 'anchor': anchor, 'start_s': round(start, 4), 'anchor_time_s': round(e['t_event'] + float(e.get('offset', 0.0)), 4),
            'audible_s': [round(span[0], 3), round(span[1], 3)], 'gain_db': round(g_db, 2), 'rel_db': rel, 'voice_mode': mode,
            'overlap_words': ov, 'gap_shift_s': round(shifted, 3), 'file': s['file'], 'category': s['category'],
            'intensity': s['intensity']})

    os.makedirs(out_dir, exist_ok=True)
    total = sum(stems.values())
    for b in BUSES:
        write_wav(stems[b], os.path.join(out_dir, f'stem_{b}.wav'))
    write_wav(total, os.path.join(out_dir, 'sfx_sum.wav'))
    rep = {'system': 'E2A Sound Event System v1', 'version': cfg.get('version'), 'events_file': os.path.abspath(cfg_path),
           'library': lib_path, 'library_version': lib.get('version'), 'voice': voice_path, 'voice_sha256': sha256(voice_path),
           'voice_offset': voff, 'words': P(cfg['words']), 'duration_s': dur, 'fps': fps, 'voice_ref_k_db': round(vref, 2),
           'density': dens, 'placed': placed, 'not_placed': log,
           'stems': {b: os.path.join(out_dir, f'stem_{b}.wav') for b in BUSES}, 'sfx_sum': os.path.join(out_dir, 'sfx_sum.wav')}
    json.dump(rep, open(os.path.join(out_dir, 'events.resolved.json'), 'w'), indent=1)
    print(f"{cfg.get('version')}: {len(placed)} placed, {len(log)} not placed; voice ref {vref:.1f} dB(K); program {dur:.2f} s")
    for p in placed:
        print(f"  {p['anchor_time_s']:6.2f}s {p['type']:20s} {p['sound']:22s} bus {p['bus']:18s} gain {p['gain_db']:6.1f} dB"
              f"{'  under words: ' + ' '.join(p['overlap_words'][:4]) if p['overlap_words'] else ''}")
    for p in log:
        print(f"  -- {p['id']} {p.get('type')} {p['status']}: {p.get('reason', '')}")
    return rep


def lufs_tp(path):
    r = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
    L = float(re.findall(r'LRA:\s+([\d.]+) LU', r)[-1])
    P = float(re.findall(r'Peak:\s+(-?[\d.]+)', r)[-1])
    return I, L, P


def mix(voice, music, sfx, out, lufs=-14.0, limit=-2.2, music_db=0.0):
    ins = ['-i', voice, '-i', music] + (['-i', sfx] if sfx else [])
    n = 3 if sfx else 2
    fc = '[0:a]aformat=sample_rates=48000:channel_layouts=stereo[v];' \
         f'[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={music_db}dB[m];'
    if sfx:
        fc += '[2:a]aformat=sample_rates=48000:channel_layouts=stereo[s];[v][m][s]'
    else:
        fc += '[v][m]'
    fc += f'amix=inputs={n}:duration=first:normalize=0'
    tmp = out + '.sum.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', fc, '-ar', '48000', '-c:a', 'pcm_f32le', tmp], check=True)
    I, _, _ = lufs_tp(tmp)
    g = round(lufs - I, 2)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af',
                    f'volume={g}dB,alimiter=limit={limit}dB:level=disabled:attack=1:release=60:asc=1', '-ar', '48000', '-c:a', 'pcm_s24le', out], check=True)
    os.remove(tmp)
    I2, L2, P2 = lufs_tp(out)
    print(f'MIX {out}: sum {I:.1f} LUFS, gain {g} dB -> {I2} LUFS, LRA {L2}, TP {P2} dBTP')
    return {'sum_lufs': I, 'gain_db': g, 'lufs': I2, 'lra': L2, 'tp': P2}


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('render')
    r.add_argument('events')
    r.add_argument('--out', required=True)
    m = sub.add_parser('mix')
    m.add_argument('--voice', required=True)
    m.add_argument('--music', required=True)
    m.add_argument('--sfx')
    m.add_argument('--out', required=True)
    m.add_argument('--lufs', type=float, default=-14.0)
    m.add_argument('--limit', type=float, default=-2.2)
    m.add_argument('--music-db', type=float, default=0.0)
    sub.add_parser('types')
    a = ap.parse_args()
    if a.cmd == 'render':
        render(a.events, a.out)
    elif a.cmd == 'mix':
        mix(a.voice, a.music, a.sfx, a.out, a.lufs, a.limit, a.music_db)
    else:
        for k, v in TYPES.items():
            print(f'{k:22s} -> {v}')


if __name__ == '__main__':
    main()
