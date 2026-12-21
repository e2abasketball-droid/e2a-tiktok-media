#!/usr/bin/env python3
"""E2A AUTOMATIC QC V2 (Innovation Lab, 2026-12-20) - ONE runner for a play (+ optional rendered MP4, props, stems).

It runs the EXISTING checks that apply (it never re-implements them) and the NEW qc2 checks, and writes one JSON + one
Markdown report with three classes:
  ERROR      provable: a physical bound, a measured geometric fact, an owner rule with a number (loudness), a contract
  HEURISTIC  an alert from an engineering tolerance or an image heuristic: a person decides
  HUMAN      something no script can judge (listening, coach review, real STT of the last 10 s, visual confirmation)
Nothing is suppressed or downgraded to look better; every existing tool's FAIL is kept with its source.

  python3 -I tools/lab/qc/qc2.py --play horns-rp-a-help --out /tmp/qc2/horns
  python3 -I tools/lab/qc/qc2.py --play path/to/lm2-right.json --mp4 CLEAN.mp4 --props props.json \
        --voice voice.wav --mix mix.wav --duration-range 46 50 --out /tmp/qc2/lastman
Options: --no-skeleton (skip the 12 s V3.3 solve), --dump/--mdump (reuse dumps), --target-duration S [--tolerance S],
         --planned-freeze A B (repeatable). Exit code 1 when any ERROR.

Integration wave (2026-12-20): the Wave A Lab tools also run when their inputs exist (each one only adapts, never re-implements):
  --play                 -> tools/lab/ball/ball_state.py (state machine + FIBA travel via fiba_travel.py) [--feet F.json]
  --props                -> tools/lab/qc/overlay_key_audit.py (index-keyed overlay reuse = THE LAST MAN ring flicker cause)
  --mp4 + --ring-track T -> tools/lab/qc/overlay_flicker.py track (per-marker blink / dropout measured in the video)
  --mp4                  -> template/scripts/qc-floor-flicker.py (bad frames; blinks/dips in --floor-spans frozen spans)
  --voice + --music      -> tools/lab/audio/audio_qc2.py analyze (voice-over-music margin, ducking, cuts) [--sfx --words --mix]
  --audio-detect         -> tools/lab/audio/audio_detectors.py (opt-in; AUTO FAIL=ERROR, AUTO WARN=HEURISTIC, HUMAN-LISTEN=HUMAN)
Session 2 (team H qa3), opt-in flags (default run unchanged):
  --bb [--narration-words W --edit-map M --map-play K] -> tools/lab/qc/bb_checks.py (screens, bounds, spacing, formation,
                         static defenders, 3 s, backcourt, narration vs play)
  --visual-qa [--clean C --srt S]                      -> tools/lab/qc/visual_qa.py (track-free blink, glitch frames, cuts,
                         sharpness, burned-in text size / time / contrast / safe area / clipping)
  --audio-hook                                         -> tools/lab/qc/audio_hook.py (audio_qc2 + every DETECTORS entry team D adds)
Wave 4 (qascore), opt-in: --kind K -> tools/lab/qc/video_profiles.py: checks that cannot apply to the kind (FLOOR_* on a 2D
                         board, RT_AUDIO / audio checks on a silent prototype, ...) become class N/A with their reason.
Score: tools/lab/qc/video_score.py (--kind too).
"""
import argparse
import collections
import json
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
TOOLS = os.path.dirname(LAB)
REPO = os.path.dirname(TOOLS)
TEMPLATE = os.path.join(REPO, 'template')
sys.path[:0] = [HERE, LAB]
import motion_checks as MC  # noqa: E402
import video_checks as VC  # noqa: E402
from limits import LIMITS  # noqa: E402

TSX = os.environ.get('E2A_TSX', 'npx')   # motion-dump-v4 imports JSON rigs: needs tsx (node --strip-types refuses them)

# how an existing tool's FAIL is classed: contracts / geometry = ERROR; style tolerances = HEURISTIC
BASE_HEURISTIC = {'PASS_ORIENTATION', 'PASS_LOWER_BODY', 'SHOT_ORIENTATION'}
MC_PLAY_CHECKS = {'POS_JUMP', 'SPEED', 'ACCEL', 'BODY_YAW_RATE', 'FACING_TRAVEL', 'BODY_INTERPENETRATION', 'TRUNK_INTERPENETRATION',
                  'FOOT_SKATE_PROXY', 'FOOT_SKATE', 'FOOT_SLIDE_GEOM', 'BALL_PALM_GAP', 'DRIBBLE_DETACHED', 'PELVIS_DRIFT', 'PELVIS_JUMP',
                  'JERK'}   # motion_checks.py checks: PLAY time (source 'qc2' is shared with the video checks)
RENDER_TECH = {'format': 'HEURISTIC', 'black': 'ERROR', 'audio': 'ERROR', 'missing_tex': 'ERROR', 'bounce_sfx': 'ERROR'}


def resolve_play(p):
    if os.path.exists(p):
        return os.path.abspath(p)
    q = os.path.join(TEMPLATE, 'tactical', 'plays', f'{p}.json')
    if os.path.exists(q):
        return q
    raise SystemExit(f'play not found: {p}')


def dump_play(play_path, out, hz=60):
    subprocess.run(['node', '--experimental-strip-types', 'scripts/dump-play-frames.mts', play_path, out, str(hz)],
                   cwd=TEMPLATE, check=True, capture_output=True)
    return out


def dump_skeleton(play_path, out, hz=30):
    cmd = [TSX, 'tsx', 'scripts/lab-qc-motion-dump.mts', play_path, out, str(hz)] if TSX == 'npx' else [TSX, 'scripts/lab-qc-motion-dump.mts', play_path, out, str(hz)]
    p = subprocess.run(cmd, cwd=TEMPLATE, capture_output=True, text=True)
    if p.returncode != 0:
        return None, (p.stderr or p.stdout)[-400:]
    return out, None


def X(cls, check, source, note, t0=0, t1=0, player=None, value=None, limit=None):
    return {'cls': cls, 'check': check, 'player': player, 't0': t0, 't1': t1, 'value': value, 'limit': limit, 'note': note, 'source': source}


def existing_ball(play_path, dump_path):
    """tools/e2a_ball_control.py (base) + tools/lab/e2a_ball_rules_ext.py (Lab A2)"""
    import e2a_ball_rules_ext as ext
    res, ran = [], []
    with tempfile.TemporaryDirectory() as td:
        j = os.path.join(td, 'r.json')
        p = subprocess.run([sys.executable, '-I', os.path.join(TOOLS, 'e2a_ball_control.py'), '--play', play_path, '--dump', dump_path,
                            '--out', os.path.join(td, 'r.md'), '--json', j], capture_output=True, text=True)
        if os.path.exists(j):
            rows = json.load(open(j))
            ran.append(f'e2a_ball_control.py: {sum(r["ok"] for r in rows)}/{len(rows)} PASS')
            for r in rows:
                if not r['ok']:
                    k = r['check'].split(':')[0].split(' ')[0]
                    res.append(X('HEURISTIC' if k in BASE_HEURISTIC else 'ERROR', k, 'e2a_ball_control.py', f'{r["check"]}: {json.dumps(r["value"])[:300]}'))
        else:
            res.append(X('HUMAN', 'BALL_CONTROL_RUN', 'e2a_ball_control.py', f'validator did not run: {p.stderr[-300:]}'))
    rows = ext.run(json.load(open(play_path)), json.load(open(dump_path)))
    cov = [r for r in rows if r['ok'] is not None]
    ran.append(f'e2a_ball_rules_ext.py: {sum(r["ok"] for r in cov)}/{len(cov)} PASS ({len(rows) - len(cov)} NOT_COVERED rows)')
    for r in rows:
        if r['ok'] is False:
            res.append(X('HEURISTIC' if r['check'] in BASE_HEURISTIC else 'ERROR', r['check'], 'e2a_ball_rules_ext.py', json.dumps(r['value'])[:300]))
    return res, ran


def existing_motion(mdump_path):
    """tools/motion/motion_validate.py on the solved skeleton: its thresholds are declared provisional -> HEURISTIC."""
    with tempfile.TemporaryDirectory() as td:
        o = os.path.join(td, 'mv.json')
        p = subprocess.run([sys.executable, '-I', os.path.join(TOOLS, 'motion', 'motion_validate.py'), '--dump', mdump_path, '--out', o],
                           capture_output=True, text=True)
        if not os.path.exists(o):
            return [X('HUMAN', 'MOTION_VALIDATE_RUN', 'motion_validate.py', f'did not run: {p.stderr[-300:]}')], []
        rep = json.load(open(o))
    res = [X('HEURISTIC', 'MV_' + d['kind'].upper(), 'motion_validate.py', d.get('note', ''), d['t_engine'], d['t_engine'], d['player'], d['value'])
           for d in rep['defects']]
    return res, [f'motion_validate.py: {rep["n_defects"]} defects {rep["summary"]}']


def existing_render_tech(mp4, td):
    j = os.path.join(td, 'rt.json')
    subprocess.run([sys.executable, '-I', os.path.join(TEMPLATE, 'scripts', 'qc-render-tech.py'), mp4, '--json', j], capture_output=True, text=True)
    if not os.path.exists(j):
        return [X('HUMAN', 'RENDER_TECH_RUN', 'qc-render-tech.py', 'did not run')], []
    R = json.load(open(j))
    res = []
    for k, v in R.items():
        if isinstance(v, dict) and 'ok' in v and not v['ok']:
            note = str(v['value'])
            if k == 'format':
                note += ' (qc-render-tech hard-codes a 32-40.5 s duration window: check the brief\'s own range; qc2 DURATION decides)'
            res.append(X(RENDER_TECH.get(k, 'HEURISTIC'), 'RT_' + k.upper(), 'qc-render-tech.py', note))
    return res, [f'qc-render-tech.py: ' + ', '.join(f'{k} {"PASS" if v["ok"] else "FAIL"}' for k, v in R.items() if isinstance(v, dict) and 'ok' in v)]


# ------------------------------------------------------------------ integration wave adapters (Wave A Lab tools)
BALL_ERROR_BASIS = {'provable', 'bound', 'feet'}


def existing_ball_state(play_path, dump_path, feet_path=None):
    """tools/lab/ball/ball_state.py (+ fiba_travel.py inside it). FAIL with a provable / bound / feet basis = ERROR;
    FAIL from the heuristic step model, and every WARN = HEURISTIC (the tool itself says 'never call it proof')."""
    sys.path.insert(0, os.path.join(LAB, 'ball'))
    import ball_state as BS
    play, dump = json.load(open(play_path)), json.load(open(dump_path))
    feet = json.load(open(feet_path)) if feet_path else None
    r = BS.run(play, dump, feet)
    res = []
    for e in r['errors']:
        cls = 'ERROR' if e['level'] == 'FAIL' and e['basis'] in BALL_ERROR_BASIS else 'HEURISTIC'
        res.append(X(cls, 'BALL_' + e['code'], 'ball_state.py', f"{e['level']} basis={e['basis']}: {e['info']}"[:300], e['t'], e['t'], e.get('who')))
    tr = r['travel_segments']
    ran = [f"ball_state.py: {sum(r['state_frames'].values())} frames, FAIL {r['fail'] or '-'} WARN {r['warn'] or '-'}; "
           f"fiba_travel.py: {len(tr)} held-ball segments ({'V3.3 feet' if feet else 'centre-of-mass bound + heuristic'})"]
    return res, ran


def existing_overlay_keys(props):
    """tools/lab/qc/overlay_key_audit.py on a props dict. A high-severity hand-over (ring into a plain route: the verified
    THE LAST MAN pattern, reproduced with renders) = ERROR unless episode.stableOverlays; 'unknown' hand-overs = HEURISTIC."""
    import overlay_key_audit as KA
    ep = props.get('episode', props)
    stable = bool(ep.get('stableOverlays'))
    if not ep.get('shots'):
        return [], ['overlay_key_audit.py: no shots in props (skipped)']
    hz, unres = KA.audit(ep, 30.0, ('ring', 'marker', 'lockRing'), 4)
    res = []
    for h in hz:
        if not h['watched'] or stable:
            continue
        cls = 'ERROR' if h['severity'] == 'high' else 'HEURISTIC'
        res.append(X(cls, 'OVERLAY_KEY_REUSE', 'overlay_key_audit.py',
                     f"shot {h['shot']} slot {h['slot']}: {h['new']} reuses {h['reuses']} (lag {h['lag']} frames, severity {h['severity']}); "
                     "fix: episode.stableOverlays = true", h['t'], h['t'], h['new'].split(' ')[-1] if ' ' in h['new'] else None))
    if unres:
        res.append(X('HUMAN', 'OVERLAY_KEY_UNRESOLVED', 'overlay_key_audit.py', f'{unres} shots with narration-anchored overlay times were not audited'))
    return res, [f"overlay_key_audit.py: {len(hz)} slot hand-overs, {sum(h['watched'] for h in hz)} on rings/markers, stableOverlays={stable}"]


def existing_overlay_flicker(mp4, track, player='ALL', frames_iter=None, fps=30.0):
    """tools/lab/qc/overlay_flicker.py track: blinks / dropouts inside steady spans (scripted alpha ~1, on screen) are
    MEASURED missing marker frames = ERROR; weak spans (never reaches drawn-ring coverage: occluded or never drawn) = HEURISTIC."""
    import overlay_flicker as OF
    rep = OF.run_track(mp4, track, player, frames_iter=frames_iter, fps=fps)
    res = []
    for m, an in rep['markers'].items():
        for b in an['blinks']:
            res.append(X('ERROR', 'OVERLAY_BLINK', 'overlay_flicker.py', f"{m}: marker missing {b['len']} frame(s) from f{b['start']} (shot {b.get('shot')})",
                         b['t'], round(b['t'] + b['len'] / fps, 3), m.split('#')[0]))
        for d in an['dropouts']:
            res.append(X('ERROR', 'OVERLAY_DROPOUT', 'overlay_flicker.py', f"{m}: marker gone {d['len']} frames from f{d['start']} (shot {d.get('shot')})",
                         d['t'], round(d['t'] + d['len'] / fps, 3), m.split('#')[0]))
        for w in an['weak_spans']:
            res.append(X('HEURISTIC', 'OVERLAY_WEAK', 'overlay_flicker.py', f"{m}: steady span of {w['len']} frames never reaches ring coverage (p90 {w['p90']})",
                         w['t'], w['t'], m.split('#')[0]))
    ran = ['overlay_flicker.py track: ' + ', '.join(f"{m} missing {an['missing_frames']}/{an['steady_frames']}" for m, an in rep['markers'].items())]
    return res, ran


def existing_floor_flicker(mp4, spans_path, td):
    """template/scripts/qc-floor-flicker.py (the production gate '0 blinks'). Bad frames (dark / tiled) = ERROR; blinks in a
    declared frozen span = ERROR (only graphics can change there); dips = HEURISTIC. Without --floor-spans only bad frames
    and gold jitter are measured (frozen spans unknown)."""
    if spans_path:
        sp = spans_path
    else:
        info = VC.probe(mp4)
        sp = os.path.join(td, 'spans.json')
        json.dump({'fps': info['fps'], 'frozen': [], 'shots': [['all', 0, info['duration']]], 'cuts': []}, open(sp, 'w'))
    o = os.path.join(td, 'ff.json')
    p = subprocess.run([sys.executable, '-I', os.path.join(TEMPLATE, 'scripts', 'qc-floor-flicker.py'), '--spans', sp, '--out', o, f'v={mp4}'],
                       capture_output=True, text=True)
    if not os.path.exists(o):
        return [X('HUMAN', 'FLOOR_FLICKER_RUN', 'qc-floor-flicker.py', f'did not run: {p.stderr[-300:]}')], []
    r = json.load(open(o))['v']
    fps = json.load(open(sp)).get('fps', 30)
    res = []
    if r['bad_frames']:
        # bad_list is capped at 50 frames: the end comes from bad_last (all frames; older gate reports fall back to the list)
        first, last = r.get('bad_first', r['bad_list'][0]), r.get('bad_last', r['bad_list'][-1])
        res.append(X('ERROR', 'FLOOR_BAD_FRAMES', 'qc-floor-flicker.py', f"{r['bad_frames']} dark/tiled frames: {r['bad_list'][:12]}",
                     round(first / fps, 3), round(last / fps, 3), value=r['bad_frames'], limit=0))
    for f in r['frozen']:
        if f['blinks']:
            res.append(X('ERROR', 'FLOOR_BLINK', 'qc-floor-flicker.py', f"frozen span {f['span']}: {f['blinks']} one-frame blinks at {f['blink_frames'][:10]}",
                         f['span'][0], f['span'][1], value=f['blinks'], limit=0))
        for d in f['dips']:
            res.append(X('HEURISTIC', 'FLOOR_DIP', 'qc-floor-flicker.py', f"{d['series']} dip depth {d['depth']} over {d['frames']} frames", d['t'], d['t']))
    return res, [f"qc-floor-flicker.py: {r['frames']} frames, bad {r['bad_frames']}, frozen spans {len(r['frozen'])}, blinks {sum(f['blinks'] for f in r['frozen'])}"]


AUDIO_CLS = {'ERROR': 'ERROR', 'WARN': 'HEURISTIC', 'HUMAN': 'HUMAN'}


def existing_audio_qc2(voice, music, sfx=None, mix=None, words=None):
    """tools/lab/audio/audio_qc2.py analyze on stems. Its ERROR = ERROR, WARN = HEURISTIC, HUMAN = HUMAN (PASS/INFO dropped)."""
    sys.path.insert(0, os.path.join(LAB, 'audio'))
    import audio_qc2 as AQ
    rep = AQ.analyze(AQ.load(voice), AQ.load(music), AQ.load(sfx) if sfx else None, mix, AQ.load_words(words) if words else None)
    res = [X(AUDIO_CLS[c['severity']], 'AUDIO_' + c['id'], 'audio_qc2.py', c['msg'][:300]) for c in rep['checks'] if c['severity'] in AUDIO_CLS]
    return res, [f"audio_qc2.py analyze: overall {rep['overall']}, {len(rep['checks'])} checks, {rep['speech_frames']} speech frames"]


DETECT_CLS = {'FAIL': 'ERROR', 'WARN': 'HEURISTIC'}


def existing_audio_detectors(voice=None, music=None, mix=None, words=None, video_s=None, rng=None):
    """tools/lab/audio/audio_detectors.py (Lab S2 audio2). AUTO FAIL = ERROR, AUTO WARN = HEURISTIC,
    HUMAN-LISTEN-PENDING = HUMAN (PASS dropped). Classes of the existing checks are unchanged."""
    sys.path.insert(0, os.path.join(LAB, 'audio'))
    import audio_detectors as AD
    import audio_qc2 as AQ
    ld = lambda p, ch=1: AQ.load(p, AD.SR, ch) if p else None
    R = AD.run_all(ld(voice), ld(music), ld(mix, 2), AQ.load_words(words) if words else None, video_s, rng)
    res = []
    for f in R:
        if f['cls'] == AD.HUMAN:
            res.append(X('HUMAN', 'AUDIO_DET_' + f['id'], 'audio_detectors.py', f['msg'][:300]))
        elif f['verdict'] in DETECT_CLS:
            res.append(X(DETECT_CLS[f['verdict']], 'AUDIO_DET_' + f['id'], 'audio_detectors.py', f['msg'][:300]))
    return res, [f"audio_detectors.py: {AD.summary(R)}"]


def human_items(has_mp4, has_audio):
    out = [X('HUMAN', 'COACH_REVIEW', 'qc2', 'a coach confirms the tactic, the read and the defensive coverage (validators prove geometry, not basketball sense)'),
           X('HUMAN', 'MOTION_LOOK', 'qc2', 'watch every HEURISTIC motion span at phone size: does the body read natural?')]
    if has_mp4:
        out.append(X('HUMAN', 'VISUAL_PASS', 'qc2', 'watch the whole MP4 once at phone size: titles readable, nothing cut, every HEURISTIC video span confirmed'))
    if has_audio:
        out += [X('HUMAN', 'LISTEN', 'qc2', 'listen to the master (headphones + phone speaker): no ball-bounce sound anywhere (owner rule 2), voice clear over music'),
                X('HUMAN', 'REAL_STT_END', 'qc2', 'real STT (Scribe on the uploaded master) of the last 10 s matches the script (CLAUDE.md rule 8); not run here (paid)')]
    return out


def to_md(rep):
    c = rep['counts']
    L = [f'# QC V2 report: {rep["subject"]}', '', f'Generated {rep["generated"]} by `tools/lab/qc/qc2.py` (Innovation Lab, branch lab/qc).', '',
         f'**ERROR {c.get("ERROR", 0)} · HEURISTIC {c.get("HEURISTIC", 0)} · HUMAN {c.get("HUMAN", 0)}** -> verdict **{rep["verdict"]}**', '',
         'ERROR = provable (physical bound, measured geometry, numeric owner rule, contract). HEURISTIC = alert from an engineering',
         'tolerance or image heuristic: a person decides. HUMAN = needs a person. Nothing is suppressed.',
         'Time base: motion / ball findings are in PLAY time (seconds of the play file); video / audio findings in VIDEO time.',
         '', '## Inputs', '']
    L += [f'- {k}: `{v}`' for k, v in rep['inputs'].items() if v]
    L += ['', '## Tools that ran', ''] + [f'- {x}' for x in rep['ran']]
    if rep.get('measures'):
        L += ['', '## Measures', ''] + [f'- {k}: {v}' for k, v in rep['measures'].items()]
    L += ['', '## Summary by check', '', '| class | check | source | n |', '|---|---|---|---|']
    for (cls, chk, src), n in sorted(collections.Counter((f['cls'], f['check'], f['source']) for f in rep['findings']).items()):
        L.append(f'| {cls} | {chk} | {src} | {n} |')
    for cls in ('ERROR', 'HEURISTIC', 'HUMAN', 'N/A'):
        rows = [f for f in rep['findings'] if f['cls'] == cls]
        if cls == 'N/A' and not rows:
            continue
        L += ['', f'## {cls} ({len(rows)})', '']
        if not rows:
            L.append('none')
            continue
        L += ['| t0-t1 (s) | check | player | value | limit | note | source |', '|---|---|---|---|---|---|---|']
        for f in rows[:250]:
            L.append(f'| {f["t0"]}-{f["t1"]} | {f["check"]} | {f["player"] or ""} | {f["value"] if f["value"] is not None else ""} | {f["limit"] if f["limit"] is not None else ""} | {str(f["note"]).replace("|", "/")} | {f["source"]} |')
        if len(rows) > 250:
            L.append(f'| ... | {len(rows) - 250} more in the JSON | | | | | |')
    L += ['', '## Limits used (tools/lab/qc/limits.py, sources cited there)', '', '```', json.dumps(rep['limits'], indent=0)[:3000], '```']
    return '\n'.join(L) + '\n'


def run(a):
    os.makedirs(a.out, exist_ok=True)
    findings, ran, measures = [], [], {}
    eng = subprocess.run(['git', 'log', '-1', '--format=%h %ad', '--date=short', '--', 'template/src/t3d', 'template/src/tactical'],
                         cwd=REPO, capture_output=True, text=True).stdout.strip()
    inputs = {'play': None, 'mp4': a.mp4, 'props': a.props, 'voice': a.voice, 'mix': a.mix, 'music': a.music, 'sfx': a.sfx,
              'words': a.words, 'feet': a.feet, 'ring_track': a.ring_track, 'floor_spans': a.floor_spans,
              'engine (motion is measured with THIS checkout\'s sampler + V3.3 solver)': eng}
    td = tempfile.mkdtemp(prefix='qc2_')
    if a.play:
        play = resolve_play(a.play)
        inputs['play'] = os.path.relpath(play, REPO) if play.startswith(REPO) else play
        dump = a.dump or dump_play(play, os.path.join(td, 'dump60.json'))
        D = json.load(open(dump))
        r, rr = existing_ball(play, dump)
        findings += r
        ran += rr
        r, rr = existing_ball_state(play, dump, a.feet)
        findings += r
        ran += rr
        S = MC.series(D)
        findings += MC.kinematics(D, S) + MC.bodies(D)
        ran.append(f'qc2 motion (root): {len(D["frames"])} frames at {D["fps"]} Hz, {len(S)} players')
        measures['max_speed'] = {p: round(float(s['speed'].max()), 2) for p, s in S.items()}
        measures['max_accel_0.1s'] = {p: round(float(s['amag'].max()), 1) for p, s in S.items()}
        md = a.mdump
        if not md and not a.no_skeleton:
            md, err = dump_skeleton(play, os.path.join(td, 'mdump30.json'))
            if err:
                findings.append(X('HUMAN', 'SKELETON_DUMP', 'lab-qc-motion-dump.mts', f'solve failed, feet not checked: {err}'))
        if md:
            M = json.load(open(md))
            findings += MC.feet(M, json.load(open(play)))
            r, rr = existing_motion(md)
            findings += r
            ran += rr + [f'qc2 skeleton (feet, pelvis, trunks, palms): {M["hz"]} Hz V3.3 solve']
        else:
            findings.append(X('HUMAN', 'FOOT_SKATE', 'qc2', 'skeleton not solved (--no-skeleton): only the root FOOT_SKATE_PROXY ran'))
    if a.mp4:
        info = VC.probe(a.mp4)
        measures['video'] = info
        G = VC.frames(a.mp4)
        fps = info['fps']
        planned = [tuple(x) for x in (a.planned_freeze or [])]
        findings += VC.black(G, fps) + VC.frozen(G, fps, planned) + VC.repeats(G, fps)
        findings += VC.duration(info, a.target_duration, a.tolerance, a.duration_range)
        RGB = VC.frames(a.mp4, 90, 160, 'rgb24')
        findings += VC.render_artifacts(RGB, fps)
        ran.append(f'qc2 video: {len(G)} frames at {fps:.2f} fps ({GWH()}), black/frozen/repeat/duration/artifacts')
        r, rr = existing_render_tech(a.mp4, td)
        findings += r
        ran += rr
        r, rr = existing_floor_flicker(a.mp4, a.floor_spans, td)
        findings += r
        ran += rr
        if a.ring_track:
            r, rr = existing_overlay_flicker(a.mp4, a.ring_track, a.ring_player, fps=fps)
            findings += r
            ran += rr
        if info['audio']:
            r, lo = VC.loudness(a.mp4)
            findings += r + VC.audio_end(a.mp4)
            measures['loudness_mp4'] = lo
    if a.props:
        P = json.load(open(a.props))
        findings += VC.safe_area(P.get('episode', P) if isinstance(P, dict) else P)
        ran.append('qc2 SAFE_AREA on props text boxes (estimated boxes, HEURISTIC)')
        if isinstance(P, dict):
            r, rr = existing_overlay_keys(P)
            findings += r
            ran += rr
    if a.mix:
        r, lo = VC.loudness(a.mix)
        findings += r
        measures['loudness_mix'] = lo
    if a.voice and a.music:
        r, rr = existing_audio_qc2(a.voice, a.music, a.sfx, a.mix, a.words)
        findings += r
        ran += rr
    if (a.voice or a.mix) and getattr(a, 'audio_detect', False):
        vs = VC.probe(a.mp4)['duration'] if a.mp4 else None
        r, rr = existing_audio_detectors(a.voice, a.music, a.mix, a.words, vs, getattr(a, 'duration_range', None))
        findings += r
        ran += rr
    if a.voice:
        dur = VC.probe(a.mp4)['duration'] if a.mp4 else None
        findings += VC.voice(a.voice, dur)
        ran.append('qc2 voice stem: tail / silences / hard cuts')
    if a.play and a.bb:
        import bb_checks as BB
        pl = json.load(open(resolve_play(a.play)))
        D30 = json.load(open(a.dump)) if a.dump else json.load(open(dump_play(resolve_play(a.play), os.path.join(td, 'dump30.json'), 30)))
        W = None
        if a.narration_words:
            w = json.load(open(a.narration_words))
            W = w['words'] if isinstance(w, dict) else w
        mp = BB.time_mapper(json.load(open(a.edit_map)), a.map_play) if a.edit_map else None
        r, info = BB.run_all(pl, D30, W, mp)
        findings += r
        ran.append(f"bb_checks.py: {len(r)} findings, screens inferred {len(info['screens_inferred'])}, roles checked {info['formation_roles_checked']}")
    if a.mp4 and a.visual_qa:
        import visual_qa as VQ
        r, m = VQ.run(a.mp4, a.clean, a.srt)
        findings += [f for f in r if f['check'] not in ('BLACK_FRAMES', 'FROZEN_FRAMES')]   # qc2 video already reports these
        measures['visual_qa'] = {k: v for k, v in m.items() if k != 'blink_spans'}
        ran.append(f'visual_qa.py: {len(r)} findings, cuts {m["cuts_measured"][:12]}')
    if a.audio_hook:
        import audio_hook as AH
        r, m = AH.run({'voice': a.voice, 'music': a.music, 'sfx': a.sfx, 'mix': a.mix, 'mp4': a.mp4, 'words': a.words})
        extra = [f for f in r if f['source'] not in ('audio_qc2.py', 'qc2', 'audio_hook.py')]
        findings += extra                       # audio_qc2 / loudness already ran above: only NEW detectors are added
        ran.append(f"audio_hook.py: {', '.join(m['ran'])}; {len(extra)} findings from added detectors")
    prof = None
    if getattr(a, 'kind', None):     # wave 4 qascore, opt-in: checks that cannot apply to this kind of video -> class N/A
        import video_profiles as VP
        prof = VP.profile(a.kind, VC.probe(a.mp4)['audio'] if a.mp4 else None)
        keep, na = VP.split_na(findings, prof)
        findings = keep + [dict(f, cls='N/A', note=f"{f['note']} [N/A for kind {a.kind}: {f['na_reason']}]") for f in na]
        ran.append(f"video_profiles.py kind {a.kind}: {len(na)} findings N/A ({', '.join(sorted({f['check'] for f in na})) or 'none'})")
    if getattr(a, 'spans_json', None):   # wave 6 qaspan, opt-in: declared kind / designed spans (video time) + shown play window
        import spans as SP
        sp = SP.load(a.spans_json)
        play_t = {'ball_state.py', 'e2a_ball_control.py', 'e2a_ball_rules_ext.py', 'qc2 motion', 'bb_checks.py', 'motion_validate.py'}
        is_play = lambda f: f.get('source') in play_t or f['check'] in MC_PLAY_CHECKS
        if a.mp4 and (sp['kind_spans'] or sp['designed']):
            vid = [f for f in findings if not is_play(f) and f['cls'] in ('ERROR', 'HEURISTIC')]
            rest = [f for f in findings if is_play(f) or f['cls'] not in ('ERROR', 'HEURISTIC')]
            ff = SP.floor_bad_frames(a.mp4) if any(f['check'] == 'FLOOR_BAD_FRAMES' for f in vid) else None
            keep, na = SP.classify_video(vid, sp, VC.probe(a.mp4)['fps'], ff)
            findings = rest + keep + [dict(f, cls='N/A', note=f"{f['note']} [N/A: {f['na_reason']}]") for f in na]
            ran.append(f"spans.py: {len(na)} video findings inside declared kind / designed spans -> N/A")
        W = sp['play_windows'].get(a.map_play or '*') or (next(iter(sp['play_windows'].values())) if len(sp['play_windows']) == 1 else None)
        if a.play and W:
            pf = [f for f in findings if is_play(f) and f['cls'] in ('ERROR', 'HEURISTIC')]
            keep, out = SP.restrict_play(pf, W)
            findings = [f for f in findings if not (is_play(f) and f['cls'] in ('ERROR', 'HEURISTIC'))] + keep + [dict(f, cls='N/A', note=f"{f['note']} [N/A: outside the play stretch the video shows]") for f in out]
            ran.append(f"spans.py: play window {SP.shown_seconds(W):.2f} s shown; {len(out)} play findings outside it -> N/A")
    silent = prof is not None and prof['audio'] is False
    findings += human_items(bool(a.mp4), bool(a.mp4 or a.mix or a.voice) and not silent)
    order = {'ERROR': 0, 'HEURISTIC': 1, 'HUMAN': 2, 'N/A': 3}
    findings.sort(key=lambda f: (order[f['cls']], f['check'], f['t0'] or 0))
    counts = dict(collections.Counter(f['cls'] for f in findings))
    rep = {'subject': a.name or os.path.basename(a.play or a.mp4 or 'qc'), 'generated': time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()),
           'verdict': 'FAIL' if counts.get('ERROR') else 'REVIEW (no ERROR; heuristics + human items open)',
           'counts': counts, 'inputs': inputs, 'ran': ran, 'measures': measures, 'findings': findings, 'limits': LIMITS}
    json.dump(rep, open(os.path.join(a.out, 'qc2.json'), 'w'), indent=1, default=float)
    open(os.path.join(a.out, 'qc2.md'), 'w').write(to_md(rep))
    return rep


def GWH():
    return f'{VC.GW}x{VC.GH} grey + 90x160 RGB'


def parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--play', help='play id (template/tactical/plays/<id>.json) or a play JSON path')
    ap.add_argument('--mp4'); ap.add_argument('--props'); ap.add_argument('--voice'); ap.add_argument('--mix')
    ap.add_argument('--dump'); ap.add_argument('--mdump'); ap.add_argument('--no-skeleton', action='store_true')
    ap.add_argument('--target-duration', type=float); ap.add_argument('--tolerance', type=float, default=0.5)
    ap.add_argument('--duration-range', type=float, nargs=2)
    ap.add_argument('--planned-freeze', type=float, nargs=2, action='append')
    ap.add_argument('--feet', help='V3.3 solved feet (tools/lab/ball/dump_feet33.mts) for ball_state / fiba_travel')
    ap.add_argument('--music'); ap.add_argument('--sfx'); ap.add_argument('--words', help='words JSON for audio_qc2')
    ap.add_argument('--ring-track', help='expected ring track (template/scripts/lab/overlay-ring-track.mts) for overlay_flicker')
    ap.add_argument('--ring-player', default='ALL')
    ap.add_argument('--audio-detect', action='store_true',
                    help='also run tools/lab/audio/audio_detectors.py (cut narration, abrupt end, silences, clipping, distortion, '
                         'music loud, level jumps, A/V desync vs --words, WPM, duration) on --voice/--music/--mix')
    ap.add_argument('--floor-spans', help='spans.json for qc-floor-flicker (frozen spans, shots, cuts)')
    ap.add_argument('--bb', action='store_true', help='S2: run bb_checks.py on --play')
    ap.add_argument('--narration-words'); ap.add_argument('--edit-map'); ap.add_argument('--map-play')
    ap.add_argument('--visual-qa', action='store_true', help='S2: run visual_qa.py on --mp4')
    ap.add_argument('--clean'); ap.add_argument('--srt')
    ap.add_argument('--audio-hook', action='store_true', help='S2: run audio_hook.py (new audio detectors)')
    ap.add_argument('--kind', choices=['3d_reel_with_audio', 'silent_3d_prototype', 'silent_2d_prototype', 'real_footage', 'narrated_2d_with_audio'],
                    help='wave 4: video-kind profile (tools/lab/qc/video_profiles.py); non-applicable checks become class N/A '
                         '(kept in the report, not ERROR). Omit = unchanged behaviour')
    ap.add_argument('--spans-json', help='wave 6: declared kind / designed spans and play window (tools/lab/qc/spans.py); '
                                         'findings inside them become class N/A. Omit = unchanged behaviour')
    ap.add_argument('--name'); ap.add_argument('--out', required=True)
    return ap


if __name__ == '__main__':
    a = parser().parse_args()
    if not (a.play or a.mp4 or a.props or a.voice or a.mix):
        raise SystemExit('give at least --play or --mp4')
    rep = run(a)
    print(json.dumps({'verdict': rep['verdict'], 'counts': rep['counts'], 'out': a.out}))
    sys.exit(1 if rep['counts'].get('ERROR') else 0)
