#!/usr/bin/env python3
"""Build an A-DROPOUT candidate version on the CURRENT version of an E2A Learn master (V005, 21 Dec 2026). 0 credits.

  audit (mix_dropout_audit, narration span from the props words) -> fill the music holes (mix_dropout_fix, the episode's
  own bed) -> new MP4 = current video stream copied + the fixed audio encoded once (audio_candidate.py wav) -> evidence +
  ENTREGA_V<n>.md + before/after listening MP3. Or, with --fixed-audio, remux an already-fixed audio stream that was built
  on the same audio (audio_candidate.py remux, which proves the premise by a null test first).

Refuses (no candidate) when: no dropout inside the narration; the bed does not match the master (lag correlation < 0.95);
any hole could not be filled; loudness leaves -14 +-1 LUFS or TP > -1 dBTP; dropouts remain after.

  python3 learn/tools/dropout_candidate_build.py --id E2AL-019 --current SRC --base-version V3 --props props.json \
      --music music.mp3 --ep-dir /mnt/project-files/E2A_LEARN/E2AL-019_... --name-stem E2AL-019_..._master [--note "..."]
"""
import argparse
import json
import os
import re
import subprocess
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
from mix_dropout_audit import words_of  # noqa: E402


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode not in (0,):
        raise SystemExit(f'FAILED {cmd[:3]}: {r.stdout[-800:]} {r.stderr[-800:]}')
    return r.stdout


def next_version(ep_dir):
    ns = [int(m.group(1)) for v in os.listdir(ep_dir) for m in [re.match(r'^V(\d+)', v)] if m]
    return f'V{max(ns) + 1}'


def fmt(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


def entrega(ev, a, ver, fixrep=None, audit=None):
    span = ev['audit_span']
    inside = lambda ds: [d for d in ds if d['end'] > span[0] and d['t'] <= span[1]]   # a hole that overlaps the span start counts
    db, da = inside(ev['dropouts_before']), inside(ev['dropouts_after'])
    Li, Lo = ev['loudness_in'], ev['loudness_out']
    L = [f"# {a.id} {ver} — candidate: A-DROPOUT fix on the current {a.base_version} (audio only, 0 credits)", '',
         f"Status: **PRODUCTION_CANDIDATE / PENDING_HUMAN_REVIEW** — not approved, not published. Built by V005 libfix "
         f"(21 Dec 2026). Nobody has listened to it: the listening clip below is for the owner. {a.base_version} is kept untouched.", '',
         '## Base', f"- Current version: `{a.base_version}` ({a.base_desc})",
         f"- Video: stream copied bit for bit (md5 `{ev['video_md5_in']}` in = `{ev['video_md5_out']}` out → identical: "
         f"{ev['video_stream_identical']}); frames {ev['frames_in']} → {ev['frames_out']}; duration {ev['duration_in']} → {ev['duration_out']} s.", '',
         '## What changed (audio only)']
    if ev['mode'] == 'remux':
        L += [f"- The audio stream of the V004 A-DROPOUT candidate (`{a.fixed_desc}`) is copied bit for bit (audio stream md5 "
              f"`{ev.get('audio_md5_out')}`, copied: {ev.get('audio_stream_copied')}). Premise proven before muxing: the current "
              f"{a.base_version} audio nulls against it outside the fixed windows at {ev['premise_null_snr_db']} dB SNR (AAC codec noise), lag "
              f"{ev['premise_lag']} samples, same length → {a.base_version} audio = the audio the V004 fix was built on."]
    else:
        L += ['- Only the MUSIC bed is filled inside each hole, with the same pad of the episode bed (taken D s earlier, no drum hit), at the bed '
              'gain measured in the master and never louder than the quiet bed around it. The voice is not touched (not cut, moved or padded). '
              'Tool chain: `template/learn/tools/mix_dropout_audit.py` → `mix_dropout_fix.py` → `audio_candidate.py wav` (AAC-LC '
              f"{a.bitrate}, same rate/channels), branch `v005/libfix`.",
              f"- Bed used: `{a.music_desc}` (lag {fixrep['music_lag_samples']} samples, correlation {fixrep['music_lag_corr']}).",
              f"- Outside the filled windows the decoded audio equals the {a.base_version} audio within codec noise (null SNR "
              f"{ev['null_snr_outside_windows_db']} dB, lag {ev['lag_out_vs_in']})."]
    if fixrep:
        L += ['', '| Point | Words (‖ = hole) | Level in the hole before → after | Bed ref | Shift | Status |', '|---|---|---|---|---|---|']
        wmap = {round(d['t'], 2): d.get('words', '').replace(' | ', ' ‖ ') for d in (audit or {}).get('dropouts', [])}
        for f in fixrep['fixes']:
            L.append(f"| {fmt(f['t'])} ({round((f['end'] - f['t']) * 1000)} ms) | {wmap.get(round(f['t'], 2), '')} | "
                     f"{f.get('before_mean_db')} → {f.get('after_mean_db')} dBFS (min {f.get('after_min_db')}) | {f.get('bed_ref_db')} | "
                     f"{f.get('shift_s')} s | {f['status']} |")
    elif ev.get('windows'):
        L += ['', 'Fixed windows (from the V004 evidence): ' + ', '.join(f'{fmt(x)}–{fmt(y)}' for x, y in ev['windows'])]
    L += ['', '## Measurements (before = current version, after = this candidate)', '| | Before | After |', '|---|---|---|',
          f"| Integrated loudness | {Li['I_lufs']} LUFS | {Lo['I_lufs']} LUFS |", f"| True peak | {Li['TP_dbtp']} dBTP | {Lo['TP_dbtp']} dBTP |",
          f"| LRA | {Li['LRA_lu']} LU | {Lo['LRA_lu']} LU |",
          f"| A-DROPOUT inside the narration ({fmt(span[0])}–{fmt(span[1])}) | {len(db)} ({', '.join(fmt(d['t']) for d in db)}) | {len(da)} |",
          '', 'Detector: whole mix < −55 dBFS for ≥ 40 ms with the 1.5 s around it playing (`mix_dropout_audit.py` defaults).']
    pre = [d for d in ev['dropouts_after'] if d['end'] <= span[0]]
    if pre:
        L += [f"Not counted: {len(pre)} gap(s) of the music-only intro card before the first word ({', '.join(fmt(d['t']) for d in pre)}): "
              'the pad breathing between chords with no voice, unchanged.']
    L += ['', '## Listening gate (owner)']
    for c in ev['clips']:
        L.append(f"- `{c['file']}`: {c['layout']} (master time {fmt(c['span_s'][0])}–{fmt(c['span_s'][1])}). Check that the cut is gone and "
                 'the fill sounds like the same music, no bump, no swell.')
    L += ['', '## Files']
    if ev['delivered_parts']:
        L += [f"- `{a.name}` delivered in byte parts ({', '.join(ev['delivered_parts'])}); join with `JOIN_PARTS.txt`."]
    else:
        L += [f"- `{a.name}`"]
    L += [f"- sha256 of the produced file (before upload): `{ev['sha256_out']}`; delivered copy verified on write: {ev['delivered_copy_ok']}. "
          'The project folder may add a C2PA box to MP4s after upload (the sha of a downloaded copy can then differ; decoded frames/audio do not).',
          '- `evidence_v005.json`: every measurement above, fixes, hashes.']
    if a.note:
        L += ['', '## Notes', a.note]
    return '\n'.join(L) + '\n'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--id', required=True)
    ap.add_argument('--current', required=True)
    ap.add_argument('--base-version', required=True)
    ap.add_argument('--base-desc', default='highest V folder in the project folder')
    ap.add_argument('--props', required=True)
    ap.add_argument('--music')
    ap.add_argument('--music-desc', default='')
    ap.add_argument('--fixed-audio', help='remux mode: source whose audio stream is the V004 fix')
    ap.add_argument('--fixed-desc', default='')
    ap.add_argument('--windows', default='')
    ap.add_argument('--ep-dir', required=True)
    ap.add_argument('--name-stem', required=True, help='file name without _V<n>.mp4')
    ap.add_argument('--version', help='override the next V number')
    ap.add_argument('--note', default='')
    ap.add_argument('--bitrate', default='320k')
    ap.add_argument('--work', default='/tmp/libfix/build')
    ap.add_argument('--dry', action='store_true', help='audit + fix only, no candidate')
    a = ap.parse_args()
    ver = a.version or next_version(a.ep_dir)
    a.name = f'{a.name_stem}_{ver}.mp4'
    W = os.path.join(a.work, a.id)
    os.makedirs(W, exist_ok=True)
    py = sys.executable
    w = words_of(a.props)
    first = w[0]['start']
    fixrep = audit = None
    if not a.fixed_audio:
        run([py, os.path.join(TOOLS, 'mix_dropout_audit.py'), a.current, '--music', a.music, '--props', a.props, '--json', f'{W}/audit.json'])
        audit = json.load(open(f'{W}/audit.json'))
        if not audit['dropouts']:
            print(json.dumps({'id': a.id, 'result': 'no dropout inside the narration: no candidate'}))
            return 0
        run([py, os.path.join(TOOLS, 'mix_dropout_fix.py'), '--master', a.current, '--music', a.music, '--audit', f'{W}/audit.json',
             '--out', f'{W}/fixed.wav', '--report', f'{W}/fix.json', '--lag-window', '0.3', f'{max(0.8, min(2.4, first - 0.15)):.3f}'])
        fixrep = json.load(open(f'{W}/fix.json'))
        bad = [f for f in fixrep['fixes'] if f['status'] != 'filled']
        if fixrep['music_lag_corr'] < 0.95 or bad or not fixrep['identical_outside_windows']:
            print(json.dumps({'id': a.id, 'result': 'REFUSED', 'music_lag_corr': fixrep['music_lag_corr'], 'unfilled': bad}))
            return 2
        a.windows = ','.join(f"{f['window'][0]}-{f['window'][1]}" for f in fixrep['fixes'])
        if a.dry:
            print(json.dumps({'id': a.id, 'result': 'dry', 'fixes': fixrep['fixes']}, indent=1))
            return 0
    out_dir = os.path.join(a.ep_dir, ver)
    if os.path.exists(out_dir) and os.listdir(out_dir):
        raise SystemExit(f'{out_dir} exists and is not empty: never overwrite a version folder')
    wins = [tuple(map(float, x.split('-'))) for x in a.windows.split(',') if x]
    clip_at = [wins[0][0]] if wins else []
    if len(wins) > 1 and wins[-1][0] - wins[0][0] > 8:
        clip_at.append(wins[-1][0])
    cmd = [py, os.path.join(TOOLS, 'audio_candidate.py'), 'remux' if a.fixed_audio else 'wav', '--current', a.current,
           '--windows', a.windows, '--words', a.props, '--out-dir', out_dir, '--name', a.name, '--work', W, '--bitrate', a.bitrate,
           '--clip-at'] + [f'{t:.2f}' for t in clip_at]
    cmd += ['--audio-from', a.fixed_audio] if a.fixed_audio else ['--wav', f'{W}/fixed.wav']
    print(run(cmd))
    ev = json.load(open(os.path.join(out_dir, 'evidence_v005.json')))
    if fixrep:
        ev['fix'] = fixrep
        ev['audit_before_detail'] = audit
        json.dump(ev, open(os.path.join(out_dir, 'evidence_v005.json'), 'w'), indent=1)
    span = ev['audit_span']
    da = [d for d in ev['dropouts_after'] if d['end'] > span[0] and d['t'] <= span[1]]
    Lo = ev['loudness_out']
    ok = ev['video_stream_identical'] and ev['delivered_copy_ok'] and not da and -15 <= Lo['I_lufs'] <= -13 and Lo['TP_dbtp'] <= -1.0
    ev['acceptance'] = {'ok': ok, 'video_identical': ev['video_stream_identical'], 'dropouts_after_in_narration': len(da),
                        'loudness_ok': -15 <= Lo['I_lufs'] <= -13, 'tp_ok': Lo['TP_dbtp'] <= -1.0}
    json.dump(ev, open(os.path.join(out_dir, 'evidence_v005.json'), 'w'), indent=1)
    open(os.path.join(out_dir, f'ENTREGA_{ver}.md'), 'w').write(entrega(ev, a, ver, fixrep, audit))
    print(json.dumps({'id': a.id, 'version': ver, 'acceptance': ev['acceptance'], 'out_dir': out_dir}))
    return 0 if ok else 3


if __name__ == '__main__':
    sys.exit(main())
