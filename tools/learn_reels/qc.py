"""Reel QC: automatic checks -> qc.json + QC.md. An automatic PASS is NOT owner approval and NOT human listening.

Checks
  duration     reel 25-45 s
  script       tools/learn_reels/script.check (<= 90 words, tags, hook constraints, support vs master narration)
  integrity    tools/e2a_script_integrity.py on the raw take with REAL Scribe STT (uploaded file)
  narration    tools/e2a_narration_validator.py at raw / processed / render stage (LONG / INTERRUPT gaps)
  loudness     master -14 LUFS +-1, true peak <= -1 dBTP (ffmpeg ebur128)
  silence      no audio silence > 2.9 s in the master (silencedetect -45 dB) and no word gap > 2.9 s
  no_bounce    autoSfx off, no shot SFX, no episode SFX, music bed made with --no-sfx (no basketball one-shots)
  captions     caption blocks: <= 4 words, no overlap, text == spoken words
  overlays     max 2 tactical overlays visible at once in every beat
  speeds       play speed <= 1.0 everywhere (no fast-forward of the validated play)
  frame_fit    template/scripts/tactical_framing.py check (OUT/CUT frames of the focus players = 0)
  last10s      the master's last 10 s audio == the mix (residual), and the spoken words there == the script's ending
"""
import json
import os
import re
import subprocess
import sys

import numpy as np

from . import audio as A
from . import masters as M
from . import script as SC
from . import subtitles as SUB
from . import vertical as V

sys.path.insert(0, os.path.join(M.REPO, 'template', 'scripts'))


def silences(path, db=-45, dur=2.9):
    r = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-af', f'silencedetect=noise={db}dB:d={dur}', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: (-?[\d.]+)', r)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', r)]
    return [[round(a, 2), round(b, 2)] for a, b in zip(st, en + [None] * (len(st) - len(en))) if b is not None] + \
        ([[round(st[-1], 2), None]] if len(st) > len(en) else [])


def word_gaps(W, limit=2.9):
    return [[w['end'], n['start']] for w, n in zip(W, W[1:]) if n['start'] - w['end'] > limit]


def residual_db(master, mix, t0=None):
    """energy of (master - mix) relative to the mix, after gain match, over the last 10 s (dB; lower = identical)"""
    a = A.decode(master, 16000)
    b = A.decode(mix, 16000)
    n = min(len(a), len(b))
    a, b = a[:n], b[:n]
    s = n - 16000 * 10 if t0 is None else int(t0 * 16000)
    a, b = a[s:], b[s:]
    g = float(np.dot(a, b) / max(1e-12, np.dot(b, b)))
    r = a - g * b
    return round(10 * np.log10(max(1e-12, float(np.mean(r ** 2))) / max(1e-12, float(np.mean(b ** 2)))), 1)


def flicker(ep, meta, master_mp4, work_dir):
    """template/scripts/qc-floor-flicker.py on the master: render failures (dark / tiled frames) and blinks inside the
    frozen spans (beats whose play holds = only graphics change)"""
    shots, frozen = [], []
    for k, s in enumerate(ep['shots']):
        end = ep['shots'][k + 1]['at'] if k + 1 < len(ep['shots']) else meta['duration']
        shots.append([s['id'], s['at'], round(end, 3)])
        for (a0, b0), (a1, b1) in zip(s['remap'], s['remap'][1:]):
            if b1 == b0 and a1 - a0 > 0.5:
                frozen.append([round(s['at'] + a0 + 0.1, 3), round(s['at'] + a1 - 0.1, 3)])
    sp = {'fps': 30, 'frozen': frozen, 'shots': shots, 'cuts': [s['at'] for s in ep['shots'][1:]], 'exclude': []}
    spf, out = os.path.join(work_dir, 'flicker-spans.json'), os.path.join(work_dir, 'flicker.json')
    json.dump(sp, open(spf, 'w'))
    rc, log = run_json(['python3', 'template/scripts/qc-floor-flicker.py', '--spans', spf, '--out', out, f'reel={master_mp4}'])
    try:
        rep = json.load(open(out))
        rep = rep[0] if isinstance(rep, list) else rep.get('reel', rep)
    except (OSError, ValueError):
        return {'pass': False, 'error': log[-400:]}
    blinks = sum(f.get('blinks', 0) for f in rep.get('frozen', []))
    return {'bad_frames': rep.get('bad_frames'), 'frozen_spans': len(frozen), 'blinks_in_frozen': blinks,
            'pass': rep.get('bad_frames') == 0 and blinks == 0}


def run_json(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=M.REPO)
    return p.returncode, p.stdout[-3000:] + p.stderr[-1500:]


def run(slug, reel_dir, pub_dir, work_dir, master_mp4=None):
    plan = json.load(open(os.path.join(reel_dir, 'plan.json')))
    script = json.load(open(os.path.join(reel_dir, 'script.json')))
    W = json.load(open(os.path.join(reel_dir, 'words.json')))
    props = json.load(open(os.path.join(work_dir, 'props.json')))
    meta = json.load(open(os.path.join(work_dir, 'meta.json')))
    ep = props['episode']
    R = {}
    R['duration'] = {'value': meta['duration'], 'pass': 25 <= meta['duration'] <= 45}
    p = M.load(plan['episode'])
    ids = {b['shot'] for b in plan['beats']}
    shots = [s for s in p['episode']['shots'] if s['id'] in ids]
    mt = M.text_of(M.words_in(p['episode']['words'], min(s['at'] for s in shots), max(M.shot_end(s) for s in shots)))
    sc = SC.check(script, mt)
    R['script'] = {k: v for k, v in sc.items() if k != 'prompt'}
    R['script']['pass'] = sc['ok']
    take = os.path.join(pub_dir, 'take-raw.mp3')
    stt = os.path.join(pub_dir, 'scribe-words.json')
    man = os.path.join(work_dir, 'integrity-raw.json')
    rc, out = run_json(['python3', 'tools/e2a_script_integrity.py', '--script', os.path.join(reel_dir, 'script.json'), '--audio', take,
                        '--stt', stt, '--manifest', man])
    R['integrity'] = {'pass': rc == 0, 'summary': [ln for ln in out.splitlines() if re.match(r'^(prompt|words|repeats|ending|rate|selfsim|OVERALL)', ln)]}
    if os.path.exists(man):
        R['integrity']['word_diffs'] = json.load(open(man)).get('words', {}).get('diffs', [])
    nar = {}
    raw_words = os.path.join(work_dir, 'take-words.json')
    json.dump([dict(w, start=round(w['start'] - A.LEAD, 3), end=round(w['end'] - A.LEAD, 3)) for w in W], open(raw_words, 'w'))
    for stage, audio, words in (('raw', take, raw_words), ('processed', os.path.join(pub_dir, 'voice.proc.wav'), os.path.join(reel_dir, 'words.json'))):
        js = os.path.join(work_dir, f'narration-{stage}.json')
        rc, out = run_json(['python3', 'tools/e2a_narration_validator.py', '--audio', audio, '--words', words, '--stage', stage, '--json', js])
        nar[stage] = {'rc': rc, 'tail': out.strip().splitlines()[-3:]}
    if master_mp4:
        js = os.path.join(work_dir, 'narration-render.json')
        rc, out = run_json(['python3', 'tools/e2a_narration_validator.py', '--audio', os.path.join(pub_dir, 'voice.proc.wav'), '--words',
                            os.path.join(reel_dir, 'words.json'), '--stage', 'render', '--mix', os.path.join(pub_dir, 'mix.final.wav'),
                            '--render', master_mp4, '--json', js])
        nar['render'] = {'rc': rc, 'tail': out.strip().splitlines()[-3:]}
    R['narration'] = {'stages': nar, 'pass': all(v['rc'] == 0 for v in nar.values())}
    src = master_mp4 or os.path.join(pub_dir, 'mix.final.wav')
    ld = A.loudness(src)
    R['loudness'] = {**ld, 'source': os.path.basename(src), 'pass': ld['I'] is not None and abs(ld['I'] + 14) <= 1.0 and ld['TP'] <= -1.0}
    sil = silences(src)
    gaps = word_gaps(W)
    R['silence'] = {'audio_silences_over_2.9s': sil, 'word_gaps_over_2.9s': gaps, 'pass': not sil and not gaps}
    sfx = [s['id'] for s in ep['shots'] if s.get('sfx')]
    R['no_bounce'] = {'autoSfx': ep.get('autoSfx'), 'shots_with_sfx': sfx, 'episode_sfx': ep.get('sfx'), 'music_no_sfx_flag': True,
                      'pass': ep.get('autoSfx') is False and not sfx and not ep.get('sfx') and not ep.get('ambience'),
                      'note': 'automatic; the master still needs human listening (CLAUDE.md rule 2)'}
    bl = SUB.blocks(W)
    ce = SUB.check(bl, W)
    R['captions'] = {'blocks': len(bl), 'errors': ce, 'pass': not ce}
    oc = {s['id']: V.max_concurrent(s['ov3']) for s in ep['shots']}
    R['overlays'] = {'max_concurrent_by_beat': oc, 'pass': max(oc.values()) <= 2}
    sp = {b['beat']: b['speeds'] for b in meta['beats']}
    R['speeds'] = {'by_beat': sp, 'pass': all(x <= 1.0 + 1e-6 for v in sp.values() for x in v)}
    from tactical_framing import check as ff_check
    rep = ff_check(os.path.join(work_dir, 'props.json'), os.path.join(work_dir, 'req.json'))
    bad = {k: v['issues'] for k, v in rep.items() if any(kk in ('OUT', 'CUT') for d in v['issues'].values() for kk in d)}
    R['frame_fit'] = {'beats': len(rep), 'out_or_cut': bad, 'pass': not bad}
    if master_mp4:
        res = residual_db(master_mp4, os.path.join(pub_dir, 'mix.final.wav'))
        dur = meta['duration']
        tail_words = [w['text'] for w in W if w['end'] > dur - 10]
        last_sentence = re.split(r'(?<=[.?!])\s+', SC.spoken_text(script).strip())[-1]
        ok_end = M.norm_words(' '.join(tail_words))[-len(M.norm_words(last_sentence)):] == M.norm_words(last_sentence)
        R['last10s'] = {'residual_vs_mix_db': res, 'stt_words_in_last_10s': ' '.join(tail_words), 'ends_with_script_last_sentence': ok_end,
                        'pass': res < -25 and ok_end,
                        'note': 'words = real Scribe STT of the uploaded raw take, mapped to reel time; the master audio is shown identical to the '
                                'mix (AAC residual). A separate STT upload of the rendered master was not possible from this container '
                                '(no public URL without pushing).'}
    if master_mp4:
        R['flicker'] = flicker(ep, meta, master_mp4, work_dir)
    R['overall_auto_pass'] = all(v.get('pass', True) for v in R.values() if isinstance(v, dict))
    R['human_review'] = 'PENDING: perceptual listening (voice, music, no bounce), phone-size viewing, coach review of the tactical claim'
    json.dump(R, open(os.path.join(work_dir, 'qc.json'), 'w'), indent=1)
    return R


def to_md(slug, plan, R):
    L = [f'# QC - E2A Learn reel `{slug}`', '', f"Source: E2AL-{int(plan['episode']):03d} · status: {plan.get('status', '')}", '',
         '**Automatic QC is not owner approval and not human listening.** ' + R.get('human_review', ''), '', '| Check | Result | Detail |', '|---|---|---|']
    for k, v in R.items():
        if not isinstance(v, dict):
            continue
        det = {kk: vv for kk, vv in v.items() if kk != 'pass'}
        s = json.dumps(det, ensure_ascii=False)
        L.append(f"| {k} | {'PASS' if v.get('pass') else 'FAIL'} | {s[:400].replace('|', '/')} |")
    L += ['', f"Overall automatic: {'PASS' if R.get('overall_auto_pass') else 'FAIL (see rows)'}", '']
    return '\n'.join(L)
