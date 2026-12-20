#!/usr/bin/env python3
"""E2A Automated Video Factory (Innovation Lab, Project 08): spec -> gates in order -> candidate + report.

It ORCHESTRATES the existing pipeline tools (CLAUDE.md section 5); it does not re-implement them:
  spec            tools/lab/factory/spec.py + production.schema.json
  script          word budget vs duration, hook; tools/pcd.py check --stage script (when the spec names a PCD sheet)
  narrator        tools/narrator.py params + check (Nathaniel standard). Audio OFF in the Lab: never generates
  play_validation per play: template/scripts/dump-play-frames.mts (60 Hz) -> tools/lab/run_ball_suite.py results()
                  (tools/e2a_ball_control.py + tools/lab/e2a_ball_rules_ext.py) -> tools/lab/ball/ball_state.py (V2 state
                  machine) -> tools/lab/qc/qc2.py motion part (root kinematics + V3.3 skeleton) [-> scripts/test-play.mts]
  camera          tools/lab/camera/smart_camera.py solve (verifier: % frames with a required subject out of the 9:16 safe area)
  props           tools/lab/gen_brand3d_props.py (LabBrand3D, brand identity) or VILab3D props (E2A identity + Visual
                  Intelligence layers, template/src/lab/vi/)
  overlay_audit   tools/lab/qc/overlay_key_audit.py (+ opt-in episode.stableOverlays auto-fix and re-audit)
  render          npx remotion render under /tmp/lab/render.lock (flock), concurrency <= 2, candidate <= 9 s, muted
  post_qc         tools/lab/qc/qc2.py --mp4 (+ qc-render-tech.py inside) + scripts/qc-floor-flicker.py
  package         caption DRAFT, cover (scripts/make-cover.py for E2A; clean frame for a lab brand), SRT PLACEHOLDER,
                  contact sheet
A FAIL stops the run; later gates are NOT_RUN. The report (JSON + Markdown) is written in every case.

  python3 -I tools/lab/factory/run_production.py SPEC.json --out DIR [--until GATE] [--skip-render]
Exit code: 0 all gates PASS/WARN, 1 a gate FAILED, 2 invalid spec.
"""
import argparse
import fcntl
import json
import os
import re
import subprocess
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
TOOLS = os.path.dirname(LAB)
REPO = os.path.dirname(TOOLS)
TEMPLATE = os.path.join(REPO, 'template')
sys.path[:0] = [HERE, LAB, os.path.join(LAB, 'ball'), os.path.join(LAB, 'camera')]
from spec import SpecError, load_spec  # noqa: E402

CHROME = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'
LOCK = '/tmp/lab/render.lock'
WORDS_PER_S = (2.0, 3.3)   # narration pace window used for the word budget (E2A reels ~2.5 words/s; heuristic)
AUDIO_OFF_EXPECTED = {'RT_AUDIO'}   # a muted candidate has no audio stream: expected in the Lab, never a pass
BALL_SOURCES = {'e2a_ball_control.py', 'e2a_ball_rules_ext.py'}  # already run by the run_ball_suite step

GATE_ORDER = ['spec', 'script', 'narrator', 'play_validation', 'camera', 'props', 'overlay_audit', 'render', 'post_qc', 'package']
RENDER_GATES = {'render', 'post_qc'}

REUSED = {
    'spec': [], 'script': ['tools/pcd.py'], 'narrator': ['tools/narrator.py', 'config/e2a-narrator-default.json'],
    'play_validation': ['template/scripts/dump-play-frames.mts', 'tools/lab/run_ball_suite.py', 'tools/e2a_ball_control.py',
                        'tools/lab/e2a_ball_rules_ext.py', 'tools/lab/ball/ball_state.py', 'tools/lab/qc/qc2.py',
                        'template/scripts/lab-qc-motion-dump.mts', 'tools/motion/motion_validate.py'],
    'camera': ['tools/lab/camera/smart_camera.py', 'template/scripts/tactical_framing.py'],
    'props': {'brand3d': ['tools/lab/gen_brand3d_props.py', 'template/src/lab/whitelabel3d.tsx (LabBrand3D)'],
              'vi3d': ['template/src/lab/vi/VILab3D.tsx', 'template/src/lab/vi/analytics.ts', 'template/src/lab/vi/VI3D.tsx']},
    'overlay_audit': ['tools/lab/qc/overlay_key_audit.py', 'template/src/lab/stable/StableOverlays3D.tsx'],
    'render': ['Remotion 4 + three.js engine (template/src/t3d/Scene, v33 athletes)'],
    'post_qc': ['tools/lab/qc/qc2.py', 'template/scripts/qc-render-tech.py', 'template/scripts/qc-floor-flicker.py'],
    'package': ['template/scripts/make-cover.py'],
}

# steps of CLAUDE.md section 5 that the factory does NOT do (Lab: audio off, no connectors, no paid generation)
MANUAL_ALWAYS = [
    'Repeat check against the published PLAYBOOK (YouTube library sheet) and 11-video-index.md (needs the Sheets connector / a person)',
    'Coach review of the tactic and the read (validators prove geometry, not basketball sense)',
    'Voice: ONE Nathaniel take with owner-approved credits (params are prepared in narrator/params.json), then Scribe words',
    'Audio: voice-dynamics --mix-lufs -14, music bed, sound design events (rule 12), e2a_audio_gate.py, human listening',
    'Subtitles synced to the real voice (minimal white standard) and the real SRT from the word timings (scripts/make-srt.py)',
    'Full-length edit (episode generator _gen-<id>.py anchored to phrases): the candidate is one shot of <= 9 s',
    'Trial variant (scripts/trial-variant.sh) reusing the same voice take; real STT of the master\'s last 10 s',
    'Publishing / scheduling: only on an explicit owner order (never automated)',
]


def now():
    return time.monotonic()


def rel(p):
    return os.path.relpath(p, REPO) if p and str(p).startswith(REPO) else p


def run(cmd, cwd=REPO, timeout=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)


def G(status, details=None, artifacts=None, errors=None, waived=None, manual=None, expected=None, info=None):
    return {'status': status, 'details': details or [], 'artifacts': artifacts or {}, 'errors': errors or [], 'waived': waived or [],
            'manual': manual or [], 'expected': expected or [], 'info': info or {}}


def E(source, check, note, play=None, player=None, t0=None, t1=None):
    return {'source': source, 'check': check, 'play': play, 'player': player, 't0': t0, 't1': t1, 'note': str(note)[:300]}


def apply_waivers(errors, waivers):
    """-> (blocking, waived). A waiver matches check (exact or prefix '*'), and player / play when given."""
    def match(e, w):
        c = w['check']
        ok = e['check'] == c or (c.endswith('*') and e['check'].startswith(c[:-1]))
        ok &= not w.get('player') or w['player'] == e.get('player')
        ok &= not w.get('play') or w['play'] == e.get('play')
        return ok
    blocking, waived = [], []
    for e in errors:
        w = next((w for w in waivers if match(e, w)), None)
        (waived if w else blocking).append({**e, 'waiver': w['reason']} if w else e)
    return blocking, waived


# ------------------------------------------------------------------------------------------------ gates
def g_spec(ctx):
    s = ctx['spec']
    d = [f"{s['id']}: {s['content_type']}, {s['format']}, target {s['duration_s']} s, renderer {s['render']['renderer']}, "
         f"candidate {s['render']['play']} {s['render']['t0']}-{s['render']['t1']} s -> {s['render']['candidate_s']} s",
         f"plays: {', '.join(p['id'] + ' (' + p.get('role', 'main') + ')' for p in s['plays'])}",
         f"audio {s['narrator']['audio']}, music {s['music']['mode']}, camera {s['camera']['mode']}"]
    man = []
    if s['overlays'].get('mg'):
        man.append(f"Motion graphics not composited by the factory: {', '.join(s['overlays']['mg'])} (template/src/lab/mg/)")
    return G('PASS', d, manual=man)


def g_script(ctx):
    s = ctx['spec']
    lines = s['_script_lines']
    if not lines:
        return G('FAIL', errors=[E('factory', 'SCRIPT_MISSING', 'no script lines (inline or script.json)')])
    words = sum(len(t.split()) for _, t in lines)
    lo, hi = words / WORDS_PER_S[1], words / WORDS_PER_S[0]
    d = [f'{len(lines)} lines, {words} words -> {lo:.1f}-{hi:.1f} s of narration at {WORDS_PER_S[0]}-{WORDS_PER_S[1]} words/s; target {s["duration_s"]} s',
         f'hook: "{s["hook"]}"']
    st, errs, man = 'PASS', [], []
    if not (lo <= s['duration_s'] * 1.1 and hi >= s['duration_s'] * 0.8):
        st = 'WARN'
        d.append('word budget does not fit the target duration (heuristic: rewrite or change the target)')
    if any(len(t.split()) > 18 for _, t in lines):
        st = 'WARN'
        d.append('a line is longer than 18 words (E2A style: short phrases)')
    sp = os.path.join(ctx['out'], 'narrator')
    os.makedirs(sp, exist_ok=True)
    json.dump({'lines': lines}, open(os.path.join(sp, 'script.json'), 'w'), indent=1)
    if s.get('pcd'):
        r = run([sys.executable, '-I', os.path.join(TOOLS, 'pcd.py'), 'check', s['pcd'], '--stage', 'script'])
        d.append(f'pcd.py check --stage script: rc {r.returncode} {r.stdout.strip()[-200:]}')
        if r.returncode:
            st = 'FAIL'
            errs.append(E('tools/pcd.py', 'PCD_SCRIPT', r.stdout[-300:] + r.stderr[-200:]))
    else:
        man.append('PCD sheet (tools/pcd.py new/check) not given in the spec: write it before the final script')
    return G(st, d, {'script': rel(os.path.join(sp, 'script.json'))}, errs, manual=man)


def g_narrator(ctx):
    s = ctx['spec']
    sp = os.path.join(ctx['out'], 'narrator')
    r = run([sys.executable, '-I', os.path.join(TOOLS, 'narrator.py'), 'params', os.path.join(sp, 'script.json')])
    if r.returncode:
        return G('FAIL', errors=[E('tools/narrator.py', 'NARRATOR_PARAMS', r.stderr[-300:])])
    params = json.loads(r.stdout)
    json.dump(params, open(os.path.join(sp, 'params.json'), 'w'), indent=1)
    c = run([sys.executable, '-I', os.path.join(TOOLS, 'narrator.py'), 'check', '--voice-id', params['voice_id'], '--model-id', params['model_id']])
    d = [f'narrator.py params: voice {params["voice_id"]}, model {params["model_id"]}, generations {params["generations_count"]}',
         f'narrator.py check: rc {c.returncode} {c.stdout.strip()}']
    if c.returncode:
        return G('FAIL', d, errors=[E('tools/narrator.py', 'NARRATOR_STANDARD', c.stdout + c.stderr)])
    n = s['narrator']
    if n['audio'] == 'off':
        d.append('AUDIO OFF: no take generated (Lab rule: no paid generation); candidate is silent')
    else:
        p = run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', n['take']])
        d.append(f'existing take reused: {rel(n["take"])} ({p.stdout.strip()} s); not regenerated')
    return G('PASS', d, {'params': rel(os.path.join(sp, 'params.json'))})


def validate_play(ctx, pid, path, work):
    """-> (errors, details, info) for one play; every tool's own output is kept in work/."""
    import ball_state as bs
    import run_ball_suite as rbs
    s = ctx['spec']
    errs, d, info = [], [], {}
    dump = os.path.join(work, f'{pid}.dump60.json')
    t = now()
    r = run(['node', '--experimental-strip-types', 'scripts/dump-play-frames.mts', path, dump, '60'], cwd=TEMPLATE)
    if r.returncode or not os.path.exists(dump):
        return [E('dump-play-frames.mts', 'DUMP_FAILED', r.stderr[-300:], pid)], d, info
    info['dump_s'] = round(now() - t, 2)
    t = now()
    res = rbs.results(path, dump)
    bad = sorted(k for k, v in res.items() if not v)
    d.append(f'{pid}: run_ball_suite (base + ext) {sum(res.values())}/{len(res)} PASS' + (f', FAIL {bad}' if bad else ''))
    errs += [E('run_ball_suite.py', k, 'base/ext ball check failed (whole play)', pid) for k in bad]
    info['ball_suite_s'] = round(now() - t, 2)
    t = now()
    P, D = json.load(open(path)), json.load(open(dump))
    b = bs.run(P, D, None)
    open(os.path.join(work, f'{pid}.ball_v2.md'), 'w').write(bs.to_md(b))
    fails = [e for e in b['errors'] if e['level'] == 'FAIL']
    d.append(f'{pid}: ball_state V2 FAIL {b["fail"] or "-"} WARN {b["warn"] or "-"}')
    errs += [E('ball_state.py', e['code'], e['info'], pid, e['who'], e['t'], e['t']) for e in fails]
    info['ball_v2_s'] = round(now() - t, 2)
    t = now()
    qo = os.path.join(work, f'qc2_{pid}')
    cmd = [sys.executable, '-I', os.path.join(LAB, 'qc', 'qc2.py'), '--play', path, '--dump', dump, '--out', qo, '--name', pid]
    if not s['validation']['skeleton']:
        cmd.append('--no-skeleton')
    run(cmd)
    info['qc2_motion_s'] = round(now() - t, 2)
    qj = os.path.join(qo, 'qc2.json')
    if not os.path.exists(qj):
        errs.append(E('qc2.py', 'QC2_RUN', 'qc2 did not write a report', pid))
    else:
        q = json.load(open(qj))
        mine = [f for f in q['findings'] if f['cls'] == 'ERROR' and f['source'] not in BALL_SOURCES]
        d.append(f'{pid}: qc2 motion ERROR {len(mine)} (ball rows de-duplicated), HEURISTIC {q["counts"].get("HEURISTIC", 0)} (person decides)')
        errs += [E('qc2.py', f['check'], f"{f['value']} (limit {f['limit']}) {f['note']}", pid, f['player'], f['t0'], f['t1']) for f in mine]
    if s['validation']['test_play']:
        t = now()
        rep = os.path.join(work, f'{pid}.test-play.json')
        r = run(['node', '--experimental-strip-types', 'scripts/test-play.mts', path, '--report', rep], cwd=TEMPLATE)
        d.append(f'{pid}: test-play.mts rc {r.returncode} ({(r.stdout.strip().splitlines() or ["?"])[-1][:120]})')
        if r.returncode:
            errs.append(E('test-play.mts', 'TEST_PLAY', (r.stdout.strip().splitlines() or ['?'])[-1], pid))
        info['test_play_s'] = round(now() - t, 2)
    return errs, d, info


def g_play_validation(ctx):
    s = ctx['spec']
    work = os.path.join(ctx['out'], 'validation')
    os.makedirs(work, exist_ok=True)
    errs, d, info = [], [], {}
    for p in s['plays']:
        e, dd, ii = validate_play(ctx, p['id'], s['_play_paths'][p['id']], work)
        errs += e
        d += dd
        info[p['id']] = ii
    # window rule: timed motion errors of the RENDERED play outside its [t0, t1] are reported, not blocking
    r = s['render']
    outside = []
    if s['validation']['window_only']:
        keep = []
        for e in errs:
            timed = e['t1'] is not None and (e['t0'] or e['t1'])
            if e['play'] == r['play'] and timed and (e['t1'] < r['t0'] or e['t0'] > r['t1']):
                outside.append(e)
            else:
                keep.append(e)
        errs = keep
    blocking, waived = apply_waivers(errs, s['validation']['waivers'])
    if outside:
        d.append(f'{len(outside)} timed ERROR(s) of {r["play"]} fall outside the rendered window {r["t0"]}-{r["t1"]} s (reported only)')
    st = 'FAIL' if blocking else 'PASS'
    groups = {}
    for w in waived:
        groups.setdefault((w['play'], w['check'], w.get('player') or '', w['waiver']), []).append(w)
    man = [f'Waiver used (a person must confirm): {k[0]} {k[1]} {k[2]} x{len(v)}: {k[3]}' for k, v in groups.items()]
    return G(st, d, {'dir': rel(work)}, blocking, waived, man, info={'per_play_s': info, 'outside_window': outside})


def g_camera(ctx):
    s = ctx['spec']
    c, r = s['camera'], s['render']
    out = os.path.join(ctx['out'], 'camera')
    os.makedirs(out, exist_ok=True)
    if c['mode'] == 'fixed':
        ctx['cam_keys'] = c['keys']
        json.dump(c['keys'], open(os.path.join(out, 'keys.json'), 'w'), indent=1)
        return G('PASS', ['fixed camera keys from the spec (not verified by the smart-camera verifier)'], {'keys': rel(os.path.join(out, 'keys.json'))},
                 manual=['fixed camera: check framing on stills at phone size'])
    import smart_camera as sc
    tu = r['candidate_s'] if c['title_until'] < 0 else c['title_until']
    res = sc.solve(s['_play_paths'][r['play']], r['t0'], r['t1'], r['candidate_s'], s['format'], c['action'], c.get('subjects'), title_until=tu)
    rep = res['report']
    json.dump(res, open(os.path.join(out, 'smart_camera.json'), 'w'), indent=1, default=float)
    json.dump(res['keys'], open(os.path.join(out, 'keys.json'), 'w'), indent=1)
    ctx['cam_keys'] = res['keys']
    ch = res['chosen']
    d = [f"smart camera: {ch['family']} yaw {ch['yaw']} pitch {ch['pitch']} fov {ch['fov']}, {len(res['keys'])} keys, subjects {','.join(res['subjects'])}",
         f"verifier: {rep['frames']} frames, out of safe {rep['pct_out_safe']} %, out of frame {rep['pct_out_frame']} %, "
         f"player px mean {rep.get('player_px_mean')}, title band until {tu} s"]
    if rep['pct_out_safe'] > c['max_out_of_safe_pct']:
        return G('FAIL', d, {'keys': rel(os.path.join(out, 'keys.json'))},
                 [E('smart_camera.py', 'CAMERA_SAFE_AREA', f"{rep['pct_out_safe']} % frames with a subject out of the safe area > {c['max_out_of_safe_pct']} %")])
    return G('PASS', d, {'keys': rel(os.path.join(out, 'keys.json')), 'solve': rel(os.path.join(out, 'smart_camera.json'))}, info={'verifier': rep})


def g_props(ctx):
    s = ctx['spec']
    r = s['render']
    out = os.path.join(ctx['out'], 'props.json')
    if r['renderer'] == 'brand3d':
        idn = s['identity']
        pid = os.path.basename(s['_play_paths'][r['play']])[:-5]
        cmd = [sys.executable, '-I', os.path.join(LAB, 'gen_brand3d_props.py'), idn['brand_json'], idn['crest'], out, '--play', pid,
               '--t0', str(r['t0']), '--t1', str(r['t1']), '--dur', str(r['candidate_s']),
               '--camera-json', os.path.join(ctx['out'], 'camera', 'keys.json'),
               '--title', r.get('title', s['concept']), '--kicker', r.get('sub', '')]
        kick = next((e['t1'] for e in json.load(open(s['_play_paths'][r['play']])).get('ball', []) if e.get('type') == 'pass' and r['t0'] <= e['t0'] <= r['t1']), None)
        if kick is not None:
            cmd += ['--kick', str(kick)]
        p = run(cmd)
        if p.returncode:
            return G('FAIL', errors=[E('gen_brand3d_props.py', 'PROPS', p.stderr[-300:])])
        P = json.load(open(out))
        brand_aw = (P['brand'].get('v2') or {}).get('accent_weight')
        ov = P['episode']['shots'][0]['ov3']
        d = [f'gen_brand3d_props.py: {P["episode"]["id"]}, {len(ov)} accent overlay(s) (brand v2.accent_weight={brand_aw})']
        st = 'PASS'
        if bool(ov) != bool(s['overlays']['accent']):
            st = 'WARN'
            d.append('overlays.accent in the spec differs from what the brand config produces (the brand JSON decides; generator unchanged)')
        if s['narrator']['audio'] == 'existing':
            d.append('existing take: LabBrand3D uses the episode voice field; muxing the take is a manual step for now')
        ctx['comp'] = ('src/index.ts', 'LabBrand3D')
        ctx['frames'] = int(round(r['candidate_s'] * 30))
        return G(st, d, {'props': rel(out)})
    # vi3d: VILab3D (play time base: camera keys are shifted from clip time to play time)
    play = json.load(open(s['_play_paths'][r['play']]))
    rate = (r['t1'] - r['t0']) / r['candidate_s']
    cams = [{**k, 'at': round(r['t0'] + k['at'] * rate, 4)} for k in ctx['cam_keys']]
    props = {'play': play, 't0': r['t0'], 't1': r['t1'], 'rate': round(rate, 6), 'cams': cams,
             'layers': s['overlays'].get('vi_layers') or [], 'title': r.get('title', s['concept']), 'sub': r.get('sub', ''),
             'note': r.get('note', ''), 'renderer': 'v33', 'env': 'cinema'}
    if s['overlays'].get('vi_focus'):
        props['focus'] = s['overlays']['vi_focus']
    json.dump(props, open(out, 'w'))
    ctx['comp'] = ('src/lab/vi/entry.tsx', 'VILab3D')
    ctx['frames'] = int(-(-((r['t1'] - r['t0']) / rate * 30) // 1)) + 1
    return G('PASS', [f'VILab3D props: layers {props["layers"] or "none"}, rate {rate:.3f}, {len(cams)} camera keys (play time), {ctx["frames"]} frames'],
             {'props': rel(out)})


def g_overlay_audit(ctx):
    s = ctx['spec']
    pp = os.path.join(ctx['out'], 'props.json')
    if s['render']['renderer'] != 'brand3d':
        return G('SKIP', ['VILab3D draws VI3D layers from a hysteresis timeline (stableCat), not index-keyed episode ov3: audit not applicable'])
    jo = os.path.join(ctx['out'], 'overlay_audit.json')
    r = run([sys.executable, '-I', os.path.join(LAB, 'qc', 'overlay_key_audit.py'), pp, '--json', jo])
    d = [f'overlay_key_audit.py rc {r.returncode}: {(r.stdout.strip().splitlines() or ["?"])[-1][:200]}']
    if r.returncode == 0:
        return G('PASS', d, {'audit': rel(jo)})
    if not s['validation']['auto_stable_overlays']:
        return G('FAIL', d, {'audit': rel(jo)}, [E('overlay_key_audit.py', 'OVERLAY_SLOT_HANDOVER', r.stdout[-300:])])
    P = json.load(open(pp))
    P['episode']['stableOverlays'] = True
    json.dump(P, open(pp, 'w'))
    r2 = run([sys.executable, '-I', os.path.join(LAB, 'qc', 'overlay_key_audit.py'), pp, '--json', jo])
    d.append(f'auto-fix: episode.stableOverlays = true (opt-in Lab fix) -> re-audit rc {r2.returncode}')
    caught = [E('overlay_key_audit.py', 'OVERLAY_SLOT_HANDOVER', 'caught before render, auto-fixed with stableOverlays')]
    if r2.returncode:
        return G('FAIL', d, {'audit': rel(jo)}, caught)
    return G('PASS', d, {'audit': rel(jo)}, info={'caught_and_fixed': caught})


def g_render(ctx):
    s = ctx['spec']
    entry, comp = ctx['comp']
    mp4 = os.path.join(ctx['out'], f"{s['id']}_CANDIDATE.mp4")
    os.makedirs(os.path.dirname(LOCK), exist_ok=True)
    cmd = ['npx', 'remotion', 'render', entry, comp, mp4, f'--props={os.path.join(ctx["out"], "props.json")}', '--gl=swangle',
           f'--concurrency={s["render"]["concurrency"]}', '--timeout=240000', f'--browser-executable={CHROME}', '--muted', '--log=warn']
    t_req = now()
    with open(LOCK, 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)          # the same lock as `flock /tmp/lab/render.lock ...`
        t_got = now()
        p = run(cmd, cwd=TEMPLATE, timeout=3600)
        t_end = now()
    open(os.path.join(ctx['out'], 'render.log'), 'w').write(p.stdout[-20000:] + '\n--- stderr ---\n' + p.stderr[-20000:])
    info = {'lock_wait_s': round(t_got - t_req, 1), 'render_s': round(t_end - t_got, 1), 'frames': ctx['frames'],
            's_per_frame': round((t_end - t_got) / max(1, ctx['frames']), 2), 'concurrency': s['render']['concurrency']}
    d = [f"{comp} via {entry}: {info['frames']} frames in {info['render_s']} s ({info['s_per_frame']} s/frame, incl. bundling) "
         f"after {info['lock_wait_s']} s waiting for the render lock"]
    if p.returncode or not os.path.exists(mp4):
        return G('FAIL', d, errors=[E('remotion render', 'RENDER_FAILED', (p.stderr or p.stdout)[-300:])], info=info)
    ctx['mp4'] = mp4
    st = 'WARN' if info['s_per_frame'] > s['validation']['max_render_s_per_frame'] else 'PASS'
    if st == 'WARN':
        d.append(f"slower than max_render_s_per_frame {s['validation']['max_render_s_per_frame']}")
    return G(st, d, {'mp4': rel(mp4)}, info=info)


def g_post_qc(ctx):
    s = ctx['spec']
    mp4 = ctx['mp4']
    qo = os.path.join(ctx['out'], 'post_qc')
    cmd = [sys.executable, '-I', os.path.join(LAB, 'qc', 'qc2.py'), '--mp4', mp4, '--target-duration', str(s['render']['candidate_s']),
           '--tolerance', '0.2', '--out', qo, '--name', s['id'] + ' CANDIDATE']
    if s['render']['renderer'] == 'brand3d':
        cmd += ['--props', os.path.join(ctx['out'], 'props.json')]
    run(cmd)
    q = json.load(open(os.path.join(qo, 'qc2.json')))
    err = [f for f in q['findings'] if f['cls'] == 'ERROR']
    expected = [f for f in err if s['narrator']['audio'] == 'off' and f['check'] in AUDIO_OFF_EXPECTED]
    blocking = [E('qc2.py', f['check'], f['note'], None, f['player'], f['t0'], f['t1']) for f in err if f not in expected]
    d = [f"qc2 --mp4: ERROR {len(err)} ({len(expected)} expected with audio OFF: {', '.join(sorted({f['check'] for f in expected})) or '-'}), "
         f"HEURISTIC {q['counts'].get('HEURISTIC', 0)}, HUMAN {q['counts'].get('HUMAN', 0)}"]
    # floor flicker: render failures (dark / tiled frames); no planned freezes in a one-shot candidate
    spans = os.path.join(qo, 'spans.json')
    json.dump({'fps': 30, 'frozen': [], 'shots': [['s0', 0, s['render']['candidate_s']]], 'cuts': [], 'exclude': []}, open(spans, 'w'))
    fj = os.path.join(qo, 'floor_flicker.json')
    r = run([sys.executable, '-I', os.path.join(TEMPLATE, 'scripts', 'qc-floor-flicker.py'), '--spans', spans, '--out', fj, f'CAND={mp4}'])
    if os.path.exists(fj):
        F = json.load(open(fj))
        v = F.get('CAND', F) if isinstance(F, dict) else F
        nbad = v.get('bad_frames') if isinstance(v, dict) else None
        if nbad is None:
            blocking.append(E('qc-floor-flicker.py', 'FLICKER_REPORT', 'no bad_frames field in the report'))
        d.append(f'qc-floor-flicker.py: bad (dark/tiled) frames = {nbad}')
        if nbad:
            blocking.append(E('qc-floor-flicker.py', 'RENDER_BAD_FRAMES', f'{nbad} dark/tiled frames'))
    else:
        d.append(f'qc-floor-flicker.py did not run: {r.stderr[-200:]}')
    exp = [E('qc2.py', f['check'], f['note']) for f in expected]
    return G('FAIL' if blocking else 'PASS', d, {'qc2': rel(os.path.join(qo, 'qc2.md')), 'flicker': rel(fj)}, blocking, expected=exp,
             manual=['Watch the candidate once at phone size (qc2 HUMAN item VISUAL_PASS)'])


def srt_time(x):
    return f'{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(round(x % 1 * 1000)) % 1000:03d}'


def _cover_font(size):
    """the face make-cover.py will use: Anton TTF if installed, else DejaVu Sans Bold (this container has no Anton TTF)"""
    from PIL import ImageFont
    for f in (os.path.join(TEMPLATE, 'public', 'fonts', 'Anton-Regular.ttf'), '/usr/share/fonts/truetype/anton/Anton-Regular.ttf',
              os.path.join('/tmp', 'anton-cover.ttf'), '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return None


def cover_text_width(text, size):
    f = _cover_font(size)
    return f.getlength(text) if f else len(text) * size * 0.65


def cover_title_size(title, max_w=960, max_size=200, min_size=80):
    size = max_size
    while size > min_size and cover_text_width(title, size) > max_w:
        size -= 8
    return size


def g_package(ctx):
    s = ctx['spec']
    out = ctx['out']
    r = s['render']
    d, art, man = [], {}, []
    cap = [s['hook'], '', s['concept'] + '.', '', s['caption']['cta'], '', ' '.join(s['caption']['hashtags'])]
    cp = os.path.join(out, 'caption_DRAFT.txt')
    open(cp, 'w').write('\n'.join(cap) + '\n')
    art['caption'] = rel(cp)
    d.append('caption DRAFT from hook + concept + CTA + hashtags (needs the brand review: e2a-brand skill)')
    # SRT placeholder: script lines spread over the target duration by word count (NOT synced: there is no voice)
    lines = s['_script_lines']
    tot = sum(len(t.split()) for _, t in lines) or 1
    t, cues = 0.3, []
    span = s['duration_s'] - 0.6
    for _, txt in lines:
        dt = span * len(txt.split()) / tot
        cues.append((t, t + dt - 0.05, txt))
        t += dt
    sp = os.path.join(out, f"{s['id']}.PLACEHOLDER.srt")
    with open(sp, 'w') as f:
        for i, (a, b, txt) in enumerate(cues, 1):
            f.write(f'{i}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n')
    art['srt'] = rel(sp)
    d.append(f'SRT PLACEHOLDER: {len(cues)} cues spread by word count over {s["duration_s"]} s (replace with scripts/make-srt.py after the voice)')
    mp4 = ctx.get('mp4')
    if mp4:
        ct = r.get('cover_t', round(r['candidate_s'] * 0.6, 2))
        cov = os.path.join(out, 'cover.png')
        if s['identity'].get('kind') == 'e2a':
            title, sub = r.get('title', s['concept']).upper(), r.get('sub', '').upper()
            size, title2 = cover_title_size(title), ''
            words = title.split()
            if size < 150 and len(words) > 1:   # two lines read bigger than one squeezed line (make-cover --title2)
                k = max(range(1, len(words)), key=lambda i: -abs(len(' '.join(words[:i])) - len(' '.join(words[i:]))))
                title, title2 = ' '.join(words[:k]), ' '.join(words[k:])
                size = min(cover_title_size(title), cover_title_size(title2))
            if sub and cover_text_width(sub, 64) > 960:
                sub = ''   # a sub that does not fit is dropped, never cut mid-word (first p2 cover overflowed)
            p = run([sys.executable, '-I', os.path.join(TEMPLATE, 'scripts', 'make-cover.py'), mp4, str(ct), cov,
                     '--title', title, '--title2', title2, '--sub', sub, '--size', str(size)])
            d.append(f'cover: make-cover.py at {ct} s, title size {size} px (fitted to 960 px), rc {p.returncode}')
            if s['render']['renderer'] == 'vi3d':
                man.append('Cover: the VILab3D frame already carries its HUD title; a clean source still (VILab3D hud:false) is a manual step')
        else:
            p = run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ct), '-i', mp4, '-frames:v', '1', cov])
            d.append(f'cover: clean frame at {ct} s (lab brand: make-cover.py would add the E2A logo, so no title card) rc {p.returncode}')
            man.append('Lab-brand cover: title card in the client identity (not automated)')
        if os.path.exists(cov):
            jpg = cov[:-4] + '.jpg'
            run(['ffmpeg', '-v', 'error', '-y', '-i', cov, '-vf', 'scale=540:-1', '-q:v', '3', jpg])
            os.remove(cov)
            art['cover'] = rel(jpg)
        sh = os.path.join(out, 'contact_sheet.jpg')
        n = ctx.get('frames', 150)
        run(['ffmpeg', '-v', 'error', '-y', '-i', mp4, '-vf', f"select='not(mod(n\\,{max(1, n // 6)}))',scale=270:-1,tile=6x1", '-frames:v', '1', '-q:v', '4', sh])
        if os.path.exists(sh):
            art['contact_sheet'] = rel(sh)
    else:
        d.append('no MP4 (render skipped): cover and contact sheet not made')
    return G('PASS', d, art, manual=man)


GATES = {'spec': g_spec, 'script': g_script, 'narrator': g_narrator, 'play_validation': g_play_validation, 'camera': g_camera,
         'props': g_props, 'overlay_audit': g_overlay_audit, 'render': g_render, 'post_qc': g_post_qc, 'package': g_package}


# ------------------------------------------------------------------------------------------------ runner
def run_gates(ctx, gates=None, order=None, until=None, skip=()):
    """Runs gates in order; a FAIL (or an exception, recorded as FAIL) stops the run. -> list of results."""
    gates = gates or GATES
    order = order or GATE_ORDER
    results, stopped = [], False
    for name in order:
        if stopped:
            results.append({'gate': name, 'status': 'NOT_RUN', 'seconds': 0, **G('NOT_RUN')})
            continue
        if name in skip:
            results.append({'gate': name, 'status': 'SKIP', 'seconds': 0, **G('SKIP', ['skipped by option'])})
            continue
        t = now()
        try:
            res = gates[name](ctx)
        except Exception as ex:  # a crashing tool is a failed gate, never a silent pass
            res = G('FAIL', errors=[E('factory', 'GATE_EXCEPTION', f'{type(ex).__name__}: {ex} | {traceback.format_exc()[-400:]}')])
        res = {**res, 'gate': name, 'seconds': round(now() - t, 2)}
        results.append(res)
        if res['status'] == 'FAIL':
            stopped = True
        if until and name == until:
            stopped = True
    return results


def summarise(spec, results, t_total):
    by = {r['gate']: r for r in results}
    prep = sum(r['seconds'] for r in results if r['gate'] in GATE_ORDER[:GATE_ORDER.index('render')])
    render = by.get('render', {}).get('seconds', 0)
    post = sum(r['seconds'] for r in results if r['gate'] in ('post_qc', 'package'))
    failed = next((r['gate'] for r in results if r['status'] == 'FAIL'), None)
    reused = []
    for r in results:
        if r['status'] in ('PASS', 'WARN', 'FAIL'):
            v = REUSED.get(r['gate'], [])
            reused += v.get(spec['render']['renderer'], []) if isinstance(v, dict) else v
    manual = list(dict.fromkeys(m for r in results for m in r['manual']))
    caught = [e for r in results for e in r['errors']] + [e for r in results for e in r.get('info', {}).get('caught_and_fixed', [])]
    if failed:
        verdict = f'STOPPED at {failed}'
    elif by.get('render', {}).get('status') in ('PASS', 'WARN'):
        verdict = 'CANDIDATE (silent, not a master)' if spec['narrator']['audio'] == 'off' else 'CANDIDATE (not a master)'
    else:
        verdict = 'PLANNED (all gates up to render passed; no render)'
    return {'id': spec['id'], 'verdict': verdict,
            'timings_s': {'total': round(t_total, 1), 'preparation (gates before render)': round(prep, 1), 'render gate': round(render, 1),
                          'render lock wait': by.get('render', {}).get('info', {}).get('lock_wait_s'),
                          'render (under lock)': by.get('render', {}).get('info', {}).get('render_s'), 'post (qc + package)': round(post, 1)},
            'errors_caught': caught, 'waived': [w for r in results for w in r['waived']],
            'expected_not_errors': [x for r in results for x in r['expected']],
            'manual_steps_from_gates': manual, 'manual_steps_always': MANUAL_ALWAYS, 'reused_components': sorted(set(reused))}


def to_md(spec, results, summ):
    L = [f"# Factory report: {spec['id']}", '', f"**{summ['verdict']}** · {spec['concept']} · {spec['content_type']} · {spec['format']}",
         '', f"Spec: `{rel(spec['_path'])}`. Generated {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())} by `tools/lab/factory/run_production.py`.",
         '', '## Gates (in order; a FAIL stops the run)', '', '| # | gate | status | seconds | details |', '|---|---|---|---|---|']
    for i, r in enumerate(results, 1):
        L.append(f"| {i} | {r['gate']} | {r['status']} | {r['seconds']} | {'<br>'.join(str(x).replace('|', '/') for x in r['details'])} |")
    L += ['', '## Timings (time.monotonic, measured)', ''] + [f'- {k}: {v}' for k, v in summ['timings_s'].items()]
    L += ['', f"## Errors caught ({len(summ['errors_caught'])})", '']
    def when(e):
        return '' if e.get('t0') is None else f"t {e['t0']}-{e['t1']}"
    L += [f"- [{e['source']}] {e['check']} {e.get('play') or ''} {e.get('player') or ''} {when(e)}: {e['note']}"
          for e in summ['errors_caught'][:60]] or ['none']
    L += ['', f"## Waived by the spec ({len(summ['waived'])}): a person must confirm", '']
    L += [f"- {w['check']} {w.get('play') or ''} {w.get('player') or ''} t {w.get('t0')}-{w.get('t1')}: {w['waiver']}" for w in summ['waived'][:60]] or ['none']
    L += ['', '## Expected with audio OFF (not a pass)', ''] + ([f"- {x['check']}: {x['note'][:160]}" for x in summ['expected_not_errors']] or ['none'])
    L += ['', '## Manual steps left', ''] + [f'- {m}' for m in summ['manual_steps_from_gates'] + summ['manual_steps_always']]
    L += ['', '## Reused components', ''] + [f'- `{c}`' for c in summ['reused_components']]
    L += ['', '## Artifacts', ''] + [f"- {r['gate']}: " + ', '.join(f'{k} `{v}`' for k, v in r['artifacts'].items()) for r in results if r['artifacts']]
    return '\n'.join(L) + '\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('spec')
    ap.add_argument('--out', required=True)
    ap.add_argument('--until', choices=GATE_ORDER)
    ap.add_argument('--skip-render', action='store_true', help='plan + validate only (render and post_qc SKIP)')
    ap.add_argument('--requc', action='store_true', help='re-run post_qc + package on the MP4 of a previous run in --out (no re-render)')
    a = ap.parse_args(argv)
    t0 = now()
    os.makedirs(a.out, exist_ok=True)
    try:
        spec = load_spec(a.spec)
    except SpecError as e:
        rep = {'id': os.path.basename(a.spec), 'verdict': 'INVALID SPEC', 'problems': e.problems}
        json.dump(rep, open(os.path.join(a.out, 'report.json'), 'w'), indent=1)
        print('INVALID SPEC'); [print(' -', p) for p in e.problems]
        return 2
    ctx = {'spec': spec, 'out': os.path.abspath(a.out)}
    if a.requc:
        prev = json.load(open(os.path.join(a.out, 'report.json')))
        keep = [g for g in prev['gates'] if GATE_ORDER.index(g['gate']) <= GATE_ORDER.index('render')]
        rg = next(g for g in keep if g['gate'] == 'render')
        if rg['status'] not in ('PASS', 'WARN'):
            print('no rendered MP4 in the previous run'); return 1
        ctx['mp4'] = os.path.join(REPO, rg['artifacts']['mp4']) if not os.path.isabs(rg['artifacts']['mp4']) else rg['artifacts']['mp4']
        ctx['frames'] = rg['info']['frames']
        t_prev = prev['summary']['timings_s']['total'] - prev['summary']['timings_s']['post (qc + package)']
        results = keep + run_gates(ctx, order=['post_qc', 'package'])
        for g in results[-2:]:
            g['details'].insert(0, '(re-run with --requc on the same MP4)')
        t0 -= t_prev
    else:
        results = run_gates(ctx, until=a.until, skip=RENDER_GATES if a.skip_render else ())
    summ = summarise(spec, results, now() - t0)
    json.dump({'summary': summ, 'gates': results, 'spec': {k: v for k, v in spec.items() if not k.startswith('_')}},
              open(os.path.join(a.out, 'report.json'), 'w'), indent=1, default=str)
    open(os.path.join(a.out, 'REPORT.md'), 'w').write(to_md(spec, results, summ))
    for r in results:
        print(f"{r['status']:8s} {r['gate']:16s} {r['seconds']:8.2f}s  {(r['details'] or [''])[0][:140]}")
    print(summ['verdict'], json.dumps(summ['timings_s']))
    return 1 if any(r['status'] == 'FAIL' for r in results) else 0


if __name__ == '__main__':
    sys.exit(main())
