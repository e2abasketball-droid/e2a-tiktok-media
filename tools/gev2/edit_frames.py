#!/usr/bin/env python3
"""Contact sheet of REAL frames of an edit (titles, effects and transitions included), in one hold of the render lock.
  python3 tools/gev2/edit_frames.py edit.json out.jpg --every 15 --serve <bundle>            one frame of every half second
  python3 tools/gev2/edit_frames.py edit.json out.jpg --frames 0,8,21-27 --cols 6 --full     these frames, final quality and size
The quick way to judge a cut: DEVELOPMENT tier at half size costs about 0.3 s per frame and 8 s to start. --keep <dir> keeps the frames."""
import argparse, json, pathlib, re, shutil, subprocess, sys, tempfile

from PIL import Image, ImageDraw, ImageFont

R = pathlib.Path(__file__).resolve().parents[2]


def frame_list(text, total):
    out = []
    for p in text.split(','):
        a, _, b = p.partition('-')
        out += range(int(a), int(b or a) + 1)
    return sorted({f for f in out if 0 <= f < total})


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('edit'), p.add_argument('out'), p.add_argument('--serve', default='/tmp/gev2/bundle/v2'), p.add_argument('--every', type=int, default=15), p.add_argument('--frames'), p.add_argument('--cols', type=int, default=8)
    p.add_argument('--width', type=int, default=2000, help='width of the sheet in px'), p.add_argument('--full', action='store_true', help='tier of the edit and full size'), p.add_argument('--keep')
    a = p.parse_args()
    E = json.load(open(a.edit))
    E.pop('audio', None)  # pictures only: the exporter finishes the sound, the browser would look for the file in the bundle
    if not a.full:
        E['px'], E['tier'] = 0.5, 'DEVELOPMENT'
        for s in E['shots']:
            s['tier'] = 'DEVELOPMENT'
    defaults = {m[1]: int(m[2]) for m in re.finditer(r'^  (\w+): \{frames: (\d+)', (R / 'template/src/gev2/edit/transitions.ts').read_text(), re.M)}
    tl = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '--input-type=module', '-e', "import {layout} from './src/gev2/edit/timeline.ts'; import fs from 'node:fs';"
                         'const [f, d] = process.argv.slice(1), E = JSON.parse(fs.readFileSync(f)), t = layout(E.shots, E.cuts, E.fps ?? 30, JSON.parse(d)); console.log(JSON.stringify({total: t.total, slots: t.slots}))',
                         str(pathlib.Path(a.edit).resolve()), json.dumps(defaults)], cwd=R / 'template', capture_output=True, text=True)
    if tl.returncode:
        sys.exit(tl.stderr[-1500:])
    T = json.loads(tl.stdout)
    fs = frame_list(a.frames, T['total']) if a.frames else list(range(0, T['total'], a.every))
    d = pathlib.Path(a.keep or tempfile.mkdtemp(prefix='gev2-frames-'))
    d.mkdir(parents=True, exist_ok=True)
    files = {f: d / f'f{f:05d}.jpg' for f in fs}
    for f in files.values():
        f.unlink(missing_ok=True)
    job = d / 'job.json'
    job.write_text(json.dumps({'serveUrl': a.serve, 'props': E, 'dir': str(d), 'ext': 'jpg', 'frames': 'jpeg', 'scale': 1, 'budget': 600, 'pick': {str(f): str(x) for f, x in files.items()}}))
    r = subprocess.run([str(R / 'tools/gev2/lock.sh'), 'node', 'scripts/gev2-export.mjs', '--worker', str(job)], cwd=R / 'template', capture_output=True, text=True)
    there = [f for f in fs if files[f].exists()]
    if len(there) < len(fs):
        print('\n'.join(l for l in (r.stdout + r.stderr).splitlines() if 'Detected' not in l)[-1500:], file=sys.stderr)
        if not there:
            sys.exit(1)
    cols = min(a.cols, len(there))
    w0, h0 = Image.open(files[there[0]]).size
    w, font = a.width // cols, ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
    h = round(h0 * w / w0)
    S = Image.new('RGB', (w * cols, (h + 20) * -(-len(there) // cols)), '#0B1C3D')
    D = ImageDraw.Draw(S)
    for i, f in enumerate(there):
        x, y = (i % cols) * w, (i // cols) * (h + 20)
        S.paste(Image.open(files[f]).convert('RGB').resize((w - 2, h), Image.LANCZOS), (x, y + 20))
        shot = max((s['i'] for s in T['slots'] if s['from'] <= f), default=0)
        D.text((x + 4, y + 1), f"{f / (E.get('fps') or 30):.2f} s  f{f}  shot {shot}", font=font, fill='#EBCB83')
    pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    S.save(a.out, quality=90)
    if not a.keep:
        shutil.rmtree(d)
    print(f"{a.out}: {len(there)} frames of {T['total']} ({T['total'] / (E.get('fps') or 30):.2f} s)")


if __name__ == '__main__':
    main()
