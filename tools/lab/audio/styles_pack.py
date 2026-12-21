#!/usr/bin/env python3
"""E2A LAB — narration-styles pack from EXISTING takes (numpy + ffmpeg; 0 credits, no API call, never regenerates voice).

Reads a manifest (see docs/innovation-lab/audio/styles_demo/takes/manifest.json: style, raw take, words JSON) and builds:
  process   per take: template/scripts/voice-dynamics.py --preserve (tone + gentle control + per-line curve from the
            style sheet, voice stem at -16 LUFS) -> fixed gain to -14 LUFS, TP <= -1 dBTP (audio_qc2.master, limiter only
            if needed) -> <n>_<style>.proc.wav/.mp3; then audio_detectors.py (voice) and e2a_narration_validator.py
            (raw + processed stages)
  mix       for the styles in MIX_PRESETS: the E2A cinematic library track is offset so its drop lands on the reveal
            phrase ("Watch the LOW man"), one Sound-Design-Library event (e2a_sound_events.py render), adaptive_mix.py
            (ducking, style energy preset, bar cut on the music bpm), then e2a_audio_gate.py + audio_detectors on the mix
  pack      one MP3: the processed takes in manifest order with 1 s gaps (+ labels txt), and a 1080x1920 MP4 (ffmpeg
            drawtext, no Remotion): navy #0B1C3D, style name + numbers, minimal white phrase subtitles from the words JSON
  all       the three in order

  python3 tools/lab/audio/styles_pack.py all --manifest docs/innovation-lab/audio/styles_demo/takes/manifest.json \
      --out /mnt/project-files/E2A_INNOVATION_LAB/SHOWROOM/S2/D_audio_styles/ --work /tmp/lab/audio5
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
import audio_qc2 as Q  # noqa: E402

PY = sys.executable
STYLE_DIR = os.path.join(ROOT, 'docs', 'innovation-lab', 'audio', 'styles_demo')
NAVY = '0x0B1C3D'
GOLD = '0xC9A24D'
GAP_S = 1.0

# per-phase curve offsets (dB vs the explanation level) for voice-dynamics; --preserve only lifts, never cuts
PHASE_DB = {'hook': 1.0, 'setup': 0.0, 'explanation': 0.0, 'pre-reveal': 0.5, 'reveal': 1.0, 'lesson': 0.0, 'close': 0.0}
PHASE_LABEL = {'hook': 'A', 'setup': 'B', 'explanation': 'B', 'pre-reveal': 'C', 'reveal': 'C', 'lesson': 'D', 'close': 'E'}

# energy matching per style (adaptive_mix.py options + library track + one SFX event). Track choice = library mood.
MIX_PRESETS = {
    'tactical_authority': {'track': 'cine-05', 'trim_db': -3.0, 'margin': 18.0, 'pause_lift': 3.0, 'auto_events': 1,
                           'tension': None, 'sfx': {'type': 'OPTION_ACCENT', 'at_word': 'LOW', 'rel_db': -16},
                           'why': 'hybrid 128 bpm, steady: confident coach, music firm but under the voice'},
    'curiosity_suspense': {'track': 'cine-03', 'trim_db': -3.0, 'margin': 18.0, 'pause_lift': 4.0, 'auto_events': 1,
                           'tension': 'reveal', 'sfx': {'type': 'PASS_REVEAL', 'at_word': 'Watch', 'anchor': 'end', 'rel_db': -14},
                           'why': 'tension 130 bpm: low-passed build that opens on the reveal, riser resolving on "Watch"'},
    'documentary_storytelling': {'track': 'cine-04', 'trim_db': -4.0, 'margin': 20.0, 'pause_lift': 4.0, 'auto_events': 0,
                                 'tension': None, 'sfx': {'type': 'MUSICAL_RESOLUTION', 'at_word': 'everything.', 'edge': 'end', 'rel_db': -18},
                                 'why': 'emotional 115 bpm, softer bed, wider voice margin, resolution on the last word'},
}


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise RuntimeError(f"{' '.join(map(str, cmd))[:300]}\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
    return r.stdout


def resolve(p):
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


def words_of(path):
    W = json.load(open(resolve(path)))
    return W['words'] if isinstance(W, dict) else W


def norm(t):
    return re.sub(r'[^a-z0-9]', '', t.lower())


def curve_for(style, words):
    """voice-dynamics curve from the style sheet; the line texts are re-cut on the take's own words (same tokens)."""
    sheet = json.load(open(os.path.join(STYLE_DIR, style + '.json')))['sheet']
    lines, i = [], 0
    for row in sheet:
        toks = row['text'].split()
        seg = words[i:i + len(toks)]
        if [norm(w['text']) for w in seg] != [norm(t) for t in toks]:
            raise ValueError(f'{style}: sheet/words mismatch at {row["text"]!r}')
        lines.append([' '.join(w['text'] for w in seg), PHASE_DB.get(row['phase'], 0.0), PHASE_LABEL.get(row['phase'], 'B')])
        i += len(toks)
    if i != len(words):
        raise ValueError(f'{style}: sheet covers {i} of {len(words)} words')
    return {'lines': lines}


def take_label(i, t):
    return f"{i + 1}_{t['style']}"


def ebur(path):
    return Q.ebur128(path)


def process(M, out, work):
    res = []
    for i, t in enumerate(M['takes']):
        lab = take_label(i, t)
        W = words_of(t['words'])
        cpath = os.path.join(work, lab + '.curve.json')
        json.dump(curve_for(t['style'], W), open(cpath, 'w'), indent=1)
        wlist = os.path.join(work, lab + '.words.list.json')      # voice-dynamics.py wants a bare list
        json.dump(W, open(wlist, 'w'))
        vd = os.path.join(work, lab + '.vd.wav')
        vd_rep = os.path.join(work, lab + '.vd.json')
        run([PY, os.path.join(ROOT, 'template', 'scripts', 'voice-dynamics.py'), '--voice', resolve(t['audio']),
             '--words', wlist, '--curve', cpath, '--out', vd, '--preserve', '--report', vd_rep])
        x = Q.load(vd)
        y, mrep = Q.master(x, target=-14.0)
        proc = os.path.join(out, lab + '.proc.wav')
        Q.write_wav(proc, y)
        run(['ffmpeg', '-v', 'error', '-y', '-i', proc, '-c:a', 'libmp3lame', '-b:a', '192k', os.path.join(out, lab + '.proc.mp3')])
        det_json = os.path.join(work, lab + '.detectors.json')
        run([PY, os.path.join(HERE, 'audio_detectors.py'), '--voice', proc, '--mix', proc, '--words', resolve(t['words']),
             '--json', det_json])
        det = json.load(open(det_json))
        val = {}
        for stage, f in (('raw', resolve(t['audio'])), ('processed', proc)):
            vj = os.path.join(work, f'{lab}.validator.{stage}.json')
            subprocess.run([PY, os.path.join(ROOT, 'tools', 'e2a_narration_validator.py'), '--audio', f, '--words',
                            resolve(t['words']), '--stage', stage, '--json', vj], capture_output=True, text=True)
            v = json.load(open(vj))
            val[stage] = {'verdict': v.get('verdict'), 'summary': v.get('summary')}
        lu = ebur(proc)
        res.append({'label': lab, 'style': t['style'], 'proc': proc, 'loudness': lu, 'master': {'gain_db': mrep['gain_db'], 'limiter': mrep['limiter']},
                    'voice_dynamics': {k: v for k, v in json.load(open(vd_rep)).items() if k not in ('lines', 'tone')},
                    'detectors': summarize_det(det), 'validator': val})
    return res


def summarize_det(det):
    F = det.get('findings', det if isinstance(det, list) else [])
    out = {'FAIL': [], 'WARN': [], 'HUMAN': [], 'PASS': []}
    for f in F:
        v = f.get('verdict') or f.get('class')
        key = 'HUMAN' if 'HUMAN' in str(f.get('class', '')) or v == 'HUMAN-LISTEN-PENDING' else (v if v in out else 'PASS')
        out[key].append(f"{f.get('id')}: {f.get('msg', f.get('detail', ''))}"[:160])
    out['overall'] = det.get('verdict', 'FAIL' if out['FAIL'] else 'WARN' if out['WARN'] else 'PASS')
    return out


def music_offset(track, reveal_t):
    lib = json.load(open(os.path.join(ROOT, 'music', 'cinematic', 'library.json')))
    T = next(x for x in lib['tracks'] if x['id'] == track) if isinstance(lib.get('tracks'), list) else lib['tracks'][track]
    drop = T.get('drop') or 0.0
    return max(0.0, drop - reveal_t), T


def mix(M, out, work, styles=None):
    res = []
    for i, t in enumerate(M['takes']):
        if t['style'] not in MIX_PRESETS or (styles and t['style'] not in styles):
            continue
        P = MIX_PRESETS[t['style']]
        lab = take_label(i, t)
        W = words_of(t['words'])
        wi = next(k for k, w in enumerate(W) if norm(w['text']) == 'watch')
        reveal = W[wi]['start']
        off, T = music_offset(P['track'], reveal)
        mus = os.path.join(work, f"{lab}.{P['track']}.wav")
        run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{off:.3f}', '-i', os.path.join(ROOT, 'music', 'cinematic', T['file']),
             '-t', '20', '-ac', '2', '-ar', '48000', '-c:a', 'pcm_s24le', mus])
        proc = os.path.join(out, lab + '.proc.wav')
        vstem = os.path.join(work, lab + '.voice_m16.wav')          # mix input: the voice-dynamics stem (-16 LUFS)
        shutil.copyfile(os.path.join(work, lab + '.vd.wav'), vstem)
        evdir = os.path.join(work, lab + '.sfx')
        os.makedirs(evdir, exist_ok=True)
        dur = W[-1]['end'] + 1.2
        ev = {'version': f'lab-styles-{lab}', 'voice': vstem, 'words': resolve(t['words']), 'duration': round(dur, 2),
              'events': [{**P['sfx'], 'note': 'one purposeful event per 8 s style demo'}]}
        evp = os.path.join(evdir, 'events.json')
        json.dump(ev, open(evp, 'w'), indent=1)
        run([PY, os.path.join(ROOT, 'tools', 'audio', 'e2a_sound_events.py'), 'render', evp, '--out', evdir])
        mdir = os.path.join(work, lab + '.mix')
        cmd = [PY, os.path.join(HERE, 'adaptive_mix.py'), '--voice', vstem, '--music', mus, '--sfx', os.path.join(evdir, 'sfx_sum.wav'),
               '--words', resolve(t['words']), '--music-trim', str(P['trim_db']), '--target-margin', str(P['margin']),
               '--pause-lift', str(P['pause_lift']), '--auto-events', str(P['auto_events']),
               '--bpm', str(T['bpm']), '--beat0', f"{max(0.0, (T.get('drop') or 0) - off) % (240.0 / T['bpm']):.3f}",
               '--title', f"{t['style']} x {P['track']}", '--out', mdir]
        if P['tension'] == 'reveal':
            cmd += ['--tension', f'{max(0.0, reveal - 2.5):.2f}', f'{reveal:.2f}']
        run(cmd)
        rep = json.load(open(os.path.join(mdir, 'report.json')))
        mixw = os.path.join(mdir, 'mix_master.wav')
        gj, gm = os.path.join(work, lab + '.gate.json'), os.path.join(work, lab + '.gate.md')
        subprocess.run([PY, os.path.join(ROOT, 'tools', 'audio', 'e2a_audio_gate.py'), '--events', os.path.join(evdir, 'events.resolved.json'),
                        '--music', os.path.join(mdir, '02_music_adaptive.wav'), '--mix', mixw, '--version', ev['version'],
                        '--json', gj, '--md', gm], capture_output=True, text=True)
        gate = json.load(open(gj))
        dj = os.path.join(work, lab + '.mixdet.json')
        run([PY, os.path.join(HERE, 'audio_detectors.py'), '--voice', vstem, '--music', os.path.join(mdir, '02_music_adaptive.wav'),
             '--mix', mixw, '--words', resolve(t['words']), '--json', dj])
        base = f"{lab}.music_{P['track']}"
        shutil.copyfile(mixw, os.path.join(out, base + '.wav'))
        shutil.copyfile(os.path.join(mdir, 'mix_master.mp3'), os.path.join(out, base + '.mp3'))
        if os.path.exists(os.path.join(mdir, 'curves.png')):
            shutil.copyfile(os.path.join(mdir, 'curves.png'), os.path.join(out, base + '.curves.png'))
        res.append({'label': lab, 'style': t['style'], 'track': P['track'], 'track_mood': T.get('mood'), 'bpm': T['bpm'],
                    'music_offset_s': round(off, 2), 'drop_lands_at_s': round((T.get('drop') or 0) - off, 2), 'why': P['why'],
                    'sfx_event': P['sfx'], 'loudness': ebur(mixw), 'adaptive_report': {k: rep[k] for k in rep if k in ('master', 'margin', 'B', 'ending', 'summary')},
                    'gate': {'verdict': gate.get('overall'),
                             'checks': {c['id']: c['status'] for c in gate.get('checks', []) if isinstance(c, dict)}},
                    'detectors': summarize_det(json.load(open(dj))), 'files': [base + '.wav', base + '.mp3']})
    return res


# ---------------- comparison pack ----------------

def phrase_groups(W, max_words=6):
    """1-2 line phrase groups: break at . ! ? , and every max_words words."""
    G, cur = [], []
    for w in W:
        cur.append(w)
        t = w['text']
        if t.rstrip('"\')').endswith(('.', '!', '?', ',')) or len(cur) >= max_words:
            G.append(cur)
            cur = []
    if cur:
        G.append(cur)
    return [{'text': ' '.join(x['text'] for x in g), 'start': g[0]['start'], 'end': g[-1]['end']} for g in G]


def font(name):
    cands = {'display': ['/usr/share/fonts/opentype/inter/Inter-Black.otf', '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',
                         '/usr/share/fonts/opentype/inter/Inter-Bold.otf'],
             'body': ['/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', '/usr/share/fonts/opentype/inter/Inter-Medium.otf',
                      '/usr/share/fonts/opentype/inter/Inter-Regular.otf']}[name]
    return next((c for c in cands if os.path.exists(c)), cands[-1])


def pack(M, out, work, metrics=None):
    sr = 48000
    parts, timeline, t0 = [], [], 0.0
    takes = M['takes']
    for i, t in enumerate(takes):
        lab = take_label(i, t)
        x = Q.load(os.path.join(out, lab + '.proc.wav'), sr=sr)
        if i:
            parts.append(np.zeros(int(GAP_S * sr)))
            t0 += GAP_S
        timeline.append({'n': i + 1, 'style': t['style'], 'start_s': round(t0, 3), 'end_s': round(t0 + len(x) / sr, 3), 'label': lab})
        parts.append(x)
        t0 += len(x) / sr
    y = np.concatenate(parts)
    pk = np.max(np.abs(y))
    wav = os.path.join(work, 'styles_comparison.wav')
    Q.write_wav(wav, y, sr=sr)
    mp3 = os.path.join(out, 'STYLES_COMPARISON.mp3')
    run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-c:a', 'libmp3lame', '-b:a', '192k', mp3])
    names = {'tactical_authority': 'TACTICAL AUTHORITY', 'curiosity_suspense': 'CURIOSITY / SUSPENSE',
             'documentary_storytelling': 'DOCUMENTARY STORYTELLING', 'high_energy_social': 'HIGH-ENERGY SOCIAL',
             'educational_clarity': 'EDUCATIONAL CLARITY'}
    L = ['STYLES_COMPARISON.mp3 / STYLES_COMPARISON.mp4 — order (processed takes, -14 LUFS each, 1 s gaps)', '']
    for r in timeline:
        L.append(f"{r['n']}. {r['start_s']:6.2f}-{r['end_s']:6.2f} s  {r['style']}  ({r['label']}.proc.wav)")
    L += ['', 'Subtitles in the MP4: words from script_align.py (energy estimate on the known script) — NOT TTS alignment, NOT STT.']
    open(os.path.join(out, 'STYLES_COMPARISON_ORDER.txt'), 'w').write('\n'.join(L) + '\n')
    # ---- MP4 (ffmpeg drawtext) ----
    tdir = os.path.join(work, 'txt')
    os.makedirs(tdir, exist_ok=True)
    fd, fb = font('display'), font('body')
    F = []
    k = 0

    def txt(s):
        nonlocal k
        k += 1
        p = os.path.join(tdir, f'{k:03d}.txt')
        open(p, 'w').write(s)
        return p.replace(':', r'\:')
    F.append(f"drawtext=fontfile={fb}:textfile={txt('E2A LAB  |  NARRATION STYLES  |  NATHANIEL eleven_v4')}:fontsize=34:fontcolor={GOLD}:x=(w-tw)/2:y=150")
    for j, r in enumerate(timeline):
        a = 0.0 if j == 0 else r['start_s'] - GAP_S          # the name appears in the gap before its take
        b = timeline[j + 1]['start_s'] - GAP_S if j + 1 < len(timeline) else t0 + 0.6
        en = f"enable='between(t,{a:.3f},{b:.3f})'"
        F.append(f"drawtext=fontfile={fb}:textfile={txt(f'{r[chr(110)]} / {len(timeline)}')}:fontsize=40:fontcolor={GOLD}:x=(w-tw)/2:y=380:{en}")
        nm = names.get(r['style'], r['style'])
        F.append(f"drawtext=fontfile={fd}:textfile={txt(nm)}:fontsize={78 if len(nm) <= 20 else 64}:fontcolor=white:x=(w-tw)/2:y=450:{en}")
        F.append(f"drawbox=x=440:y=575:w=200:h=6:color={GOLD}:t=fill:{en}")
        if metrics and r['style'] in metrics:
            m = metrics[r['style']]
            F.append(f"drawtext=fontfile={fb}:textfile={txt(m)}:fontsize=34:fontcolor=0xB8C2D6:x=(w-tw)/2:y=620:{en}")
        W = words_of(takes[j]['words'])
        G = phrase_groups(W)
        for g_i, g in enumerate(G):
            s = r['start_s'] + g['start']
            e = r['start_s'] + (G[g_i + 1]['start'] if g_i + 1 < len(G) and G[g_i + 1]['start'] - g['end'] < 0.5 else g['end'] + 0.25)
            F.append(f"drawtext=fontfile={fb}:textfile={txt(g['text'])}:fontsize=62:fontcolor=white:x=(w-tw)/2:y=1180:"
                     f"enable='between(t,{s:.3f},{e:.3f})'")
    F.append(f"drawtext=fontfile={fb}:textfile={txt('Lab comparison - subtitles from an estimated alignment')}:fontsize=26:fontcolor=0x7F8BA3:x=(w-tw)/2:y=1780")
    dur = t0 + 0.6
    fscript = os.path.join(work, 'filters.txt')
    F = [f.replace('drawtext=', 'drawtext=expansion=none:', 1) for f in F]     # '%' and ':' print literally
    open(fscript, 'w').write(','.join(F))
    mp4 = os.path.join(out, 'STYLES_COMPARISON.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c={NAVY}:s=1080x1920:r=30:d={dur:.2f}', '-i', wav,
         '-filter_script:v', fscript, '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
         '-c:a', 'aac', '-b:a', '192k', '-af', 'apad', '-t', f'{dur:.2f}', '-movflags', '+faststart', mp4])
    return {'timeline': timeline, 'mp3': mp3, 'mp4': mp4, 'duration_s': round(dur, 2), 'peak': round(float(pk), 3),
            'loudness_mp3': ebur(mp3), 'subtitle_groups': sum(len(phrase_groups(words_of(t['words']))) for t in takes)}


def metric_lines(compare_json):
    if not compare_json or not os.path.exists(compare_json):
        return None
    C = json.load(open(compare_json))
    out = {}
    for t in C['takes']:
        m = t['metrics']
        out[t['style']] = f"{m['wpm']:.0f} WPM  |  pitch {m['pitch']['median_hz']:.0f} Hz  |  pauses {100 * m['pause_share']:.0f} %"
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['process', 'mix', 'pack', 'all'])
    ap.add_argument('--manifest', required=True); ap.add_argument('--out', required=True); ap.add_argument('--work', required=True)
    ap.add_argument('--compare', help='style_compare.py JSON (numbers shown in the MP4)')
    ap.add_argument('--report', help='summary JSON path (default WORK/styles_pack.json)')
    a = ap.parse_args(argv)
    M = json.load(open(a.manifest))
    os.makedirs(a.out, exist_ok=True); os.makedirs(a.work, exist_ok=True)
    rp = a.report or os.path.join(a.work, 'styles_pack.json')
    R = json.load(open(rp)) if os.path.exists(rp) else {}
    if a.cmd in ('process', 'all'):
        R['process'] = process(M, a.out, a.work)
    if a.cmd in ('mix', 'all'):
        R['mix'] = mix(M, a.out, a.work)
    if a.cmd in ('pack', 'all'):
        R['pack'] = pack(M, a.out, a.work, metric_lines(a.compare))
    json.dump(R, open(rp, 'w'), indent=1, default=str)
    print(json.dumps(R, indent=1, default=str)[:6000])
    return 0


if __name__ == '__main__':
    sys.exit(main())
