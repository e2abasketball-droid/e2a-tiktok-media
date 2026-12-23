#!/usr/bin/env python3
"""The engine of today's videos (Tactical3D, V3.3 athletes, look2) against Graphics Engine V2: same play, same second, same camera.

  python3 tools/gev2/compare.py old-bundle                       newest production source of the old engine -> $GEV2_OLD (default /tmp/gev2/bundle/old-prod)
  python3 tools/gev2/compare.py plates [name ...]                picture sequences of the old engine for edits (/tmp/gev2/seq/old-<name>/####.jpg, README.json, new.json)
  python3 tools/gev2/compare.py sheet <name> [--serve <bundle>]  players movement court light camera graphics effects type (or: all)
  python3 tools/gev2/compare.py numbers                          bodies, ball, framing of both engines on the five plays (no lock)

Old engine at its best: the settings of the last reels (THE LAST MAN V002, ZONE OVERLOAD, 20-21 Dec 2026): `look2` with sport2 lights, premium athletes, ambient
occlusion, 1.5x supersampling, ACES at 0.97, fog 44-120; V3.3 bodies with every fix the plays ask for (`v33legs` too); its own vignette and the 1.02 contrast of
its edit. The pictures are rendered with the same orbit keys (`src/t3d/camera3d.ts` is shared by both engines). Every picture is cached by its description."""
import argparse, hashlib, json, os, pathlib, subprocess, sys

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
def old_episode(shots, env='game', look=LOOK2, **more):
    """shots = [{play, seconds, time: [[clip, play], ...], camera, ov3?, screen?}] in the format of the production generators (lm2_lib.episode)."""
    at, out, plays = 0.0, [], {}
    for i, s in enumerate(shots):
        plays[s['play']] = dict(play(s['play']), look2=look)
        out.append({'id': f's{i}', 'at': r3(at), 'name': f's{i}', 'play': s['play'], 'remap': [[r3(a), r3(b)] for a, b in s['time']], 'camera': s['camera'],
                    'ov3': s.get('ov3', []), 'screen': s.get('screen', []), 'sfx': []})
        at += s['seconds']
    ep = {'id': 'compare', 'title': 'compare', 'fps': 30, 'voice': 'lm/silence.mp3', 'tail': 0.0, 'autoSfx': False, 'pinV2': True, 'env': env, 'athleteRenderer': 'v33',
          'subtitleStyle': 'white', 'noSubtitles': True, 'words': [{'text': '', 'start': 0.0, 'end': r3(at)}], 'subtitleGroups': [1], 'subtitleHide': [[0.0, r3(at)]],
          'keywords': [], 'gradeBottom': 0.1, 'stableOvKeys': True, 'shots': out, 'plays': plays, 'look2': look, **more}
    return {'episode': ep}


def render(serve, comp, props, pick, scale=1.0, budget=75, tag='job'):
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


PLATES = {
    'spain-wide': {'play': 'gev2-spain', 'seconds': 2.0, 'time': [[0, 1.95], [2, 3.7]], 'what': 'the two screens (contacts at 2.34 and 3.08), elevated camera, basket up',
                   'camera': [{'at': 0, 'rig': orbit([-0.45, 6.6, 0.9], 13.4, 57, 18, 36)}, {'at': 2, 'rig': orbit([-1.55, 6.1, 0.9], 12.9, 57, 12, 36), 'ease': 'inOut'}]},
    'iso-close': {'play': 'gev2-iso', 'seconds': 2.0, 'time': [[0, 1.35], [2, 3.25]], 'what': 'attack, crossover (2.29) and first defender beaten (3.06), medium camera from the side',
                  'camera': [{'at': 0, 'rig': orbit(pair(['O2', 'X2']), 7.0, 75, 118, 36)}, {'at': 2, 'rig': orbit(pair(['O2', 'X2']), 6.7, 75, 110, 36), 'ease': 'inOut'}]},
}


def new_spec(p, style='signatureV2', **more):
    return {'anim': f"gev2/anim/{p['play']}.anim.json", 'play': play(p['play']), 'style': style, 'tier': 'PRODUCTION', 'fps': 30, 'duration': p['seconds'], 'time': p['time'], 'camera': p['camera'], **more}


def plates(names):
    for name in names or PLATES:
        p, d = PLATES[name], SEQ / f'old-{name}'
        d.mkdir(parents=True, exist_ok=True)
        n = round(p['seconds'] * 30)
        log = render(OLD, 'Tactical3D', old_episode([dict(p, seconds=p['seconds'] + 0.1)]), {f: d / f'{f:04d}.jpg' for f in range(n)}, tag=f'old-{name}')
        s = [float(l.split(': ')[1].split(' s/frame')[0]) for l in log if 's/frame' in l]
        spec = new_spec(p)
        (d / 'new.json').write_text(json.dumps(spec, indent=1))
        old = json.loads((d / 'README.json').read_text()) if (d / 'README.json').exists() else {}
        (d / 'README.json').write_text(json.dumps({
            'what': f"old engine (Tactical3D, V3.3, look2 of the last reels), {p['what']}", 'play': p['play'], 'fps': 30, 'frames': n, 'size': [1080, 1920], 'time': p['time'], 'camera': p['camera'],
            'use': {'still': f'gev2/seq/old-{name}/####.jpg', 'stillN': n, 'duration': p['seconds'], 'note': 'frame k shows clip second k/30; new.json has the same play, time map and camera keys for the new engine'},
            'seconds_per_frame': (round(sum(s) / len(s), 2) if s else old.get('seconds_per_frame')), 'settings': LOOK2, 'env': 'game', 'made_by': 'python3 tools/gev2/compare.py plates ' + name}, indent=1))
        print(f'{d}: {n} frames', f'{sum(s) / len(s):.2f} s/frame' if s else 'there already')


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('cmd'), a.add_argument('names', nargs='*'), a.add_argument('--serve', default='/tmp/gev2/bundle/compare')
    a = a.parse_args()
    if a.cmd == 'plates':
        plates(a.names)


if __name__ == '__main__':
    main()
