#!/usr/bin/env python3
"""The engine of today's videos (Tactical3D, V3.3 athletes, look2) against Graphics Engine V2: same play, same second, same camera.

  python3 tools/gev2/compare.py old-bundle [branch]              newest production source of the old engine -> $GEV2_OLD (default /tmp/gev2/bundle/old-prod), its bodies of
                                                                 the five plays -> $GEV2_ANIM_OLD (/tmp/gev2/anim-oldprod). About 40 s, no lock
  python3 tools/gev2/compare.py plates [name ...] [--every 12]   picture sequences of the old engine for edits (/tmp/gev2/seq/old-<name>/####.jpg, README.json, new.json)
  python3 tools/gev2/compare.py sheet <name ...> [--serve <bundle>]   players movement court light camera graphics effects type (or: all) -> /tmp/gev2/out/compare/sheet_<name>.jpg
  python3 tools/gev2/compare.py old-cells | new-cells [cell[@look] ...]   the single pictures of the sheets
  python3 tools/gev2/compare_numbers.py bodies | framing | pictures      the numbers of docs/graphics-engine-v2/COMPARISON.md

Old engine at its best: the settings of the last reels (THE LAST MAN V002, ZONE OVERLOAD, 20-21 Dec 2026): `look2` with sport2 lights, premium athletes, ambient
occlusion, 1.5x supersampling, ACES at 0.97, fog 44-120; V3.3 bodies with every fix the plays ask for (`v33legs` too); its own vignette and the 1.02 contrast of
its edit. The pictures are rendered with the same orbit keys (`src/t3d/camera3d.ts` is shared by both engines). Every picture is cached by its description."""
import argparse, hashlib, json, math, os, pathlib, shutil, subprocess, sys

R = pathlib.Path(__file__).resolve().parents[2]
T = R / 'template'
OLD = os.environ.get('GEV2_OLD', '/tmp/gev2/bundle/old-prod')
OUT = pathlib.Path(os.environ.get('GEV2_COMPARE', '/tmp/gev2/out/compare'))
SEQ = pathlib.Path(os.environ.get('GEV2_SEQ', '/tmp/gev2/seq'))
PLAYS = T / 'tactical/plays'
FIVE = ['gev2-spain', 'gev2-hammer', 'gev2-zone23', 'gev2-iso', 'gev2-rotation']
LOOK2 = {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.97, 'fog': [44, 120]}
CAM = ['node', '--experimental-strip-types', '--no-warnings', '--import', '../tools/lab/ball/json_hook.mjs', 'scripts/gev2-cam.mts']
r3 = lambda x: round(x, 4)      # noqa: E731


def play(pid):
    return json.loads((PLAYS / f'{pid}.json').read_text())


def intel(pid):
    return json.loads((PLAYS / f'{pid}.intel.json').read_text())


# ---------------------------------------------------------------- old engine
OLD_REF = 'origin/claude/project-thread-cjfmqm'      # The Last Man V002/V003, Zone Overload V002 (20-21 Dec 2026)
OLD_SRC = pathlib.Path(os.environ.get('GEV2_OLD_SRC', '/tmp/gev2/oldprod'))
OLD_ANIM = pathlib.Path(os.environ.get('GEV2_ANIM_OLD', '/tmp/gev2/anim-oldprod'))
BUNDLER = """import {createRequire} from 'node:module'; import fs from 'node:fs';
const [src, out] = process.argv.slice(2), {bundle} = await import(createRequire(src + '/package.json').resolve('@remotion/bundler'));
fs.rmSync(out + '.new', {recursive: true, force: true});
await bundle({entryPoint: src + '/src/index.ts', outDir: out + '.new', publicDir: src + '/public', onProgress: () => {}});
fs.rmSync(out, {recursive: true, force: true}); fs.renameSync(out + '.new', out);"""


def old_bundle(ref=OLD_REF):
    """source of the old engine from its branch (without media), the five plays put beside it, bundled and baked by its own code"""
    t = OLD_SRC / 'template'
    if t.exists():
        sys.exit(f'{t} exists already: move it away or give another GEV2_OLD_SRC')
    OLD_SRC.mkdir(parents=True, exist_ok=True)
    keep = ['src', 'data', 'episodes', 'learn', 'tactical', 'package.json', 'tsconfig.json', 'audio-mix.json', *('public/' + x for x in ('brand', 'fonts', 'players3d', 'sfx', 'anton.woff2', 'inter.woff2'))]
    tar = subprocess.run(['git', 'archive', ref, *('template/' + k for k in keep)], cwd=R, stdout=subprocess.PIPE, check=True).stdout
    subprocess.run(['tar', '-x', '-C', str(OLD_SRC)], input=tar, check=True)
    (t / 'node_modules').symlink_to((T / 'node_modules').resolve())
    (t / 'public/lm').mkdir(exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono', '-t', '60', str(t / 'public/lm/silence.mp3')], check=True)      # the engine wants a voice file
    (t / 'scripts').mkdir(exist_ok=True)
    (OLD_SRC / 'tools/lab/ball').mkdir(parents=True, exist_ok=True)
    copy = [(T / 'scripts/gev2-bake-v33.mts', t / 'scripts'), *((x, OLD_SRC / 'tools/lab/ball') for x in (R / 'tools/lab/ball').glob('json_hook*'))]
    for a, b in copy + [(PLAYS / f'{p}{e}', t / 'tactical/plays') for p in FIVE for e in ('.json', '.intel.json')]:
        shutil.copy(a, b)
    (OLD_SRC / 'bundle.mjs').write_text(BUNDLER)
    subprocess.run(['node', str(OLD_SRC / 'bundle.mjs'), str(t), OLD], check=True)
    OLD_ANIM.mkdir(parents=True, exist_ok=True)
    for p in FIVE:
        subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '--import', '../tools/lab/ball/json_hook.mjs', 'scripts/gev2-bake-v33.mts', f'tactical/plays/{p}.json', str(OLD_ANIM / f'{p}.v33.anim.json')], cwd=t, check=True, stdout=subprocess.DEVNULL)
    print(f'{ref} -> {OLD}, bodies -> {OLD_ANIM}')


def old_episode(shots, env='game', look=LOOK2, **more):
    """shots = [{play, seconds, time: [[clip, play], ...], camera, ov3?, screen?}] in the format of the production generators (lm2_lib.episode)."""
    at, out, plays = 0.0, [], {}      # 'at' is cut, not rounded: rounded up, the first frame would still belong to the shot before
    for i, s in enumerate(shots):
        plays[s['play']] = dict(play(s['play']), look2=look)
        if s.get('empty'):      # nobody on the court: the ten players are hidden and stand, with the ball, behind the far stands
            plays[s['play']]['tracks'] = {k: [[0, 0, 60]] for k in plays[s['play']]['tracks']}
        out.append({'id': f's{i}', 'at': math.floor(at * 1e4) / 1e4, 'name': f's{i}', 'play': s['play'], 'remap': [[r3(a), r3(b)] for a, b in s['time']], 'camera': s['camera'],
                    'ov3': s.get('ov3', []), 'screen': s.get('screen', []), 'sfx': [], **({'hide': list(plays[s['play']]['tracks'])} if s.get('empty') else {})})
        at += s['seconds']
    ep = {'id': 'compare', 'title': 'compare', 'fps': 30, 'voice': 'lm/silence.mp3', 'tail': 0.0, 'autoSfx': False, 'pinV2': True, 'env': env, 'athleteRenderer': 'v33',
          'subtitleStyle': 'white', 'noSubtitles': True, 'words': [{'text': '', 'start': 0.0, 'end': r3(at)}], 'subtitleGroups': [1], 'subtitleHide': [[0.0, r3(at)]],
          'keywords': [], 'gradeBottom': 0.1, 'stableOvKeys': True, 'shots': out, 'plays': plays, 'look2': look, **more}
    return {'episode': ep}


def render(serve, comp, props, pick, scale=1.0, budget=45, tag='job'):
    """frames {number: file} of one composition; short holds of the render lock until all are there"""
    pick = {int(f): str(x) for f, x in pick.items()}
    left = [f for f, x in pick.items() if not os.path.exists(x)]
    log = []
    while left:
        job = OUT / f'{tag}-{os.getpid()}.json'
        job.parent.mkdir(parents=True, exist_ok=True)
        job.write_text(json.dumps({'serveUrl': serve, 'comp': comp, 'props': props, 'dir': str(OUT), 'ext': 'jpg', 'frames': 'jpeg', 'scale': scale, 'budget': budget, 'pick': pick}))
        r = subprocess.run([str(R / 'tools/gev2/lock.sh'), 'node', 'scripts/gev2-export.mjs', '--worker', str(job)], cwd=T, capture_output=True, text=True)
        job.unlink()
        said = [l for l in (r.stdout + r.stderr).splitlines() if l.strip() and 'Detected' not in l]
        now = [f for f, x in pick.items() if not os.path.exists(x)]
        line = next((l for l in said if 's/frame' in l), said[-1] if said else '?')
        print(f'  {tag}: {line}', flush=True)
        log.append(line)
        if len(now) == len(left):
            sys.exit('\n'.join(said[-25:]))
        left = now
    return log


# ---------------------------------------------------------------- plates: moving pictures of the old engine for edits
def orbit(target, dist, pitch, yaw, fov):
    return {'type': 'orbit', 'target': target, 'dist': dist, 'pitch': pitch, 'yaw': yaw, 'fov': fov}


def pair(ids, z=0.98, window=0.9):
    return {'follow': ids, 'z': z, 'window': window}


READ = round(play('gev2-spain')['marks']['LOB'] - 0.023, 3)          # the last moment before the lob leaves his hands: here time stands still
PLATES = {      # 'seconds' of the old engine; keys after that belong to the new shot that goes on (tools/gev2/pieces/before_after.py)
    'spain-wide': {'play': 'gev2-spain', 'seconds': 2.0, 'time': [[0, 1.95], [2, 3.7]], 'what': 'the two screens (contacts at 2.34 and 3.08), elevated camera, basket up',
                   'camera': [{'at': 0, 'rig': orbit([-0.45, 6.6, 0.9], 13.4, 57, 18, 36)}, {'at': 2, 'rig': orbit([-1.55, 6.1, 0.9], 12.9, 57, 12, 36), 'ease': 'inOut'}],
                   'on': {'time': [[2.667, 4.283], [3.934, 5.6]], 'camera': [{'at': 3.934, 'rig': orbit([0.1, 2.9, 1.4], 12.2, 62, 5, 36), 'ease': 'inOut'}]}},
    'iso-close': {'play': 'gev2-iso', 'seconds': 2.0, 'time': [[0, 1.35], [2, 3.25]], 'what': 'attack, crossover (2.29) and first defender beaten (3.06), medium camera from the side',
                  'camera': [{'at': 0, 'rig': orbit(pair(['O2', 'X2']), 7.0, 75, 118, 36)}, {'at': 2, 'rig': orbit(pair(['O2', 'X2']), 6.7, 75, 110, 36), 'ease': 'inOut'}],
                  'on': {'time': [[2.667, 3.883], [3.934, 4.74]], 'camera': [{'at': 3.934, 'rig': orbit(pair(['O2', 'X2', 'X4'], 1.5), 8.0, 79, 84, 36), 'ease': 'inOut'}]}},
    'players': {'play': 'gev2-hammer', 'seconds': 50 / 30, 'time': [[0, 4.05], [2, 4.89], [3.934, 5.72]], 'what': 'catch in the corner (4.46) and shot (5.08), whole body, slow motion',
                'camera': [{'at': 0, 'rig': orbit(pair(['O2'], 1.02, 0.6), 5.2, 81, 126, 32)}, {'at': 2.45, 'rig': orbit(pair(['O2'], 1.38, 0.6), 6.0, 83, 138, 32), 'ease': 'inOut'}, {'at': 3.934, 'rig': orbit(pair(['O2'], 1.0, 0.6), 5.5, 83, 146, 32), 'ease': 'inOut'}]},
    'court': {'play': 'gev2-lineup', 'seconds': 50 / 30, 'time': [[0, 0.5], [3.934, 2.5]], 'what': 'the empty court: wood, lines, paint, basket and hall, camera rises from the floor', 'empty': True,
              'camera': [{'at': 0, 'rig': orbit([-0.25, 3.9, 1.2], 7.4, 81, 19, 48)}, {'at': 3.934, 'rig': orbit([0, 3.2, 1.75], 11.6, 71, 4, 46), 'ease': 'inOut'}]},
    'materials': {'play': 'gev2-hammer', 'seconds': 50 / 30, 'time': [[0, 4.5], [3.934, 4.58]], 'what': 'ball in the hands (catch 4.46): leather, skin, cloth, number; time almost stands still',
                  'camera': [{'at': 0, 'rig': orbit([6.6, 1.42, 1.19], 1.42, 82, 110, 28)}, {'at': 3.934, 'rig': orbit([6.585, 1.43, 1.13], 1.32, 84, 127, 28), 'ease': 'inOut'}]},
    'light': {'play': 'gev2-rotation', 'seconds': 50 / 30, 'time': [[0, 4.95], [2, 6.19], [3.934, 7.39]], 'what': 'open three from the wing (release 5.56, make 6.61), low camera behind the shooter',
              'camera': [{'at': 0, 'rig': orbit([3.95, 4.3, 1.25], 7.9, 81, -45, 44)}, {'at': 3.934, 'rig': orbit([3.75, 4.0, 1.3], 8.2, 82, -39, 44), 'ease': 'inOut'}]},
    'camera': {'play': 'gev2-zone23', 'seconds': 50 / 30, 'time': [[0, 4.75], [2, 5.95], [3.934, 7.1]], 'what': 'pass inside (5.41) and finish (6.38), old automatic framing of the players who matter', 'auto': ['O1', 'O4', 'X3'], 'preset_new': 'behindAttacker'},
    'read': {'play': 'gev2-spain', 'seconds': 50 / 30, 'time': [[0, READ], [3.05, READ], [3.934, 4.55]], 'what': 'time stands still on the read of the ball handler: lob or corner', 'cell': 'read',
             'camera': [{'at': 0, 'rig': orbit([-2.1, 4.9, 0.9], 15.0, 50, -34, 36)}, {'at': 3.05, 'rig': orbit([-2.2, 4.5, 0.9], 14.8, 53, -43, 36), 'ease': 'inOut'}, {'at': 3.934, 'rig': orbit([-1.3, 3.6, 1.3], 14.8, 58, -44, 36), 'ease': 'inOut'}]},
}


def smart(pid, preset, time, seconds):
    """camera keys of one preset of the smart camera for a time map (kept in a file: the search takes two seconds)"""
    P = json.dumps({'seconds': r3(seconds), 'time': time})
    f = OUT / 'cams' / f"{pid}-{preset}-{hashlib.sha1((P + str((ANIM / f'{pid}.anim.json').stat().st_mtime)).encode()).hexdigest()[:10]}.json"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        print(cam_tool('preset', pid, preset, f, P).strip())
    return json.loads(f.read_text())['camera']


def path(name, total=118 / 30, start=38 / 30):
    """the whole path of a plate: old part and what comes after it, with the graphics of both engines"""
    p = dict(PLATES[name])
    more = p.pop('on', {})
    p['time'] = p['time'] + more.get('time', [])
    if 'preset' in p:
        p['camera'] = smart(p['play'], p['preset'], p['time'], total)
    if 'auto' in p:
        p['camera'] = old_auto(p['play'], p['time'], total, p['auto'])
        cut = lambda t: next(a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0]) for a, b in zip(p['time'], p['time'][1:]) if t <= b[0])      # noqa: E731
        p['camera_new'] = smart(p['play'], p['preset_new'], [[0, r3(cut(start))], [r3(2 - start), r3(cut(2))], [r3(total - start), r3(cut(total))]], total - start)
    p['camera'] = p['camera'] + more.get('camera', [])
    if 'cell' in p:
        c = cells()[p['cell']]
        p['old'], p['old_screen'] = c['old'], c['old_screen']
        lit = [0.2, 1.8]       # the piece: the two passes in the air and their names, one idea; the lines on the floor of the still are left out
        for k in ('fx', 'labels', 'calm'):
            p[k] = [dict(json.loads(json.dumps(q).replace('"lock": 1.6', '"lock": 1.05').replace('"delay": 0.54', '"delay": 0.42')), clip=lit, **({} if k == 'calm' else {'in': 0.12, 'out': 0.2, 'beat': 'the read'})) for q in c.get(k, [])]
        p['fx'] = p['fx'] + [{'fx': 'trail', 'args': {'seconds': 0.5}, 'clip': [1.8, 9], 'in': 0.1, 'out': 0.1}]
    return p


def new_spec(p, style='signatureV2', **more):
    return {'anim': f"gev2/anim/{p['play']}.anim.json", 'play': play(p['play']), 'style': style, 'tier': 'PRODUCTION', 'fps': 30, 'duration': p['seconds'], 'time': p['time'], 'camera': p['camera'], **more}


# ---------------------------------------------------------------- cells: one frozen moment each, the same camera keys in both engines
ANIM = pathlib.Path(os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
_anims = {}


def bodies(pid):
    sys.path.insert(0, str(R / 'tools/gev2'))
    from anim import Anim
    if pid not in _anims:
        _anims[pid] = Anim.load(str(ANIM / f'{pid}.anim.json'))
    return _anims[pid]


def joint(pid, t, who, name='head', dz=0.0):
    """where a joint of the new body is (metres): a close-up needs the head, not the track on the floor"""
    A = bodies(pid)
    q = A.joints(who)[name]
    q = q[min(round(t * A.fps), len(q) - 1)]
    return [r3(float(q[0])), r3(float(q[1])), r3(float(q[2]) + dz)]


def stand(pid, t, who, yaw, z=0.98, dist=4.5, pitch=80, fov=30):
    return orbit(joint(pid, t, who, 'pelvis')[:2] + [z], dist, pitch, yaw, fov)


def event(pid, kind, n=0, **has):
    return [e for e in intel(pid)['events'] if e['type'] == kind and all(e.get(k) == v for k, v in has.items())][n]


# the graphics of the old engine exactly as the generators of the last reels write them (episodes/lastman/v2/lm2_lib.py)
GOLD, CYAN, SOFT = '#C9A24D', '#5FD3E6', '#8DB2F0'
O = lambda type, **k: dict(type=type, **{'from': 0.0, 'to': 3.0}, **k)      # noqa: E731
pulse = lambda p: O('ring', player=p, size=0.95, color=GOLD, edge=True, pulse=True)      # noqa: E731
soft = lambda p, color=SOFT: O('ring', player=p, size=0.85, color=color, edge=True)      # noqa: E731
pin = lambda p, text, tone='gold', **k: O('pin', player=p, text=text, tone=tone, size=34, z=2.0, dy=-46, **k)      # noqa: E731


def dashed(pid, src, dst, t, dim=False, trim=0.55):
    """a possible pass as THE LAST MAN V002 draws it (dline: navy under white dashes). Its two-point line comes out whole or not at all (the ribbon of overlays3d.tsx
    switches dashes on and off from point to point), so the line gets a point every 0.1 m here: the dashes the old engine was meant to have"""
    a, b = joint(pid, t, src, 'pelvis')[:2], (joint(pid, t, dst, 'pelvis')[:2] if isinstance(dst, str) else dst)
    L = max(1e-6, ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5)
    n = max(2, round((L - 2 * trim) / 0.1))
    pts = [[r3(a[k] + (b[k] - a[k]) / L * (trim + (L - 2 * trim) * i / n)) for k in (0, 1)] for i in range(n + 1)]
    line = lambda color, w: O('route', player=src, t0=t, t1=t + 0.5, pts=pts, dashed=True, color=color, width=w, draw=0.3)      # noqa: E731
    return [line(NAVY, 0.15), line('#C9CED4' if dim else '#FFFFFF', 0.09)]


def C(play_id, t, cam, **more):
    return dict(play=play_id, t=t, cam=cam, **more)


def cells():
    """name -> moment, camera, what each engine draws (old: ov3 / screen of Tactical3D, new: floor / fx / calm / labels), age = seconds the graphics are old"""
    S, H, Z, I, K = 'gev2-spain', 'gev2-hammer', 'gev2-zone23', 'gev2-iso', 'gev2-rotation'
    F = lambda painter, **a: {'painter': painter, 'args': a}      # noqa: E731
    X = lambda fx, **a: {'fx': fx, 'args': a}      # noqa: E731
    W = lambda text, on, role='attack', **k: dict(text=text, on=on, role=role, **k)      # noqa: E731
    D = {}
    # players
    D['body-o'], D['body-x'] = C(H, 4.6, stand(H, 4.6, 'O2', 138)), C(I, 3.46, stand(I, 3.46, 'X4', 95, z=0.88))
    D['face'], D['hand'] = C(H, 4.6, orbit(joint(H, 4.6, 'O2', dz=0.02), 1.75, 84, 108, 26)), C(H, 4.6, orbit(joint(H, 4.6, 'O2', 'palmR', -0.02), 1.45, 78, 118, 26))
    D['p1'], D['p2'], D['p3'] = C(Z, 0.6, stand(Z, 0.6, 'O1', 150)), C(S, 1.0, stand(S, 1.0, 'O2', 16)), C(S, 1.0, stand(S, 1.0, 'O3', 15))
    D['p4'], D['p5'] = C(S, 1.0, stand(S, 1.0, 'O4', -52)), C(H, 0.6, stand(H, 0.6, 'O5', 20, z=1.02, dist=4.8))
    # movement
    D['dribble'], D['crossover'] = [C(I, t, orbit(pair(['O2', 'X2']), 6.2, 76, 112, 34)) for t in (0.75, 2.31)]
    D['screen'], D['closeout'] = C(S, 2.46, orbit(pair(['O5', 'X1', 'O1']), 6.4, 74, -150, 34)), C(H, 4.98, orbit(pair(['O2', 'X2'], 1.1), 7.2, 72, -62, 34))
    D['catch'] = C(H, 4.47, stand(H, 4.47, 'O2', 128, dist=5.0, fov=34))
    D['shot'], D['landing'] = [C(I, t, orbit(pair(['O2', 'X4'], z), 6.6, 80, 75, 34)) for t, z in ((4.38, 1.35), (4.8, 1.05))]
    D['finish'] = C(S, 5.1, stand(S, 5.1, 'O5', -30, z=1.85, dist=6.4, pitch=82, fov=36))
    # court and materials
    D['wide'], D['floor'] = C(S, 1.0, orbit([0.9, 5.9, 0], 15.8, 50, 24, 46)), C(S, 1.0, orbit([2.2, 5.4, 0.05], 3.4, 68, 32, 34))
    D['basket'], D['hall'] = C(S, 1.0, orbit([-0.35, 1.2, 3.0], 6.4, 94, 28, 34)), C(S, 1.0, orbit([-0.6, 3.6, 2.2], 13.0, 84, 34, 50))
    # light
    D['light-close'], D['light-wide'] = C(I, 3.3, orbit(pair(['O2', 'X2'], 1.0), 6.6, 77, 60, 34)), C(S, 2.5, orbit([-0.95, 6.4, 0.9], 13.2, 57, 16, 36))
    # tactical graphics: the same idea
    roll, help_ = play(S)['marks'], event(S, 'help_commit', -1)          # the last help before the lob
    D['who'] = C(S, 1.3, orbit([0.1, 7.0, 0.9], 10.8, 56, 16, 36), old=[O('marker', player='O1', team='attack'), O('marker', player='X1', team='defense')], floor=[F('playerRing', ids=['O1'], state='handler'), F('playerRing', ids=['X1'], state='defender')])
    D['route'] = C(S, 4.2, orbit([-1.3, 4.7, 0.9], 13.0, 57, 8, 36), old=[pulse('O5'), O('route', player='O5', t0=roll['roll.start'], t1=5.127, color=GOLD, dashed=False, trail=True, width=0.12, decay=1.4)],
                   floor=[F('bodyRoute', id='O5', **{'from': roll['roll.start'], 'to': 5.127}), F('playerRing', ids=['O5'], state='attacker')])
    D['help'] = C(S, 3.88, orbit([-1.3, 4.9, 0.9], 12.4, 57, 8, 36), old=[soft(help_['players'][0], CYAN), O('arrow3d', player=help_['players'][0], t0=help_['t0'], t1=help_['t1'], color=CYAN, width=0.2, draw=0.3, consume=True), soft(help_['players'][2], '#FFFFFF')],
                  old_screen=[pin(help_['players'][0], 'HELP', 'white')], floor=[F('helpCommit', d=help_['players'][0], man=help_['players'][2], t0=help_['t0'], t1=help_['t1'])], labels=[W('HELP', help_['players'][0], 'defence')])
    D['read'] = C(S, READ, orbit([-3.1, 3.3, 0.9], 14.5, 60, -50, 36), age=2.7, old=[pulse('O1'), *dashed(S, 'O1', 'O5', READ), *dashed(S, 'O1', 'O4', READ, dim=True)], old_screen=[pin('O5', 'LOB'), pin('O4', 'CORNER', 'white')],
                  floor=[F('decisionTree', **{'from': 'O1', 'options': [{'to': 'O4', 'value': 0.29, 'kind': 'pass', 'over': True}, {'to': 'O5', 'value': 0.43, 'kind': 'pass', 'over': True}], 'taken': 1, 'step': 0.42, 'lock': 1.6})],
                  fx=[X('passArc', **{'from': 'O1', 'to': 'O4', 'taken': False, 'delay': 0.12, 'lock': 1.6}), X('passArc', **{'from': 'O1', 'to': 'O5', 'taken': True, 'delay': 0.54, 'lock': 1.6})],
                  labels=[W('CORNER', 'O4', 'space', px=38), W('LOB', 'O5', px=38)], calm=[{'players': ['O1', 'O4', 'O5'], 'at': [[0, 1.575, 0.9]], 'r': 1.35, 'k': 1}])
    # effects
    hit = event(S, 'screen_impact')
    D['trail'] = C(S, 4.3, orbit([-1.35, 4.4, 1.5], 12.0, 64, 12, 38), old=[O('ballTrail', len=0.5)], fx=[X('trail', seconds=0.5)])
    D['impact'] = C(S, 2.62, orbit(pair(['O5', 'X1', 'O1'], 0.8), 7.6, 66, 26, 34), age=0.4, old=[O('ripple', at=hit['geometry']['point'], color=GOLD, r=1.2), pulse('O5')],
                    floor=[F('screenImpact', screener='O5', defender='X1', at=hit['geometry']['point'], t=hit['t0'], held=hit['geometry']['held_s'])])
    D['free'] = C(K, 4.3, orbit([5.7, 2.9, 0.9], 10.5, 60, -14, 36), old=[O('glow', player='O4', r=0.95, color=GOLD, strength=0.55), pulse('O4')], fx=[X('column', on='O4')], floor=[F('playerRing', ids=['O4'], state='open')])
    D['calm'] = C(I, 3.7, orbit([-1.4, 3.9, 0.9], 10.5, 60, 20, 36), old_screen=[O('focus', player='O2', r=430, strength=0.45)], calm=[{'players': ['O2', 'X4'], 'at': [], 'r': 1.35, 'k': 1}])
    # typography: the same picture, the same words
    free = event(K, 'open_shooter', players=['O4', 'X3'])
    D['type-hook'] = C(S, 1.0, orbit([0.55, 4.3, 1.4], 14.2, 71, 10, 40), title={'lines': ['SPAIN'], 'accent': [], 'size': 150, 'kicker': 'PICK AND ROLL'}, fx=[X('worldType', lines=['Spain'], at=[0, -1.1], yaw=10, fit=0.96)])
    D['type-chapter'] = C(S, 3.1, orbit([-1.2, 5.7, 0.9], 11.6, 60, 14, 36), title={'lines': ['THE BACK SCREEN'], 'accent': [], 'size': 104, 'kicker': 'PART TWO'},
                          layer={'type': 'chapter', 'args': {'n': '02', 'title': 'The back screen', 'sub': 'The big is never alone'}})
    d = round(math.dist(joint(K, 4.3, 'O4', 'pelvis')[:2], joint(K, 4.3, 'X3', 'pelvis')[:2]), 1)
    D['type-label'] = C(K, 4.3, D['free']['cam'], old=[pulse('O4')], old_screen=[pin('O4', 'FREE')], layer={'type': 'callout', 'args': {'on': 'O4', 'text': 'Free', 'sub': f'{d} m from his defender'}})
    assert free['t0'] <= 4.3 <= free['t1']
    D['type-floor'] = C(S, 3.9, orbit([-0.6, 7.6, 0.4], 12.0, 54, 0, 40), old=[O('floorText', text='THE READ', at=[-0.6, 10.6], yaw=0, size=1.25)], floor=[F('worldTypeFloor', text='The read', at=[-0.6, 10.6], fit=0.96)])
    return D


def cached(engine, name, what):
    """picture of a cell: its name carries the description, so nothing old is ever shown for something new"""
    d = OUT / 'cells'
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{engine}-{name}-{hashlib.sha1(json.dumps(what, sort_keys=True).encode()).hexdigest()[:10]}.jpg"


def old_cells(names, D=None, scale=1.0):
    """all cells of the old engine as shots of ONE episode: time stands still, the frame is taken when its graphics have finished drawing. scale 0.5 = half size, for strips"""
    D, shots, pick, out, at = D or cells(), [], {}, {}, 0.0
    for n in names:
        x = D[n]
        ov, sc = x.get('old', []), x.get('old_screen', [])
        s = {'play': x['play'], 'seconds': 2.0 if ov or sc else 0.2, 'time': [[0, x['t']], [2.0 if ov or sc else 0.2, x['t']]], 'camera': [{'at': 0, 'rig': x['cam']}], 'ov3': ov, 'screen': sc}
        shots.append(s)
        out[n] = cached('old', n, [s, LOOK2, 'game', hashlib.sha1((PLAYS / f"{x['play']}.json").read_bytes()).hexdigest()] + ([scale] if scale != 1 else []))      # a play that was edited is another picture
        pick[round((at + (min(x.get('age', 1.4), 1.6) if ov or sc else 0.1)) * 30)] = out[n]
        at += s['seconds']
    render(OLD, 'Tactical3D', old_episode(shots), pick, scale, tag='old cells')
    return out


def new_cells(serve, names, D=None, style='signatureV2', tier='PRODUCTION', size=(1080, 1920)):
    """cells of the new engine: one world per play, camera and time jump from cell to cell (4 s apart, 1 frame per second), so 20 pictures cost little more than one"""
    D, groups, shots, pick, out, at = D or cells(), {}, [], {}, {}, 0
    for n in names:      # 'cell' or 'cell@look'
        c, _, st = n.partition('@')
        groups.setdefault((D[c]['play'], st or style), []).append(n)
    for (pid, st), L in groups.items():
        spec = {'anim': f'gev2/anim/{pid}.anim.json', 'play': play(pid), 'style': st, 'tier': tier, 'time': [], 'camera': [], 'duration': 4 * len(L), 'floor': [], 'fx': [], 'calm': [], 'labels': []}
        mt = (ANIM / f'{pid}.anim.json').stat().st_mtime
        for i, n in enumerate(L):
            x, a = D[n.partition('@')[0]], 4 * i
            spec['time'] += [[a, x['t']], [a + 3.6, x['t']]]
            spec['camera'] += [{'at': a, 'rig': x['cam']}, {'at': a + 3.6, 'rig': x['cam']}]
            clip = [r3(a + 3 - x.get('age', 1.4)), a + 3.5]
            for k in ('floor', 'fx', 'calm', 'labels'):
                spec[k] += [dict(it, clip=clip, **({} if k == 'calm' else {'in': 0.1, 'out': 0.1})) for it in x.get(k, [])]
            out[n] = cached('new', n.replace('@', '-'), [{k: v for k, v in x.items() if not k.startswith('old')}, st, tier, size, mt, bundle_key(serve)])
            pick[at + a + 3] = out[n]
        at += spec['duration']
        shots.append(spec)
    render(serve, 'Gev2Clip', {'shots': shots, 'fps': 1, 'width': size[0], 'height': size[1]}, pick, tag='new cells')
    return out


def bundle_key(serve):
    f = pathlib.Path(serve) / 'bundle.js'
    return f.stat().st_size if f.exists() else 0


# ---------------------------------------------------------------- old automatic framing (template/scripts/tactical_framing.py) against the smart camera
RIM = (0.0, 1.575, 3.05)
OLD_RULES = {   # the two ways the last reels use it: cam() of Zone Overload V002 (one still frame around the players that matter and the rim), tmc() of The Point Guard V3 (goes along, nearest)
    'zone overload': {'fix': True, 'extra': [RIM], 'pitch': 42, 'fov': 40, 'safe': (0.05, 0.05, 0.16, 0.2), 'dmin': 7.0},
    'point guard': {'pitch': 50, 'fov': 40, 'safe': (0.05, 0.05, 0.15, 0.2), 'dmin': 7.0, 'move': {'max_speed': 3.0, 'max_zoom': 0.2, 'widen_only': False}}}


def old_auto(pid, time, seconds, ids, rule='zone overload', yaw=0, step=0.2):
    """camera keys of the old automatic framing for a shot, given the players that matter"""
    sys.path.insert(0, str(T / 'scripts'))
    from tactical_framing import body_pts, fit_orbit, master_keys
    A, out, all_, n, q = play(pid), [], [], round(seconds / step), OLD_RULES[rule]
    at = lambda q, t: next(([a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u] for a, b in zip(q, q[1:]) for u in [(t - a[0]) / max(1e-9, b[0] - a[0])] if a[0] <= t <= b[0]), q[-1][1:3] if t > q[0][0] else q[0][1:3])      # noqa: E731
    fit = lambda P: fit_orbit(P, yaw, q['pitch'], q['fov'], 1080 / 1920, safe=q['safe'], dmin=q['dmin'], dmax=60.0)      # noqa: E731
    for i in range(n + 1):
        lt = i * seconds / n
        t = next((a[1] + (b[1] - a[1]) * (lt - a[0]) / max(1e-9, b[0] - a[0]) for a, b in zip(time, time[1:]) if a[0] <= lt <= b[0] + 1e-9), time[-1][1])
        P = [z for la in (0.0, 0.3) for i_ in ids for z in body_pts(at(A['tracks'][i_], min(A['duration'], t + la)))] + q.get('extra', [])
        all_ += P
        out.append((r3(lt), fit(P)))
    return [{'at': 0, 'rig': {'type': 'orbit', **fit(all_)}}] if q.get('fix') else master_keys(out, **q['move'])


def cam_tool(*a):
    r = subprocess.run(CAM + [str(x) for x in a], cwd=T, capture_output=True, text=True)
    if r.returncode and a[0] != 'check':
        sys.exit(r.stderr[-1500:])
    return r.stdout


def camera_moments(pid, beats=('action', 'detail', 'payoff')):
    """three moments of a play as the smart camera films them (the plan of `gev2-cam.mts auto`), and the old automatic framing of the same shot with the same players"""
    f, g = OUT / f'auto-{pid}.json', OUT / f'moments-{pid}.json'
    OUT.mkdir(parents=True, exist_ok=True)
    cam_tool('auto', pid, f, '--style', 'signature', '--seconds', 14)
    E = json.loads(f.read_text())
    E['shots'] = [s for s in E['shots'] if s['cam']['beat'] in beats]
    f.write_text(json.dumps(E))
    cam_tool('sample', f, g, len(E['shots']))
    G, out = json.loads(g.read_text()), []
    for i, s in enumerate(E['shots']):
        t = G['time'][i][1]
        ids = sorted({q for e in s['cam']['essential'] for q in e['ids'] if e['t0'] - 0.05 <= t <= e['t1'] + 0.05} or {q for e in s['cam']['essential'] for q in e['ids']})
        everybody = sorted({q for e in s['cam']['essential'] for q in e['ids']})
        k = {rule: old_auto(pid, s['time'], s['duration'], everybody, rule) for rule in OLD_RULES}
        out.append({'play': pid, 't': t, 'beat': s['cam']['beat'], 'ids': ids, 'smart': G['camera'][i]['rig'], 'old': k['zone overload'][0]['rig'], 'spec': s, 'old_keys': k})
    return out


# ---------------------------------------------------------------- sheets
NAVY, INK = '#0B1C3D', '#EDEFF3'


def font(px, weight='SemiBold'):
    from PIL import ImageFont
    for f in (f'/usr/share/fonts/opentype/inter/Inter-{weight}.otf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
        if os.path.exists(f):
            return ImageFont.truetype(f, px)
    return ImageFont.load_default()


def picture(f, engine, box=(0, 0, 1, 1), contrast=1.02):
    """a cell cut to a box (shares of the frame); the edit of the old reels adds contrast(1.02) to its plates, so the sheet does too"""
    from PIL import Image
    im = Image.open(f).convert('RGB')
    if engine == 'old' and contrast != 1:
        im = im.point([max(0, min(255, round((v / 255 - 0.5) * contrast * 255 + 127.5))) for v in range(256)] * 3)
    W, H = im.size
    return im.crop((round(box[0] * W), round(box[1] * H), round(box[2] * W), round(box[3] * H)))


def board(title, rows, out, note='', width=2000, gap=10):
    """rows = [[(label, image), ...], ...]; every row fills the width, labels are small and neutral"""
    from PIL import Image, ImageDraw
    big, small, L = font(58, 'Bold'), font(36, 'Medium'), 56      # readable when the sheet is as wide as a phone
    lay, y = [], 112
    for r in rows:
        k = (width - gap * (len(r) + 1)) / sum(im.width / im.height for _, im in r)
        x = gap
        for label, im in r:
            w = round(k * im.width / im.height)
            lay.append((x, y, label, im.resize((w, round(k)), Image.LANCZOS)))
            x += w + gap
        y += round(k) + L + gap
    lines, f32 = [], font(32, 'Regular')
    for w in note.split():
        if lines and f32.getlength(f'{lines[-1]} {w}') < width - 4 * gap:
            lines[-1] += f' {w}'
        else:
            lines.append(w)
    S = Image.new('RGB', (width, y + (44 * len(lines) + 16 if note else 6)), NAVY)
    D = ImageDraw.Draw(S)
    D.text((gap + 6, 24), title, font=big, fill='#FFFFFF')
    for x, y0, label, im in lay:
        D.text((x + 6, y0 + 8), label, font=small, fill=INK)
        S.paste(im, (x, y0 + L))
    for i, l in enumerate(lines):
        D.text((gap + 6, y + 8 + 44 * i), l, font=f32, fill='#AEB8CC')
    pathlib.Path(out).parent.mkdir(parents=True, exist_ok=True)
    S.save(out, quality=92)
    print(out, S.size)


# rows of a sheet: (cell, label, box); 'old' above 'new' with the same box
SHEETS = {
    'players': ('Players: same moment, same camera', [
        [('old', 'body-o', 'Old', (0, 0.02, 1, 0.98)), ('new', 'body-o', 'New', (0, 0.02, 1, 0.98)), ('old', 'body-x', 'Old', (0, 0.02, 1, 0.98)), ('new', 'body-x', 'New', (0, 0.02, 1, 0.98))],
        [('old', 'face', 'Old', (0.05, 0.27, 0.95, 0.69)), ('new', 'face', 'New', (0.05, 0.27, 0.95, 0.69)), ('old', 'hand', 'Old', (0.03, 0.46, 0.97, 0.9)), ('new', 'hand', 'New', (0.03, 0.46, 0.97, 0.9))],
        [('old', f'p{i}', f'Old, attacker {i}', (0.06, 0.03, 0.94, 0.97)) for i in range(1, 6)], [('new', f'p{i}', f'New, attacker {i}', (0.06, 0.03, 0.94, 0.97)) for i in range(1, 6)]]),
    'movement': ('Movement: eight moments of the same plays', [
        [(e, c, f'{"Old" if e == "old" else "New"}, {t}', (0, 0.1, 1, 0.86)) for c, t in L] for L in ((('dribble', 'dribble'), ('crossover', 'crossover'), ('screen', 'screen contact'), ('closeout', 'closeout')), (('shot', 'shot'), ('landing', 'landing'), ('catch', 'catch'), ('finish', 'finish')))
        for e in ('old', 'new')]),
    'court': ('Court and materials', [[(e, c, f'{"Old" if e == "old" else "New"}, {t}', (0, 0, 1, 1)) for c, t in (('wide', 'half court'), ('floor', 'floor close'), ('basket', 'basket'), ('hall', 'the hall'))] for e in ('old', 'new')]),
    'light': ('Light: the same picture', [[('old', c, 'Old', (0, 0, 1, 1)), ('new', c, 'New, Signature', (0, 0, 1, 1)), ('new', c + '@cinematic3d', 'New, Cinematic', (0, 0, 1, 1)), ('new', c + '@tacticalPro', 'New, Tactical', (0, 0, 1, 1))] for c in ('light-close', 'light-wide')]),
    'graphics': ('Tactical graphics: the same idea', [[(e, c, f'{"Old" if e == "old" else "New"}, {t}', (0, 0, 1, 1)) for c, t in (('who', 'ball and defender'), ('route', 'roll to the rim'), ('help', 'help'), ('read', 'the read'))] for e in ('old', 'new')]),
    'effects': ('Effects: the same moment', [[(e, c, f'{"Old" if e == "old" else "New"}, {t}', (0, 0, 1, 1)) for c, t in (('trail', 'ball in the air'), ('impact', 'screen contact'), ('free', 'free player'), ('calm', 'attention'))] for e in ('old', 'new')]),
}


def need(rows):
    want = {}
    for r in rows:
        for e, c, *_ in r:
            if c not in want.setdefault(e, []):
                want[e].append(c)
    return want


def sheet(names, serve):
    names = list(SHEETS) + ['camera', 'type'] if not names or names == ['all'] else names
    D, have = cells(), {}
    for e, L in need([r for n in names if n in SHEETS for r in SHEETS[n][1]]).items():
        got = old_cells(L, D) if e == 'old' else new_cells(serve, L, D)
        have.update({(e, k): v for k, v in got.items()})
    for n in names:
        if n in SHEETS:
            title, rows = SHEETS[n]
            board(title, [[(label, picture(have[e, c], e, box)) for e, c, label, box in r] for r in rows], OUT / f'sheet_{n}.jpg')
        elif n == 'camera':
            sheet_camera(serve)
        elif n == 'type':
            sheet_type(serve)


def old_titles(pics):
    """titles of the old edit (E2ACinematic, theme and sizes of the last reels) over pictures of the old engine: {cell: (picture, title)}"""
    segs, titles, pick, out = [], [], {}, {}
    for i, (n, (pic, ti)) in enumerate(pics.items()):
        src = pathlib.Path(OLD) / 'public/cmp' / f'{pic.stem}.mp4'
        src.parent.mkdir(exist_ok=True)
        if not src.exists():
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-i', str(pic), '-t', '1', '-r', '30', '-vf', 'scale=in_range=full:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-crf', '8', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', str(src)], check=True)
        segs.append({'type': 'plate', 'from': 2 * i, 'to': 2 * i + 2, 'src': f'cmp/{src.name}', 'srcFrom': 0, 'freeze': True, 'grade': 0.02})
        titles.append({'from': 2 * i, 'to': 2 * i + 2, 'y': 120, **ti})
        out[n] = cached('oldtitle', n, [ti, pic.name])
        pick[60 * i + 36] = out[n]
    P = {'fps': 30, 'duration': 2 * len(pics), 'segs': segs, 'titles': titles, 'subsV4': [], 'chips': [], 'trails': [], 'marks': [], 'previewAll': True, 'subY': 1450, 'typo': 'B',
         'theme': {'accent': GOLD, 'bg0': '#12264D', 'bg1': NAVY, 'bg2': '#060E20', 'stroke': '201,162,77', 'rule': GOLD}}
    render(OLD, 'E2ACinematic', P, pick, tag='old titles')
    return out


TYPE = (('type-hook', 'the promise'), ('type-chapter', 'chapter'), ('type-label', 'a player'), ('type-floor', 'the floor'))


def type_old(D):
    old = old_cells([c for c, _ in TYPE], D)
    old.update(old_titles({c: (old[c], D[c]['title']) for c, _ in TYPE if 'title' in D[c]}))
    return old


def type_new(serve, D):
    """titles of the new engine: one short edit, one shot per title"""
    shots, layers, pick, new = [], [], {}, {}
    for i, (c, _) in enumerate(TYPE):
        x = D[c]
        sp = new_spec({'play': x['play'], 'seconds': 2.5, 'time': [[0, x['t']], [2.5, x['t']]], 'camera': [{'at': 0, 'rig': x['cam']}]}, intel=intel(x['play']))
        for k in ('floor', 'fx'):
            if x.get(k):
                sp[k] = [dict(q, args=dict(q['args'], **{'from': 0.1, 'to': 9})) for q in x[k]]
        shots.append(sp)
        if 'layer' in x:
            layers.append(dict(x['layer'], t0=2.5 * i + 0.1, t1=2.5 * i + 2.45))
        new[c] = cached('new', c, [{k: v for k, v in x.items() if not k.startswith('old') and k != 'title'}, bundle_key(serve), 'edit'])
        pick[75 * i + 60] = new[c]
    render(serve, 'Gev2Edit', {'format': 'reel', 'fps': 30, 'tier': 'PRODUCTION', 'shots': shots, 'layers': layers}, pick, tag='new titles')
    return new


def sheet_type(serve):
    D = cells()
    old, new = type_old(D), type_new(serve, D)
    board('Typography: the same words', [[(f'{w}, {t}', picture(P[c], e, contrast=1 if 'title' in D[c] else 1.02)) for c, t in TYPE] for w, e, P in (('Old', 'old', old), ('New', 'new', new))], OUT / 'sheet_type.jpg')


def sheet_camera(serve, plays_=('gev2-spain', 'gev2-hammer', 'gev2-rotation')):
    """both rows are pictures of the new engine: only the camera is different"""
    M = {pid: camera_moments(pid) for pid in plays_}
    D = {f'{pid}-{i}-{w}': C(pid, m['t'], m[w]) for pid, L in M.items() for i, m in enumerate(L) for w in ('old', 'smart')}
    P = new_cells(serve, list(D), D, size=(720, 1280))
    word = {'action': 'the action', 'detail': 'the detail', 'payoff': 'the finish'}
    rows = [[(f"{w}, {word[m['beat']]}", picture(P[f'{pid}-{i}-{k}'], 'new')) for w, k in (('Old', 'old'), ('Smart', 'smart')) for i, m in enumerate(L)] for pid, L in M.items()]
    board('Camera: automatic framing, old rule and smart camera', rows, OUT / 'sheet_camera.jpg', 'All pictures come from the new engine, so only the camera differs. Old: rule of the last zone reel, everybody who matters and the rim in one frame.')


def old_part(name):
    """the part of a path that the old engine draws"""
    p = dict(path(name), seconds=PLATES[name]['seconds'])
    if 'on' in PLATES[name]:
        p.update(time=PLATES[name]['time'], camera=PLATES[name]['camera'])
    return p


def stale(name):
    """True when the old pictures show another version of the play, another time or camera than now (new.json beside them says what they were made from)"""
    f = SEQ / f'old-{name}' / 'new.json'
    if not f.exists():
        return False
    was, now = json.loads(f.read_text()), json.loads(json.dumps(new_spec(old_part(name))))
    return any(was['play'].get(k) != now['play'].get(k) for k in ('players', 'tracks', 'ball', 'duration')) or any(was.get(k) != now.get(k) for k in ('time', 'camera'))


def plates(names, every=0):
    """pictures of the old engine, all plates as shots of one episode, going on where it stopped; every = first only each n-th frame (enough for a contact sheet)"""
    names, shots, at, files, P = names or list(PLATES), [], 0, {}, {}
    for name in names:
        p, d = old_part(name), SEQ / f'old-{name}'
        if stale(name):
            print(f'{name}: the play, its time or the camera has changed: all old pictures again', flush=True)
            for x in d.glob('*.jpg'):
                x.unlink()
        d.mkdir(parents=True, exist_ok=True)
        n = round(p['seconds'] * 30)
        shots.append({**{k: p[k] for k in ('play', 'time', 'camera')}, 'empty': p.get('empty'), 'seconds': (n + 3) / 30, 'ov3': p.get('old', []), 'screen': p.get('old_screen', [])})
        files.update({at + f: d / f'{f:04d}.jpg' for f in range(n)})
        P[name] = (p, d, n)
        at += n + 3
        (d / 'new.json').write_text(json.dumps(new_spec(p), indent=1))
    first = {f: x for f, x in files.items() if every and int(x.stem) % every == 0}
    log = (render(OLD, 'Tactical3D', old_episode(shots), first, tag='old plates, first') if first else []) + render(OLD, 'Tactical3D', old_episode(shots), files, tag='old plates')
    s = [float(l.split(': ')[1].split(' s/frame')[0]) for l in log if 's/frame' in l]
    for name, (p, d, n) in P.items():
        have = sum((d / f'{f:04d}.jpg').exists() for f in range(n))
        old = json.loads((d / 'README.json').read_text()) if (d / 'README.json').exists() else {}
        (d / 'README.json').write_text(json.dumps({
            'what': f"old engine (Tactical3D, V3.3, look2 of the last reels), {p['what']}", 'play': p['play'], 'fps': 30, 'frames': n, 'size': [1080, 1920], 'time': p['time'], 'camera': p['camera'],
            'use': {'still': f'gev2/seq/old-{name}/####.jpg', 'stillN': n, 'duration': p['seconds'], 'note': 'frame k shows clip second k/30; new.json has the same play, time map and camera keys for the new engine'},
            'seconds_per_frame': (round(sum(s) / len(s), 2) if s else old.get('seconds_per_frame')), 'settings': LOOK2, 'env': 'game', 'made_by': 'python3 tools/gev2/compare.py plates ' + name}, indent=1))
        print(f'{d}: {have} of {n} frames')


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('cmd'), a.add_argument('names', nargs='*'), a.add_argument('--serve', default='/tmp/gev2/bundle/compare'), a.add_argument('--every', type=int, default=0)
    a = a.parse_args()
    if a.cmd == 'plates':
        plates(a.names, a.every)
    elif a.cmd == 'sheet':
        sheet(a.names, a.serve)
    elif a.cmd == 'old-bundle':
        old_bundle(*a.names[:1])
    elif a.cmd in ('old-cells', 'new-cells'):
        print(json.dumps({k: str(v) for k, v in (old_cells(a.names or list(cells())) if a.cmd == 'old-cells' else new_cells(a.serve, a.names or list(cells()))).items()}, indent=1))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
