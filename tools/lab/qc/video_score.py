#!/usr/bin/env python3
"""E2A Automated Video Score (Innovation Lab S2, team H qa3).

Seven sub-scores with the owner's weights. Every number is DERIVED FROM REAL CHECK OUTPUTS (no invented scores) and comes
with a justification line and a tag:
  OBJECTIVE      measured by a check with a rule or a physical/owner number (loudness, blink frames, FIBA rule, contracts)
  ESTIMATE       a formula over heuristic outputs (inferred screens, text geometry, shot lengths): useful to compare versions
  HUMAN-PENDING  no automatic signal for this part: NO number is given; the total reports the weight it covers

  weights: tactical accuracy 25 | animation realism 20 | educational clarity 15 | visual quality 15 | narration & mix 10 |
           rhythm & structure 10 | brand consistency 5

Penalty formula (same for every check-based sub-score, so versions compare fairly):
  score = 100 * (1 - min(1, 0.25 * E)) * (1 - min(0.4, 0.04 * H))
  E = distinct ERROR keys (check + player/time span), H = distinct HEURISTIC keys of the checks that feed the sub-score.

Video-kind profiles (wave 4, qascore): --kind 3d_reel_with_audio | silent_3d_prototype | silent_2d_prototype | real_footage | auto
  makes non-applicable checks / sub-scores N/A (reported with the reason, never counted as covered), adds qc-render-tech +
  qc-floor-flicker to the score, solves the V3.3 skeleton when the kind has bodies, and reports per-minute defect rates.
  Batch over many videos: tools/lab/qc/score_batch.py.

  python3 -I tools/lab/qc/video_score.py --name "Last Man V002" --mp4 MASTER.mp4 --clean CLEAN.mp4 --srt S.srt \
      --plays R=lm2-right.json W=lm2-wrong.json --edit-map plates-meta.json --words words.json \
      --voice v.wav --music m.wav [--mix mix.wav] [--vq-json cached_visual_qa.json] --out DIR
"""
import argparse
import collections
import json
import os
import subprocess
import sys
import tempfile
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(LAB))
TEMPLATE = os.path.join(REPO, 'template')
sys.path[:0] = [HERE, LAB]
import bb_checks as BB  # noqa: E402
import motion_checks as MC  # noqa: E402
import video_checks as VC  # noqa: E402
import video_profiles as VP  # noqa: E402
import spans as SP  # noqa: E402

WEIGHTS = collections.OrderedDict([('tactical_accuracy', 25), ('animation_realism', 20), ('educational_clarity', 15),
                                   ('visual_quality', 15), ('narration_mix', 10), ('rhythm_structure', 10), ('brand_consistency', 5)])


def penalty_score(findings):
    E = {(f['check'], f.get('player'), round(f.get('t0') or 0, 0)) for f in findings if f['cls'] == 'ERROR'}
    H = {(f['check'], f.get('player'), round(f.get('t0') or 0, 0)) for f in findings if f['cls'] == 'HEURISTIC'}
    s = 100 * (1 - min(1, 0.25 * len(E))) * (1 - min(0.4, 0.04 * len(H)))
    return round(s, 1), len(E), len(H)


def top(findings, cls, n=4):
    c = collections.Counter(f['check'] for f in findings if f['cls'] == cls)
    return ', '.join(f'{k} x{v}' for k, v in c.most_common(n)) or 'none'


def resolve(p):
    if os.path.exists(p):
        return p
    q = os.path.join(TEMPLATE, 'tactical', 'plays', p + '.json')
    if os.path.exists(q):
        return q
    raise SystemExit(f'play not found: {p}')


ENGINE_CALLS = []   # (c) audit: every engine solve of this Python process = one node process with ONE play (see engine_isolation)


def dump(play_path, hz, td):
    out = os.path.join(td, f'{os.path.basename(play_path)}.{hz}.json')
    cmd = ['node', '--experimental-strip-types', 'scripts/dump-play-frames.mts', os.path.abspath(play_path), out, str(hz)]
    p = subprocess.run(cmd, cwd=TEMPLATE, check=True, capture_output=True)
    ENGINE_CALLS.append({'script': cmd[2], 'play': os.path.abspath(play_path), 'fresh_process': True, 'returncode': p.returncode})
    return out


def engine_isolation(calls):
    """(c) v33guard found order-dependent engine caches (rig.ts trunkCache, motion33 bmemo/fmemo) shared by the plays of ONE
    node process. The QC tools never solve two plays in one process: every sampler dump and every V3.3 skeleton solve is a
    separate `node` / `tsx` subprocess with exactly one play path (asserted here, proven by tools/tests/test_lab_qaspan.py:
    single vs batch identical)."""
    bad = [c for c in calls if not c.get('fresh_process') or not c.get('play') or isinstance(c.get('play'), (list, tuple))]
    return {'engine_solves': len(calls), 'one_play_per_process': not bad,
            'scripts': sorted({c['script'] for c in calls}), 'violations': bad}


# ------------------------------------------------------------------ sub-scores
def tactical_and_realism(plays, edit_map, words, skeleton=False, windows=None):
    """plays {key: path}. Tactical = bb_checks (screens, bounds, spacing, formation, defence, 3 s, backcourt) + ball_state
    (travel / double dribble, FIBA). Realism = root kinematics (POS_JUMP, SPEED, ACCEL, YAW, FACING) + body overlap +
    e2a_ball_control + e2a_ball_rules_ext (ball physics / hands). Narration consistency is returned for clarity."""
    import qc2
    tac, rea, narr, ran = [], [], {'checked': 0, 'bad': 0, 'skipped': 0, 'findings': []}, []
    meta = {'play_seconds': 0.0, 'skeleton': {}, 'outside_shown': [], 'shown': {}}
    windows = windows or {}
    td = tempfile.mkdtemp(prefix='vscore_')
    for key, pp in plays.items():
        play = json.load(open(pp))
        d30 = dump(pp, 30, td)
        D = json.load(open(d30))
        mapper = BB.time_mapper(edit_map, key) if edit_map else None
        F, info = BB.run_all(play, D, words if words else None, mapper)
        for f in F:
            f['play'] = key
        tac += [f for f in F if not f['check'].startswith('NARRATION')]
        nf = [f for f in F if f['check'].startswith('NARRATION_') and f['cls'] != 'HUMAN']
        if 'narration' in info:
            narr['checked'] += info['narration']['checked_assertions']
            narr['skipped'] += len(info['narration']['skipped_hypothetical'])
            narr['bad'] += len(nf)
            narr['findings'] += nf
        d60 = dump(pp, 60, td)
        r, _ = qc2.existing_ball_state(pp, d60)
        tac += [dict(f, play=key) for f in r if f['cls'] != 'HUMAN']
        r, _ = qc2.existing_ball(pp, d60)
        rea += [dict(f, play=key) for f in r if f['cls'] != 'HUMAN']
        D60 = json.load(open(d60))
        S = MC.series(D60)
        rea += [dict(f, play=key) for f in MC.kinematics(D60, S) + MC.bodies(D60)]
        fr = D60['frames']
        full_s = float(fr[-1]['t'] - fr[0]['t']) if fr else 0.0
        if windows.get(key):      # (b) opt-in: only the play stretch the video SHOWS counts
            meta['play_seconds'] += SP.shown_seconds(windows[key])
            meta['shown'][key] = {'play_seconds_full': round(full_s, 2), 'play_seconds_shown': round(SP.shown_seconds(windows[key]), 2),
                                  'windows': windows[key]}
        else:
            meta['play_seconds'] += full_s
        if skeleton:   # V3.3 skeleton solve (feet, pelvis, trunks, palms + motion_validate); failure is reported, never hidden
            md, err = qc2.dump_skeleton(pp, os.path.join(td, f'{key}.mdump30.json'))
            ENGINE_CALLS.append({'script': 'scripts/lab-qc-motion-dump.mts', 'play': os.path.abspath(pp), 'fresh_process': True,
                                 'returncode': 0 if md else 1})
            if md:
                M = json.load(open(md))
                rea += [dict(f, play=key) for f in MC.feet(M, play) if f['cls'] != 'HUMAN']
                r, _ = qc2.existing_motion(md)
                rea += [dict(f, play=key) for f in r if f['cls'] != 'HUMAN']
                meta['skeleton'][key] = 'ran'
            else:
                meta['skeleton'][key] = 'failed: ' + (err or '')[-160:]
        else:
            meta['skeleton'][key] = 'not run'
        if windows.get(key):
            n0 = len(tac) + len(rea)
            tac_k = [f for f in tac if f.get('play') == key]
            rea_k = [f for f in rea if f.get('play') == key]
            tk, to = SP.restrict_play(tac_k, windows[key])
            rk, ro = SP.restrict_play(rea_k, windows[key])
            tac = [f for f in tac if f.get('play') != key] + tk
            rea = [f for f in rea if f.get('play') != key] + rk
            meta['outside_shown'] += [dict(f, subscore='tactical_accuracy') for f in to] + [dict(f, subscore='animation_realism') for f in ro]
            meta['shown'][key]['findings_outside_shown'] = n0 - len(tac) - len(rea)
        ran.append(f'{key}={os.path.basename(pp)}')
    return tac, rea, narr, ran, meta


def _block(findings, seconds, prof, na_sink, sub):
    """penalty score on the APPLICABLE findings + per-minute normalisation; N/A findings go to na_sink (by sub-score)."""
    keep, na = VP.split_na(findings, prof)
    na_sink += [dict(f, subscore=sub) for f in na]
    s, e, h = penalty_score(keep)
    return keep, s, e, h, VP.normalise(e, h, seconds)


def resolve_kind(a, info):
    """(profile or None, kind source). None = legacy behaviour (no --kind)."""
    if not getattr(a, 'kind', None):
        return None, None
    if a.kind == 'auto':
        rgb = VC.frames(a.mp4, 90, 160, 'rgb24')[::15]
        k, src = VP.auto_kind(info['audio'], rgb)
    else:
        k, src = a.kind, 'declared'
    return VP.profile(k, info['audio'] if info else None), src


def run(a):
    os.makedirs(a.out, exist_ok=True)
    plays = dict(kv.split('=', 1) for kv in (a.plays or []))
    plays = {k: resolve(v) for k, v in plays.items()}
    edit_map = json.load(open(a.edit_map)) if a.edit_map else None
    words = None
    if a.words:
        w = json.load(open(a.words))
        words = w['words'] if isinstance(w, dict) else w
        words = [dict(x, type=x.get('type', 'word')) for x in words]
    subs, evidence, na_findings = collections.OrderedDict(), {}, []
    info = VC.probe(a.mp4) if a.mp4 else None
    prof, kind_src = resolve_kind(a, info)
    vdur = info['duration'] if info else 0.0
    sp = SP.load(getattr(a, 'spans_json', None))      # wave 6 opt-in: kind spans, designed spans, play windows
    span_meta = {}
    calls0 = len(ENGINE_CALLS)
    human = []

    def na_sub(k):
        return prof and k in prof['na_subscores']

    # visual QA (one decode) - cached report allowed (it is the same tool's JSON)
    vq = None
    if a.vq_json and os.path.exists(a.vq_json):
        vq = json.load(open(a.vq_json))
    elif a.mp4:
        import visual_qa as VQ
        F, meas = VQ.run(a.mp4, a.clean, a.srt, a.cuts)
        vq = {'findings': F, 'measures': meas}
        json.dump(vq, open(os.path.join(a.out, 'visual_qa.json'), 'w'), indent=1, default=float)

    # profile runs: the production video gates (qc2 adapters) join the score, gated by kind
    gate = {'visual': [], 'audio': []}
    if prof and a.mp4:
        import qc2
        td = tempfile.mkdtemp(prefix='vscore_rt_')
        r, _ = qc2.existing_render_tech(a.mp4, td)
        for f in r:
            if f['cls'] == 'HUMAN':
                continue
            gate['audio' if f['check'] in ('RT_AUDIO', 'RT_NO_AUDIO', 'RT_BOUNCE_SFX') else 'visual'].append(f)
        r, _ = qc2.existing_floor_flicker(a.mp4, getattr(a, 'floor_spans', None), td)
        gate['visual'] += [f for f in r if f['cls'] != 'HUMAN']

    # 1 + 2 tactical / realism
    skel_meta = {}
    if plays:
        want_skel = bool(prof and prof['skeleton'] and not getattr(a, 'no_skeleton', False)) or getattr(a, 'skeleton', False)
        tac, rea, narr, ran, meta = tactical_and_realism(plays, edit_map, words, skeleton=want_skel,
                                                         windows=sp['play_windows'] if sp else None)
        skel_meta = meta['skeleton']
        psec = meta['play_seconds']
        if sp:
            span_meta['play_shown'] = meta['shown']
            span_meta['outside_shown_findings'] = meta['outside_shown']
        tac, s, e, h, nm = _block(tac, psec, prof, na_findings, 'tactical_accuracy')
        subs['tactical_accuracy'] = {'score': s, 'tag': 'OBJECTIVE' if e else 'ESTIMATE', 'norm': nm, 'time_base': 'play',
                                     'why': f'bb_checks + ball_state on {len(plays)} play(s) [{", ".join(ran)}]: {e} ERROR keys ({top(tac, "ERROR")}), '
                                            f'{h} HEURISTIC keys ({top(tac, "HEURISTIC")}). HUMAN-PENDING inside: coach review of the read.'}
        human.append('tactical_accuracy: coach review of the read / coverage (validators prove geometry, not basketball sense)')
        if na_sub('animation_realism'):
            subs['animation_realism'] = {'score': None, 'tag': 'N/A', 'why': prof['na_subscores']['animation_realism']}
        else:
            rea, s, e, h, nm = _block(rea, psec, prof, na_findings, 'animation_realism')
            ran_sk = [k for k, v in skel_meta.items() if v == 'ran']
            cov = 1.0
            if prof and prof['skeleton'] and len(ran_sk) < len(plays):
                cov = VP.ROOT_SHARE
            sk_txt = (f'V3.3 skeleton solved for {len(ran_sk)}/{len(plays)} play(s) (feet, pelvis, trunks, palms, motion_validate)'
                      if want_skel else ('Root only (V3.3 skeleton not solved here): feet / joints = HUMAN-PENDING' if not prof or prof['skeleton']
                                         else 'no skeleton for this kind (board dots, no bodies)'))
            if cov < 1:
                sk_txt += f'; skeleton missing -> only {VP.ROOT_SHARE:.0%} of this weight counted as covered (declared split)'
            subs['animation_realism'] = {'score': s, 'tag': 'ESTIMATE', 'norm': nm, 'time_base': 'play', 'coverage': cov,
                                         'skeleton': skel_meta,
                                         'why': f'root kinematics vs cited human limits + body overlap + ball/hand validators: {e} ERROR keys '
                                                f'({top(rea, "ERROR")}), {h} HEURISTIC ({top(rea, "HEURISTIC")}). {sk_txt}.'}
            human.append('animation_realism: watch every HEURISTIC motion span at phone size (does the body read natural?)')
        evidence['tactical'] = tac
        evidence['realism'] = rea
    else:
        narr = None
        subs['tactical_accuracy'] = {'score': None, 'tag': 'HUMAN-PENDING', 'why': 'no canonical play given: nothing measured'}
        human.append('tactical_accuracy: no play given -> coach review of the whole video')
        if na_sub('animation_realism'):
            subs['animation_realism'] = {'score': None, 'tag': 'N/A', 'why': prof['na_subscores']['animation_realism']}
        else:
            subs['animation_realism'] = {'score': None, 'tag': 'HUMAN-PENDING', 'why': 'no canonical play given: nothing measured'}
            human.append('animation_realism: no play given -> motion review by eye')

    vf = vq['findings'] if vq else []
    vm = vq['measures'] if vq else {}
    # 3 educational clarity: narration consistency + subtitle readability
    parts, why = [], []
    if narr and narr['checked']:
        ok = max(0, narr['checked'] - narr['bad']) / narr['checked']
        parts.append(100 * ok)
        why.append(f'narration vs play: {narr["checked"] - narr["bad"]}/{narr["checked"]} event assertions match the play '
                   f'({narr["skipped"]} hypothetical sentences skipped)')
        evidence['narration'] = narr['findings']
    if vm.get('text'):
        g = vm['text'].get('groups', [])
        bad = {(f['check']) for f in vf if f['check'].startswith('SUB_')}
        nbad_groups = sum(1 for x in g if (x.get('line_px') or 99) < 38 or (x.get('contrast') or 9) < 3.0 or (x['t1'] - x['t0']) < 0.7)
        rd = 100 * (1 - nbad_groups / max(1, len(g)))
        parts.append(rd)
        why.append(f'burned-in text: {len(g) - nbad_groups}/{len(g)} groups readable (>= 0.7 s, line >= 38 px, WCAG >= 3:1); '
                   f'median line {vm["text"].get("median_line_px_1920")} px, median contrast {vm["text"].get("median_contrast")}:1; flags {sorted(bad) or "none"}')
    if parts:
        subs['educational_clarity'] = {'score': round(float(np.mean(parts)), 1), 'tag': 'ESTIMATE',
                                       'why': '; '.join(why) + '. HUMAN-PENDING inside: does the viewer learn the concept?'}
    else:
        subs['educational_clarity'] = {'score': None, 'tag': 'HUMAN-PENDING', 'why': 'no words and no CLEAN twin: nothing measured'}
    human.append('educational_clarity: does the viewer learn the concept? (no script can judge it)')

    # 4 visual quality
    if vq:
        vis = [f for f in vf if not f['check'].startswith(('SUB_TOO_SHORT', 'SUB_TOO_SMALL', 'SUB_CONTRAST', 'SRT_', 'FROZEN', 'LOCAL_DROPOUT'))]
        vis += gate['visual']
        if sp and (sp['kind_spans'] or sp['designed']):
            ff = SP.floor_bad_frames(a.mp4) if any(f['check'] == 'FLOOR_BAD_FRAMES' for f in vis) else None
            vis, vna = SP.classify_video(vis, sp, info['fps'] if info else 30.0, ff)
            na_findings += [dict(f, subscore='visual_quality') for f in vna]
            span_meta['span_na_findings'] = len(vna)
        vis, s, e, h, nm = _block(vis, vdur, prof, na_findings, 'visual_quality')
        extra = ' + qc-render-tech + qc-floor-flicker (kind-gated)' if prof else ''
        subs['visual_quality'] = {'score': s, 'tag': 'OBJECTIVE' if e else 'ESTIMATE', 'norm': nm, 'time_base': 'video',
                                  'why': f'visual_qa{extra}: {e} ERROR keys ({top(vis, "ERROR")}), {h} HEURISTIC keys ({top(vis, "HEURISTIC")}); '
                                         f'sharpness median {vm.get("sharpness_median")}; FROZEN spans (planned freezes are style) and LOCAL_DROPOUT (low precision: player occlusion) are listed in evidence but not scored.'}
        evidence['visual'] = vis
        human.append('visual_quality: watch once at phone size and confirm each HEURISTIC span (blink / cut / safe area)')
    else:
        subs['visual_quality'] = {'score': None, 'tag': 'HUMAN-PENDING', 'why': 'no MP4'}

    # 5 narration & mix
    import audio_hook as AH
    if na_sub('narration_mix'):
        subs['narration_mix'] = {'score': None, 'tag': 'N/A', 'why': prof['na_subscores']['narration_mix']}
        na_findings += [dict(f, subscore='narration_mix', na_reason=prof['na_subscores']['narration_mix']) for f in gate['audio']]
    elif prof and prof['audio'] and info and not info['audio'] and not (a.voice or a.mix):
        nf = [{'cls': 'ERROR', 'check': 'NO_AUDIO_STREAM', 'player': None, 't0': 0, 't1': vdur, 'value': None, 'limit': None,
               'note': f'kind {prof["kind"]} expects voice + music but the MP4 has no audio stream', 'source': 'video_score.py'}]
        subs['narration_mix'] = {'score': 0.0, 'tag': 'OBJECTIVE', 'norm': VP.normalise(1, 0, vdur), 'time_base': 'video',
                                 'why': 'no audio stream in a kind that requires voice + music (ffprobe)'}
        evidence['audio'] = nf
    elif a.mp4 or a.voice or a.mix:
        af, am = AH.run({'voice': a.voice, 'music': a.music, 'sfx': a.sfx, 'mix': a.mix, 'mp4': a.mp4, 'words': None})
        af = [f for f in af if f['cls'] != 'HUMAN'] + gate['audio']
        af, s, e, h, nm = _block(af, vdur, prof, na_findings, 'narration_mix')
        lo = am.get('loudness') or {}
        subs['narration_mix'] = {'score': s, 'tag': 'OBJECTIVE', 'norm': nm, 'time_base': 'video',
                                 'why': f'audio hook [{", ".join(am["ran"])}]: {e} ERROR ({top(af, "ERROR")}), {h} HEURISTIC ({top(af, "HEURISTIC")}); '
                                        f'loudness {lo.get("lufs")} LUFS / TP {lo.get("true_peak")} dBFS (owner -14 +-1, <= -1). HUMAN-PENDING inside: listening.'}
        evidence['audio'] = af
        human.append('narration_mix: listen (headphones + phone): no ball-bounce sound (rule 2), voice over music; real STT of the last 10 s (rule 8)')
    else:
        subs['narration_mix'] = {'score': None, 'tag': 'HUMAN-PENDING', 'why': 'no audio input'}

    # 6 rhythm & structure: shot length, longest static stretch, voice gaps, hook
    if info and vm:
        cuts = sorted(set([0.0] + list(a.cuts or vm.get('cuts_measured', [])) + [info['duration']]))
        shots = np.diff(cuts)
        pts, why = [], []
        if prof and len(shots) == 1 and not a.cuts:
            # one 'shot' = no hard cut found: board transitions / cross-fades are not detected, so shot length is UNKNOWN, not 0
            why.append('no hard cut detected and no planned cuts given (cross-fades / board transitions are invisible to the cut '
                       'detector): shot length NOT scored')
        else:
            asl = float(np.mean(shots))
            pts.append(100 if 2.0 <= asl <= 6.0 else max(0, 100 - 25 * min(abs(asl - 2.0), abs(asl - 6.0))))
            why.append(f'average shot {asl:.1f} s over {len(shots)} shots (target 2-6 s)')
            longest = float(shots.max())
            pts.append(100 if longest <= 9 else max(0, 100 - 10 * (longest - 9)))
            why.append(f'longest shot {longest:.1f} s (<= 9 s)')
        if words:
            ws = [w for w in words if w.get('type', 'word') == 'word']
            gaps = [b['start'] - a_['end'] for a_, b in zip(ws[:-1], ws[1:])]
            long_g = [g for g in gaps if g > 2.9]
            pts.append(100 if not long_g else max(0, 100 - 30 * len(long_g)))
            why.append(f'voice gaps > 2.9 s: {len(long_g)} (max {max(gaps):.2f} s); first word at {ws[0]["start"]:.2f} s')
            pts.append(100 if ws[0]['start'] <= 1.0 else 60)
        rng = (a.duration_range or [15, 60])
        if prof and not prof['duration_applies'] and not a.duration_range:
            why.append(f'duration {info["duration"]:.1f} s (reel window N/A for kind {prof["kind"]})')
        else:
            pts.append(100 if rng[0] <= info['duration'] <= rng[1] else 50)
            why.append(f'duration {info["duration"]:.1f} s (range {rng[0]}-{rng[1]})')
        if pts:
            subs['rhythm_structure'] = {'score': round(float(np.mean(pts)), 1), 'tag': 'ESTIMATE',
                                        'why': '; '.join(why) + '. HUMAN-PENDING inside: retention / hook quality.'}
        else:
            subs['rhythm_structure'] = {'score': None, 'tag': 'HUMAN-PENDING', 'why': '; '.join(why) + ': nothing measured'}
        human.append('rhythm_structure: hook strength / retention / pacing by eye (human or platform data)')
    else:
        subs['rhythm_structure'] = {'score': None, 'tag': 'HUMAN-PENDING', 'why': 'no MP4'}

    # 7 brand consistency: palette presence on sampled frames (gold / navy) + red budget
    if a.mp4:
        RGB = VC.frames(a.mp4, 90, 160, 'rgb24')[::15].astype(np.int16)

        def near(c, tol):
            return (np.abs(RGB - np.array(c)).max(-1) <= tol)
        sat = (RGB.max(-1) - RGB.min(-1)) / np.maximum(1, RGB.max(-1))
        gold = (near((201, 162, 77), 22) & (sat > 0.55)).mean((1, 2))   # the wood floor is warm but less saturated than brand gold
        navy = near((11, 28, 61), 18).mean((1, 2))
        red = ((RGB[..., 0] > 170) & (RGB[..., 1] < 90) & (RGB[..., 2] < 90)).mean((1, 2))
        fg = float((gold > 0.002).mean())
        fn = float((navy > 0.003).mean())
        pts = [100 * min(1, fg / 0.5), 100 * min(1, fn / 0.3)]
        subs['brand_consistency'] = {'score': round(float(np.mean(pts)), 1), 'tag': 'ESTIMATE',
                                     'why': f'palette on {len(RGB)} sampled frames: gold accent (> 0.2 % px) in {fg:.0%} (target >= 50 %), navy (> 0.3 % px) in {fn:.0%} '
                                            f'(target >= 30 %), red pixels in {float((red > 0.002).mean()):.0%} of frames (red = defence errors only: '
                                            'HUMAN-PENDING whether each use is a defence error). Logo / fonts = HUMAN-PENDING.'}
        human.append('brand_consistency: logo version (2026 crest), fonts (Anton / Inter), every red use = a defence error')
    else:
        subs['brand_consistency'] = {'score': None, 'tag': 'HUMAN-PENDING', 'why': 'no MP4'}

    subs = collections.OrderedDict((k, subs[k]) for k in WEIGHTS)
    cov = lambda v: v.get('coverage', 1.0)
    scored = {k: v for k, v in subs.items() if v['score'] is not None}
    covered = round(sum(WEIGHTS[k] * cov(v) for k, v in scored.items()), 1)
    applicable = sum(WEIGHTS[k] for k, v in subs.items() if v['tag'] != 'N/A')
    pts = sum(WEIGHTS[k] * cov(v) * v['score'] / 100 for k, v in scored.items())
    # per-minute variant: check-based sub-scores use their per-minute score, the others are unchanged
    pts_n = sum(WEIGHTS[k] * cov(v) * (v['norm']['score_per_min'] if v.get('norm') else v['score']) / 100 for k, v in scored.items())
    rep = {'name': a.name, 'generated': time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), 'weights': WEIGHTS,
           'subscores': subs, 'points': round(pts, 1), 'covered_weight': covered,
           'score_over_covered': round(100 * pts / covered, 1) if covered else None,
           'inputs': {k: getattr(a, k) for k in ('mp4', 'clean', 'srt', 'edit_map', 'words', 'voice', 'music', 'sfx', 'mix')}, 'plays': plays,
           'evidence': evidence}
    if prof:
        rep.update({'kind': prof['kind'], 'kind_source': kind_src, 'kind_desc': prof['desc'], 'applicable_weight': applicable,
                    'coverage_of_applicable': round(covered / applicable, 3) if applicable else None,
                    'not_applicable_weight': 100 - applicable,
                    'points_per_min': round(pts_n, 1), 'score_over_covered_per_min': round(100 * pts_n / covered, 1) if covered else None,
                    'video_seconds': round(vdur, 2), 'not_applicable_findings': na_findings,
                    'top_defects': top_defects(subs, evidence), 'human_review': human, 'skeleton': skel_meta})
    if sp:
        rep['spans'] = {'kind_spans': sp['kind_spans'], 'designed': sp['designed'], 'play_windows': sp['play_windows'], 'source': sp['source'],
                        **span_meta}
    if plays and (prof or sp):
        rep['engine_isolation'] = engine_isolation(ENGINE_CALLS[calls0:])
    json.dump(rep, open(os.path.join(a.out, 'video_score.json'), 'w'), indent=1, default=float)
    open(os.path.join(a.out, 'video_score.md'), 'w').write(to_md(rep))
    return rep


EVIDENCE_SUB = {'tactical': 'tactical_accuracy', 'realism': 'animation_realism', 'visual': 'visual_quality', 'audio': 'narration_mix',
                'narration': 'educational_clarity'}


def top_defects(subs, evidence, n=3):
    """The n worst defects: ERROR before HEURISTIC, then by sub-score weight, one row per check (first occurrence + count)."""
    rows = {}
    for ek, F in evidence.items():
        sub = EVIDENCE_SUB.get(ek, ek)
        if subs.get(sub, {}).get('tag') == 'N/A':
            continue
        for f in F:
            if f['cls'] not in ('ERROR', 'HEURISTIC'):
                continue
            key = (sub, f['check'])
            r = rows.setdefault(key, {'subscore': sub, 'check': f['check'], 'cls': f['cls'], 'n': 0, 't0': f.get('t0'), 't1': f.get('t1'),
                                      'player': f.get('player'), 'play': f.get('play'), 'note': str(f.get('note', ''))[:140],
                                      'time_base': 'play' if sub in ('tactical_accuracy', 'animation_realism') else 'video'})
            r['n'] += 1
            if f['cls'] == 'ERROR' and r['cls'] != 'ERROR':
                r.update(cls='ERROR', t0=f.get('t0'), t1=f.get('t1'), player=f.get('player'), note=str(f.get('note', ''))[:140])
    order = sorted(rows.values(), key=lambda r: (r['cls'] != 'ERROR', -WEIGHTS.get(r['subscore'], 0), -r['n']))
    return order[:n]



def to_md(rep):
    L = [f'# E2A Video Score: {rep["name"]}', '', f'Generated {rep["generated"]} by `tools/lab/qc/video_score.py`.', '']
    if rep.get('kind'):
        L += [f'Kind: **{rep["kind"]}** ({rep["kind_source"]}): {rep["kind_desc"]}. Not applicable weight: {rep["not_applicable_weight"]}.', '',
              f'**{rep["points"]} points of the {rep["covered_weight"]} weight covered by automatic checks** (applicable weight '
              f'{rep["applicable_weight"]}, coverage {rep["coverage_of_applicable"]:.0%}) = {rep["score_over_covered"]} / 100 on the covered part; '
              f'per-minute normalised: {rep["score_over_covered_per_min"]} / 100. HUMAN-PENDING parts carry no number; N/A parts are not counted.', '']
    else:
        L += [f'**{rep["points"]} points of the {rep["covered_weight"]} weight covered by automatic checks** '
              f'(= {rep["score_over_covered"]} / 100 on the covered part). HUMAN-PENDING parts carry no number.', '']
    L += ['| sub-score | weight | score | per-min score | points | tag | justification |', '|---|---|---|---|---|---|---|']
    for k, v in rep['subscores'].items():
        w = rep['weights'][k]
        sc = '-' if v['score'] is None else v['score']
        pm = v['norm']['score_per_min'] if v.get('norm') else '-'
        pt = '-' if v['score'] is None else round(w * v.get('coverage', 1.0) * v['score'] / 100, 1)
        L.append(f'| {k} | {w} | {sc} | {pm} | {pt} | {v["tag"]} | {v["why"].replace("|", "/")} |')
    L += ['', 'Formula: score = 100 * (1 - min(1, 0.25 E)) * (1 - min(0.4, 0.04 H)) for check-based sub-scores (E/H = distinct ERROR /',
          'HEURISTIC keys); per-min score = same formula on E and H per minute of measured time (play or video seconds, floor 30 s).',
          'Evidence rows are in video_score.json (`evidence`).']
    if rep.get('top_defects'):
        L += ['', '## Top defects', ''] + [f'- {d["cls"]} {d["check"]} x{d["n"]} ({d["subscore"]}) at {d["t0"]}-{d["t1"]} s {d["time_base"]} time'
                                          f'{" play " + str(d["play"]) if d.get("play") else ""}{" player " + str(d["player"]) if d.get("player") else ""}: {d["note"]}'
                                          for d in rep['top_defects']]
    if rep.get('not_applicable_findings'):
        c = collections.Counter((f['check'], f['na_reason']) for f in rep['not_applicable_findings'])
        L += ['', '## Not applicable for this kind (kept, not scored)', ''] + [f'- {k} x{n}: {why}' for (k, why), n in c.items()]
    if rep.get('spans'):
        S = rep['spans']
        L += ['', '## Declared time spans (opt-in, wave 6)', '', f"source: {S.get('source') or 'manifest'}"]
        L += [f"- kind span {x['t0']:.2f}-{x['t1']:.2f} s: {x['kind']} {x['label']}" for x in S['kind_spans']]
        L += [f"- designed {x['t0']:.2f}-{x['t1']:.2f} s ({', '.join(x['checks'])}): {x['why']}" for x in S['designed']]
        for k, v in (S.get('play_shown') or {}).items():
            L.append(f"- play {k}: {v['play_seconds_shown']} of {v['play_seconds_full']} play seconds shown; "
                     f"{v.get('findings_outside_shown', 0)} findings outside the shown stretch (not scored)")
    if rep.get('engine_isolation'):
        ei = rep['engine_isolation']
        L += ['', f"Engine isolation: {ei['engine_solves']} engine solves, one play per process = {ei['one_play_per_process']}."]
    if rep.get('human_review'):
        L += ['', '## HUMAN review', ''] + [f'- {h}' for h in rep['human_review']]
    return '\n'.join(L) + '\n'


def compare_md(reps):
    keys = list(WEIGHTS)
    L = ['| sub-score | weight | ' + ' | '.join(r['name'] for r in reps) + ' |', '|---|---|' + '---|' * len(reps)]
    for k in keys:
        L.append(f'| {k} | {WEIGHTS[k]} | ' + ' | '.join('-' if r['subscores'][k]['score'] is None else
                                                          f'{r["subscores"][k]["score"]} ({r["subscores"][k]["tag"]})' for r in reps) + ' |')
    L.append('| **points / covered weight** | | ' + ' | '.join(f'**{r["points"]} / {r["covered_weight"]}**' for r in reps) + ' |')
    return '\n'.join(L) + '\n'


def parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--name', required=True)
    ap.add_argument('--mp4'); ap.add_argument('--clean'); ap.add_argument('--srt')
    ap.add_argument('--plays', nargs='*', help='KEY=play.json (KEY = the edit map "play" letter)')
    ap.add_argument('--edit-map'); ap.add_argument('--words')
    ap.add_argument('--voice'); ap.add_argument('--music'); ap.add_argument('--sfx'); ap.add_argument('--mix')
    ap.add_argument('--cuts', type=float, nargs='*', help='planned edit points (s); default: the edit map shot starts')
    ap.add_argument('--duration-range', type=float, nargs=2)
    ap.add_argument('--vq-json', help='reuse a visual_qa.py JSON for this MP4 (skips the decode)')
    ap.add_argument('--kind', choices=list(VP.KINDS) + ['auto'],
                    help='video-kind profile (tools/lab/qc/video_profiles.py): non-applicable checks / sub-scores become N/A, '
                         'qc-render-tech + qc-floor-flicker join the score, per-minute rates are reported. Omit = legacy run')
    ap.add_argument('--skeleton', action='store_true', help='solve the V3.3 skeleton even without --kind (about 8 s per play)')
    ap.add_argument('--no-skeleton', action='store_true', help='with --kind: skip the V3.3 solve (realism counted at ROOT_SHARE)')
    ap.add_argument('--floor-spans', help='spans.json for qc-floor-flicker (frozen spans) when --kind is given')
    ap.add_argument('--spans-json', help='wave 6 opt-in: kind_spans / designed / play_windows (tools/lab/qc/spans.py); omit = unchanged')
    ap.add_argument('--out', required=True)
    return ap


if __name__ == '__main__':
    a = parser().parse_args()
    if a.edit_map and a.cuts is None:
        a.cuts = [s['edit'][0] for s in json.load(open(a.edit_map))['map'][1:]]
    rep = run(a)
    print(to_md(rep))
