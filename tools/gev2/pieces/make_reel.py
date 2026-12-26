#!/usr/bin/env python3
"""A whole reel from its story file with one command: bodies, sound, edit, look, bundle, film and the final check.
Start the same command again after a stop or a change: what is finished and still right is not done twice.

  python3 tools/gev2/pieces/make_reel.py story.json --voice take.flac --out /tmp/reel                          quick look (PREVIEW, half size)
  python3 tools/gev2/pieces/make_reel.py story.json --voice take.flac --out /tmp/reel --profile PRODUCTION     the file to publish
  python3 tools/gev2/pieces/make_reel.py story.json --voice take.flac --out /tmp/reel --until edit             everything but the drawing: look at stills first
More: --plays DIR (plays that win over the ones of the repository), --anim DIR (bodies that exist already), --end NAME (last card), --look none, and after `--` anything gev2-export.mjs takes.
The format of the story: docs/graphics-engine-v2/kit/LECTURAS.md. No voice is generated and nothing is published."""
import argparse, glob, hashlib, json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools')]
from gev2.pieces import reads  # noqa: E402

PLAYS = os.path.join(ROOT, 'template', 'tactical', 'plays')
STEPS = ('bodies', 'sound', 'edit', 'bundle', 'film', 'check')
NAMES = {'bodies': 'Cuerpos', 'sound': 'Sonido', 'edit': 'Montaje', 'bundle': 'Paquete', 'film': 'Dibujo', 'check': 'Control final'}


def sha(*paths):
    """one mark for the contents of files and folders (code only: no __pycache__)"""
    h = hashlib.sha256()
    for p in paths:
        for f in sorted(x for x in glob.glob(p + '/**', recursive=True) if os.path.isfile(x) and '__pycache__' not in x) if os.path.isdir(p) else [p]:
            h.update(os.path.basename(f).encode())
            with open(f, 'rb') as o:
                h.update(hashlib.sha256(o.read()).digest())
    return h.hexdigest()[:20]


class Reel:
    def __init__(self, a, extra):
        self.a, self.extra, self.out = a, extra, os.path.abspath(a.out)
        os.makedirs(f'{self.out}/log', exist_ok=True)
        self.note = f'{self.out}/state.json'
        self.done = json.load(open(self.note)) if os.path.exists(self.note) else {}
        self.story, _ = reads.load(a.story)
        self.ids = [r['play'] for r in self.story['reads']]
        self.flip = self.ids[0].endswith('-flip')
        self.anim = os.path.abspath(a.anim) if a.anim else f'{self.out}/anim'
        self.plays = os.path.abspath(a.plays) if a.plays else None
        self.name = f"{self.out}/{self.story['id']}{'-' + a.end if a.end else ''}-{a.profile}.mp4"
        self.took = {}

    def play(self, i):
        own = self.plays and f'{self.plays}/{i}.json'
        return own if own and os.path.exists(own) else f'{PLAYS}/{i}.json'

    def run(self, step, cmd, ok=(0,), cwd=ROOT, **env):
        """one tool; everything it says goes to log/<step>.txt, only a failure is shown"""
        with open(f'{self.out}/log/{step}.txt', 'a') as log:
            log.write(f"\n$ {' '.join(map(str, cmd))}\n")
            log.flush()
            r = subprocess.run([str(c) for c in cmd], cwd=cwd, stdout=log, stderr=subprocess.STDOUT, env={**os.environ, **env})
        if r.returncode not in ok:
            sys.exit(f"{step}: `{os.path.basename(str(cmd[1]))}` stopped with {r.returncode}\n" + open(f'{self.out}/log/{step}.txt').read()[-1500:])
        return r.returncode

    def fresh(self, step, key, *files):
        return self.done.get(step, {}).get('key') == key and all(os.path.exists(f) for f in files)

    def keep(self, step, key, t0):
        self.took[step] = time.time() - t0
        self.done[step] = {'key': key, 'seconds': round(self.took[step], 1)}
        with open(self.note, 'w') as f:
            json.dump(self.done, f, indent=1)

    # ---- the steps, in this order
    def bodies(self):
        """what the ten men do in every frame; with `flip` the plays go to the other side afterwards"""
        T, base = f'{ROOT}/tools/gev2', [i[:-5] if self.flip else i for i in self.ids]
        need = [i for i in base if not (self.a.anim and os.path.exists(f'{self.anim}/{i}.anim.json'))]
        key = sha(*[self.play(i) for i in base], f'{T}/motion', f'{T}/ball', f'{T}/bodies.py')
        if need and not self.fresh('bodies', key, *[f'{self.anim}/{i}.anim.json' for i in need]):
            t0 = time.time()
            self.run('bodies', [sys.executable, f'{T}/bodies.py', *[self.play(i) for i in need], '--out', self.anim, '--jobs', 3], GEV2_ARMSWING=os.environ.get('GEV2_ARMSWING', '1'))
            self.keep('bodies', key, t0)
        if self.flip:
            src, self.anim = self.anim, f'{self.out}/anim_flip'
            k = sha(*[f'{src}/{i}.anim.json' for i in base], f'{T}/motion/flip.py')
            if not self.fresh('flip', k, *[f'{self.anim}/{i}.anim.json' for i in self.ids]):
                t0 = time.time()
                self.run('bodies', [sys.executable, f'{T}/motion/flip.py', *base, '--anim', src, *(['--plays', self.plays] if self.plays else []), '--out', self.anim])
                self.keep('flip', k, t0)
                self.took['bodies'] = self.took.get('bodies', 0) + self.took['flip']
            self.plays = f'{self.anim}/plays'
        self.mark = sha(*[f'{self.anim}/{i}.anim.json' for i in self.ids], *[self.play(i) for i in self.ids])

    def tool(self, name, *more):
        return [sys.executable, f'{HERE}/{name}', os.path.abspath(self.a.story), '--anim', self.anim, *(['--plays', self.plays] if self.plays else []), *more]

    def told(self):
        """the story with everything it is made of (its base and its words lie beside it)"""
        return hashlib.sha256(json.dumps(reads.load(self.a.story), sort_keys=True).encode()).hexdigest()[:20]

    def sound(self):
        A, key = f'{self.out}/audio', self.told() + self.mark + sha(self.a.voice, f'{HERE}/reads_audio.py')
        if self.fresh('sound', key, f'{A}/mix.wav'):
            return
        t0 = time.time()
        self.run('sound', self.tool('reads_audio.py', '--voice', os.path.abspath(self.a.voice), '--out', A))
        self.run('sound', [sys.executable, f'{ROOT}/tools/audio/e2a_audio_gate.py', '--events', f'{A}/sfx/events.resolved.json', '--music', f'{A}/bed.wav', '--mix', f'{A}/mix.wav'])
        self.keep('sound', key, t0)

    def edit(self):
        t0, more = time.time(), ['--end', self.a.end] if self.a.end else []
        self.run('edit', self.tool('reads.py', *more, '--mix', f'{self.out}/audio/mix.wav', '--out', f'{self.out}/story.json', '--srt', f'{self.out}/subtitles.srt'))
        self.spec = f'{self.out}/story.json'
        if self.a.look != 'none':
            self.run('edit', [sys.executable, f'{HERE}/upgrade.py', self.spec, f'{self.out}/edit.json', '--look', self.a.look])
            self.spec = f'{self.out}/edit.json'
        if self.a.profile == 'PREVIEW':                       # a quick look is quick in every shot: the `tiers` of the story are for the final film
            with open(self.spec) as f:
                e = json.load(f)
            for s in e['shots']:
                s.pop('tier', None)
            self.spec = f'{self.out}/edit.preview.json'
            with open(self.spec, 'w') as f:
                json.dump(e, f)
        self.keep('edit', sha(self.spec), t0)

    def bundle(self):
        key = self.mark + sha(f'{ROOT}/template/src/gev2', f'{ROOT}/template/public/gev2')
        if not self.fresh('bundle', key, f'{self.out}/bundle/index.html'):
            t0 = time.time()
            self.run('bundle', ['bash', 'scripts/gev2-bundle.sh', f'{self.out}/bundle'], cwd=f'{ROOT}/template', GEV2_ATHLETES='/none', GEV2_SEQ='/none', GEV2_ANIM=self.anim)
            self.keep('bundle', key, t0)

    def film(self):
        """drawn in short holds of the render lock; a frame is drawn again only when something in it has changed"""
        t0, key, dir_ = time.time(), self.done['bundle']['key'], self.name + '.frames'
        if self.done.get('film', {}).get('engine', key) != key and os.path.isdir(dir_):      # other bodies or other code: the old pictures show another film
            os.rename(dir_, f'{dir_}.old-{int(t0)}')
        self.done['film'] = {'engine': key}
        with open(self.note, 'w') as f:
            json.dump(self.done, f, indent=1)
        cmd = ['node', 'scripts/gev2-export.mjs', self.spec, self.name, '--preset', self.a.preset, '--profile', self.a.profile, '--serve', f'{self.out}/bundle', '--segment', 180, '--budget', 420, '--keep', *self.extra]
        if os.path.exists(self.name):
            os.remove(self.name)
        for n in range(60):
            if self.run('film', cmd, ok=range(256), cwd=f'{ROOT}/template') in (0,) and os.path.exists(self.name):
                break
            if n and (seen := len(glob.glob(f'{dir_}/f*.*'))) == last:      # noqa: F821 (set in the round before)
                sys.exit('film: no new picture in a whole round\n' + open(f'{self.out}/log/film.txt').read()[-1500:])
            last = len(glob.glob(f'{dir_}/f*.*'))
        else:
            sys.exit('film: not finished after 60 rounds')
        self.took['film'] = time.time() - t0
        self.done['film'] = {'engine': key, 'seconds': round(self.took['film'], 1)}
        with open(self.note, 'w') as f:
            json.dump(self.done, f, indent=1)

    def check(self):
        t0 = time.time()
        self.run('check', [sys.executable, f'{ROOT}/tools/gev2/qc/run.py', '--final', '--spec', self.spec, '--video', self.name, '--out', f'{self.out}/qc'], ok=(0, 1, 2), GEV2_ANIM=self.anim)
        self.keep('check', sha(self.name), t0)

    def report(self, until):
        """REEL.md, for the person who opens the folder"""
        L = [f"# {self.story['id']}", '', '| Paso | Tiempo |', '|---|---|'] + [f"| {NAMES[s]} | {'ya estaba hecho' if s not in self.took else '%d min %02d s' % divmod(round(self.took[s]), 60)} |" for s in STEPS[:STEPS.index(until) + 1]]
        if until == 'check':
            q = json.load(open(f'{self.out}/qc/qc.json'))
            L += ['', f"Película: `{os.path.basename(self.name)}` · subtítulos: `subtitles.srt` · montaje: `{os.path.basename(self.spec)}`", '', f"Control final: **{q['verdict']}** (detalle en `qc/qc.md`)", '', '| Juez | Resultado | Fallos | Avisos |', '|---|---|---|---|']
            L += [f"| {k} | {v['verdict']} | {v['FAIL']} | {v['WARN']} |" for k, v in q['judges'].items()]
            L += ['', f"Jueces que no han podido terminar: {', '.join(q['broken'])}"] if q['broken'] else []
            L += ['', 'El control no sustituye a mirar el vídeo entero en el móvil antes de publicarlo.']
        with open(f'{self.out}/REEL.md', 'w') as f:
            f.write('\n'.join(L) + '\n')
        print('\n'.join(L))


def main():
    argv, extra = sys.argv[1:], []
    if '--' in argv:
        argv, extra = argv[:argv.index('--')], argv[argv.index('--') + 1:]
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True, help='the finished take (never generated here)')
    ap.add_argument('--out', required=True, help='folder of this reel: everything is written there')
    ap.add_argument('--profile', default='PREVIEW', choices=('PREVIEW', 'PRODUCTION', 'ULTRA'))
    ap.add_argument('--preset', default='reel')
    ap.add_argument('--plays')
    ap.add_argument('--anim', help='folder with bodies that exist already; what is missing is baked into it')
    ap.add_argument('--end')
    ap.add_argument('--look', default='v3', help='a name of looks.json, or none')
    ap.add_argument('--until', default='check', choices=STEPS)
    a = ap.parse_args(argv)
    r = Reel(a, extra)
    for s in STEPS[:STEPS.index(a.until) + 1]:
        print(f'{time.strftime("%H:%M:%S")} {s}', flush=True)
        getattr(r, s)()
    r.report(a.until)


if __name__ == '__main__':
    main()
