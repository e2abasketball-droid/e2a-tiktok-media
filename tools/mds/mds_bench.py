#!/usr/bin/env python3
"""MDS lab benchmark: Remotion (interpolate) vs Remotion + GSAP vs HyperFrames on the same 3-scene spec.

  python3 tools/mds/mds_bench.py setup                 # portrait frame + HyperFrames assets (fonts, gsap, logo) - not committed
  python3 tools/mds/mds_bench.py render a|b|c s1|s2|s3 out.mp4
  python3 tools/mds/mds_bench.py run [--out DIR] [--repeat 2]   # all 9 renders (x repeat), probes, determinism -> runs.json
  python3 tools/mds/mds_bench.py probe out.mp4 s1|s2|s3
  python3 tools/mds/mds_bench.py static                # LOC + edit test + versions -> static.json

Renders are serialised machine-wide with flock /tmp/mds-render.lock (Remotion through tools/mds/render.sh, HyperFrames
CLI wrapped here). HyperFrames always runs with telemetry disabled and the local headless shell; it never runs cloud,
publish, share, login or events commands. Spec: motion-system/benchmarks/SCENES_SPEC.md.
"""
import argparse, difflib, json, os, re, shutil, subprocess, sys, threading, time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
HF_DIR = ROOT / 'motion-system/lab/hyperframes'
HF_BIN = Path(os.environ.get('HF_BIN', '/home/user/hf-lab/node_modules/.bin/hyperframes'))
SHELL = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'
SOURCE_VIDEO = '/mnt/project-files/Video2_Alfred.MP4'
LOCK = os.environ.get('MDS_RENDER_LOCK', '/tmp/mds-render.lock')
COMP = {'a': 'MdsLabS{n}Remotion', 'b': 'MdsLabS{n}Gsap'}
TECH = {'a': 'remotion', 'b': 'remotion+gsap', 'c': 'hyperframes'}
# telemetry off + no background update / skills-refresh network checks (the CLI spawns a detached worker for those)
HF_ENV = {'HYPERFRAMES_NO_TELEMETRY': '1', 'DO_NOT_TRACK': '1', 'HYPERFRAMES_NO_UPDATE_CHECK': '1', 'HYPERFRAMES_SKIP_SKILLS': '1',
          'PRODUCER_HEADLESS_SHELL_PATH': SHELL}


# ------------------------------------------------------------------ setup
def setup():
    pub = ROOT / 'template/public/mds-lab'
    pub.mkdir(parents=True, exist_ok=True)
    por = pub / 'portrait.jpg'
    if not por.exists():
        full = Path('/tmp/mds-lab-full60.jpg')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SOURCE_VIDEO, '-vf', r"select=eq(n\,60)", '-frames:v', '1', '-q:v', '2', str(full)], check=True)
        from PIL import Image
        Image.open(full).crop((250, 690, 790, 1290)).save(por, quality=92)
    for s in ('s1', 's2', 's3'):
        a = HF_DIR / s / 'assets'
        (a / 'fonts').mkdir(parents=True, exist_ok=True)
        for f in (HF_DIR / '_shared').glob('e2a-lab.*'):
            shutil.copy(f, a)
        shutil.copy(ROOT / 'template/node_modules/gsap/dist/gsap.min.js', a)
        for f in (ROOT / 'template/public/fonts/e2a').glob('Barlow*.woff2'):
            shutil.copy(f, a / 'fonts')
    shutil.copy(ROOT / 'template/public/brand/e2a-logo-2026.png', HF_DIR / 's1/assets')
    shutil.copy(por, HF_DIR / 's1/assets/portrait.jpg')
    print('setup OK')


# ------------------------------------------------------------------ process-tree memory sampler
def _tree_rss_kb(pid):
    kids = {}
    for p in os.listdir('/proc'):
        if not p.isdigit():
            continue
        try:
            st = open(f'/proc/{p}/stat').read()
            ppid = int(st[st.rindex(')') + 2:].split()[1])
            kids.setdefault(ppid, []).append(int(p))
        except Exception:
            pass
    tot, todo = 0, [pid]
    while todo:
        q = todo.pop()
        try:
            for line in open(f'/proc/{q}/status'):
                if line.startswith('VmRSS:'):
                    tot += int(line.split()[1])
        except Exception:
            pass
        todo += kids.get(q, [])
    return tot


def run_measured(cmd, env=None, cwd=None):
    """Run cmd; return wall, peak tree RSS (sum of all descendants, sampled every 0.2 s), rc, tail of output."""
    t0 = time.time()
    p = subprocess.Popen(cmd, env={**os.environ, **(env or {})}, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    peak = [0]
    stop = threading.Event()

    def sample():
        while not stop.is_set():
            peak[0] = max(peak[0], _tree_rss_kb(p.pid))
            time.sleep(0.2)
    th = threading.Thread(target=sample, daemon=True)
    th.start()
    out = p.communicate()[0]
    stop.set(); th.join()
    return {'wall_s_incl_lock_wait': round(time.time() - t0, 2), 'tree_rss_peak_mb': round(peak[0] / 1024), 'rc': p.returncode, 'log_tail': out[-1500:]}


def render(tech, scene, out):
    out = Path(out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    n = scene[-1]
    if tech in COMP:
        r = run_measured([str(ROOT / 'tools/mds/render.sh'), COMP[tech].format(n=n), str(out)])
    else:
        cmd = ['flock', LOCK, '/usr/bin/time', '-f', 'MDS_RENDER wall=%e s peak_rss=%M KB', str(HF_BIN), 'render', '.', '-o', str(out),
               '--crf', '16', '--workers', '3', '--quiet']
        r = run_measured(cmd, env=HF_ENV, cwd=HF_DIR / scene)
    m = re.search(r'MDS_RENDER wall=([\d.]+) s peak_rss=(\d+) KB', r['log_tail'])
    r.update({'tech': TECH[tech], 'scene': scene, 'out': str(out),
              'wall_s': float(m.group(1)) if m else None, 'time_max_rss_mb': round(int(m.group(2)) / 1024) if m else None,
              'size_bytes': out.stat().st_size if out.exists() else None})
    if out.exists():
        r['ffprobe'] = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                                'stream=codec_name,profile,pix_fmt,width,height,r_frame_rate,nb_frames', '-of', 'json', str(out)]).decode()
        r['ffprobe'] = json.loads(r['ffprobe'])['streams'][0]
        r['x264_opts'] = x264_opts(out)
        r['audio_streams'] = len(json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index', '-of', 'json', str(out)]).decode()).get('streams', []))
    return r


def x264_opts(path):
    data = Path(path).read_bytes()[:4_000_000]
    m = re.search(rb'x264 - core \d+[^\x00]*?options: ([^\x00]{0,900})', data)
    if not m:
        return None
    opts = m.group(1).decode(errors='replace')
    keep = {}
    for kv in opts.split():
        k, _, v = kv.partition('=')
        if k in ('crf', 'preset', 'subme', 'ref', 'bframes', 'me', 'rc', 'keyint', 'threads', 'deblock', 'psy_rd', 'aq'):
            keep[k] = v
    return keep


# ------------------------------------------------------------------ frame accuracy probes
def bezier(x1, y1, x2, y2):
    def bx(t, a, b): return ((1 - 3 * b + 3 * a) * t + (3 * b - 6 * a)) * t * t + 3 * a * t
    def f(x):
        if x <= 0: return 0.0
        if x >= 1: return 1.0
        lo, hi = 0.0, 1.0
        for _ in range(60):
            m = (lo + hi) / 2
            if bx(m, x1, x2) < x: lo = m
            else: hi = m
        return bx((lo + hi) / 2, y1, y2)
    return f


ENTER, MOVE = bezier(0.16, 1, 0.3, 1), bezier(0.65, 0, 0.35, 1)
k = lambda e, f, a, d: e(max(0.0, min(1.0, (f - a) / d)))
PROBES = {
    # scene: list of (frame, expected_x, measure kind)
    's1': [(f, 64 + 420 * k(ENTER, f, 14, 18), 'rule') for f in (17, 20, 26)],
    's2': [(f, 64 + 760 * 0.62 * k(ENTER, f, 20, 30), 'bar0') for f in (24, 30, 36)],
    's3': [(f, 1080 - 2380 * k(MOVE, f, 72, 30), 'panel_left') for f in (78, 80, 84)] +
          [(f, 1080 - 2380 * k(MOVE, f, 72, 30) + 1300, 'panel_right') for f in (92, 94, 98)],
}


def frame_rgb(path, n):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(path), '-vf', f'select=eq(n\\,{n})', '-frames:v', '1',
                                   '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    return np.frombuffer(raw, np.uint8).reshape(1920, 1080, 3).astype(np.float64)


def _edge(rows, x0, x1, bg, fg):
    """Sub-pixel x where the colour crosses 50 % between fg (left side) and bg (right side) inside [x0, x1): last pixel
    still past the midpoint + linear interpolation with its neighbour. Averaged over the rows. bg / fg are sampled in
    the same decoded frame, so encoder range / chroma differences cancel out."""
    mid = (bg + fg) / 2
    xs = []
    for r in rows:
        seg = (r[x0:x1] - mid) * np.sign(fg - bg)
        idx = np.where(seg > 0)[0]
        if not len(idx):
            continue
        i = idx.max()
        if i + 1 >= len(seg):
            xs.append(x0 + i + 1.0); continue
        a, b = seg[i], seg[i + 1]
        xs.append(x0 + i + 0.5 + a / (a - b))  # pixel centres at i + 0.5
    return float(np.mean(xs))


def measure(img, kind):
    """Sub-pixel edge position along a probe row (averaged over several rows)."""
    if kind == 'rule':      # gold rule (left) on navy (right), red channel
        rows = img[1011:1016, :, 0]
        return _edge(rows, 64, 700, rows[:, 900:1000].mean(), rows[:, 66:70].mean())
    if kind == 'bar0':      # white fill (left) over the hairline track (right), red channel
        rows = img[526:543, :, 0]
        return _edge(rows, 64, 824, rows[:, 812:820].mean(), rows[:, 68:74].mean())
    if kind == 'panel_left':  # navy (left) | gold (right), red channel: fg = navy side
        rows = img[1698:1703, :, 0]
        return _edge(rows, 0, 1080, rows[:, 1074:1078].mean(), rows[:, 0:4].mean())
    if kind == 'panel_right':  # gold (left) | white (right), blue channel
        rows = img[1698:1703, :, 2]
        return _edge(rows, 0, 1080, rows[:, 1074:1078].mean(), rows[:, 0:4].mean())
    raise ValueError(kind)


def probe(path, scene):
    res = []
    for f, exp, kind in PROBES[scene]:
        got = measure(frame_rgb(path, f), kind)
        res.append({'frame': f, 'probe': kind, 'expected_px': round(exp, 2), 'measured_px': round(got, 2), 'err_px': round(got - exp, 2)})
    return res


# ------------------------------------------------------------------ static metrics: LOC, edit test, versions
def loc(paths):
    n = 0
    for p in paths:
        incomment = False
        for line in Path(p).read_text().splitlines():
            s = line.strip()
            if not s:
                continue
            if s.startswith('<!--') and s.endswith('-->'):
                continue
            if s.startswith('/*'):
                incomment = not s.endswith('*/')
                continue
            if incomment:
                incomment = not s.endswith('*/')
                continue
            if s.startswith('//') or s.startswith('#'):
                continue
            n += 1
    return n


LAB = ROOT / 'template/src/mds/lab'
FILES = {
    'a': {s: [LAB / f'remotion/S{s[-1]}.tsx'] for s in ('s1', 's2', 's3')},
    'b': {s: [LAB / f'gsap/S{s[-1]}.tsx'] for s in ('s1', 's2', 's3')},
    'c': {s: [HF_DIR / s / 'index.html'] for s in ('s1', 's2', 's3')},
}
SHARED = {'a': [LAB / 'spec.ts'], 'b': [LAB / 'spec.ts'], 'c': [HF_DIR / '_shared/e2a-lab.js', HF_DIR / '_shared/e2a-lab.css']}

# Edit test on S2: (1) highlight bar gold -> deep gold, (2) bar fills + count-ups start 6 frames later.
EDITS = {
    'a': [("background: i === S2_HILITE ? C.gold : C.white", "background: i === S2_HILITE ? C.goldDeep : C.white"),
          ("const k = ramp(f, 20 + 4 * i, 30);", "const k = ramp(f, 26 + 4 * i, 30);")],
    'b': [("background: i === S2_HILITE ? C.gold : C.white", "background: i === S2_HILITE ? C.goldDeep : C.white"),
          ("duration: T(30), ...IN}, T(20 + 4 * i));", "duration: T(30), ...IN}, T(26 + 4 * i));")],
    'c': [(".s2-fill.hl { background: var(--gold); }", ".s2-fill.hl { background: var(--gold-deep); }"),
          ("{scaleX: 1, duration: T(30), ...IN}, T(20 + 4 * i))", "{scaleX: 1, duration: T(30), ...IN}, T(26 + 4 * i))"),
          ("onUpdate: () => (n.textContent = Math.round(c.v) + '%')}, T(20 + 4 * i));", "onUpdate: () => (n.textContent = Math.round(c.v) + '%')}, T(26 + 4 * i));")],
}


def edit_test():
    out = {}
    for t, edits in EDITS.items():
        src = FILES[t]['s2'][0].read_text()
        new = src
        for a, b in edits:
            assert a in new, (t, a)
            new = new.replace(a, b)
        diff = [l for l in difflib.unified_diff(src.splitlines(), new.splitlines(), n=0, lineterm='') if l.startswith(('+', '-')) and not l.startswith(('+++', '---'))]
        out[TECH[t]] = {'edits': len(edits), 'lines_changed': len([l for l in diff if l.startswith('+')]), 'files_touched': 1}
    return out


def versions():
    v = {}
    pj = json.loads((ROOT / 'template/package.json').read_text())
    deps = {**pj.get('dependencies', {}), **pj.get('devDependencies', {})}
    v['remotion'] = json.loads((ROOT / 'template/node_modules/remotion/package.json').read_text())['version']
    v['gsap'] = json.loads((ROOT / 'template/node_modules/gsap/package.json').read_text())['version']
    v['hyperframes'] = subprocess.check_output([str(HF_BIN), '--version'], env={**os.environ, **HF_ENV}, text=True).strip()
    v['node'] = subprocess.check_output(['node', '--version'], text=True).strip()
    v['ffmpeg'] = subprocess.check_output(['ffmpeg', '-version'], text=True).splitlines()[0]
    v['chrome_headless_shell'] = SHELL
    v['template_package_remotion_range'] = deps.get('remotion')
    return v


def static():
    r = {'versions': versions(), 'loc': {}, 'edit_test_s2': edit_test()}
    for t in ('a', 'b', 'c'):
        r['loc'][TECH[t]] = {s: loc(p) for s, p in FILES[t].items()}
        r['loc'][TECH[t]]['shared'] = loc(SHARED[t])
        r['loc'][TECH[t]]['total'] = sum(r['loc'][TECH[t]].values())
    return r


# ------------------------------------------------------------------ contact sheets
SHEET_FRAMES = {'s1': [6, 20, 34, 60, 166], 's2': [12, 28, 70, 120, 168], 's3': [14, 66, 80, 90, 150]}


def sheet(outdir, dest, redact_portrait=True):
    """Side-by-side stills per scene: rows = technologies, columns = frames. The S1 portrait (owner footage) is blurred in
    the copy committed to the public repo; the unblurred sheet stays in the mount folder."""
    from PIL import Image, ImageDraw, ImageFilter
    outdir, dest = Path(outdir), Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    W, H, pad, lab = 270, 480, 8, 150
    for sc, frs in SHEET_FRAMES.items():
        for redact in ([False, True] if sc == 's1' and redact_portrait else [False]):
            img = Image.new('RGB', (lab + len(frs) * (W + pad), 3 * (H + pad) + 40), (20, 20, 24))
            d = ImageDraw.Draw(img)
            for j, f in enumerate(frs):
                d.text((lab + j * (W + pad) + 6, 12), f'frame {f}', fill=(230, 230, 230))
            for i, name in enumerate(('remotion', 'remotion_gsap', 'hyperframes')):
                d.text((8, 40 + i * (H + pad) + H // 2), name.replace('_', '+'), fill=(230, 230, 230))
                for j, f in enumerate(frs):
                    a = frame_rgb(outdir / f'{sc}_{name}.mp4', f).astype(np.uint8)
                    im = Image.fromarray(a)
                    if redact:
                        box = (380, 360, 930, 971)
                        im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(28)), box[:2])
                    img.paste(im.resize((W, H), Image.LANCZOS), (lab + j * (W + pad), 40 + i * (H + pad)))
            out = dest / (f'{sc}-contact{"-redacted" if redact else ""}.jpg')
            img.save(out, quality=82)
            print('sheet', out)


# ------------------------------------------------------------------ full run
def run_all(outdir, repeat):
    sys.path.insert(0, str(ROOT / 'tools/mds'))
    from mds_determinism import compare
    outdir = Path(outdir)
    runs, probes, det = [], {}, {}
    for rep in range(1, repeat + 1):
        for t in ('a', 'b', 'c'):
            for s in ('s1', 's2', 's3'):
                name = f'{s}_{TECH[t].replace("+", "_")}' + ('' if rep == 1 else f'_run{rep}')
                r = render(t, s, outdir / f'{name}.mp4')
                r['run'] = rep
                print(json.dumps({k: r.get(k) for k in ('tech', 'scene', 'run', 'wall_s', 'tree_rss_peak_mb', 'time_max_rss_mb', 'size_bytes', 'rc')}), flush=True)
                runs.append(r)
    for t in ('a', 'b', 'c'):
        for s in ('s1', 's2', 's3'):
            base = outdir / f'{s}_{TECH[t].replace("+", "_")}.mp4'
            probes[f'{TECH[t]}/{s}'] = probe(base, s)
            if repeat > 1:
                det[f'{TECH[t]}/{s}'] = compare(str(base), str(base.with_name(base.stem + '_run2.mp4')))
    cross = {}
    for s in ('s1', 's2', 's3'):
        a, b, c = (outdir / f'{s}_{n}.mp4' for n in ('remotion', 'remotion_gsap', 'hyperframes'))
        cross[f'{s} remotion vs remotion+gsap'] = compare(str(a), str(b))
        cross[f'{s} remotion vs hyperframes'] = compare(str(a), str(c))
    res = {'runs': runs, 'probes': probes, 'determinism': det, 'cross_tech': cross}
    (outdir / 'runs.json').write_text(json.dumps(res, indent=1))
    return res


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    sp.add_parser('setup')
    r = sp.add_parser('render'); r.add_argument('tech', choices='abc'); r.add_argument('scene'); r.add_argument('out')
    p = sp.add_parser('probe'); p.add_argument('video'); p.add_argument('scene')
    a = sp.add_parser('run'); a.add_argument('--out', default='/tmp/mds-lab-bench'); a.add_argument('--repeat', type=int, default=2)
    st = sp.add_parser('static'); st.add_argument('--json')
    sh = sp.add_parser('sheet'); sh.add_argument('--out', default='/tmp/mds-lab-bench'); sh.add_argument('--dest', default=str(ROOT / 'motion-system/showcase/lab'))
    x = ap.parse_args()
    if x.cmd == 'setup': setup()
    elif x.cmd == 'render': print(json.dumps(render(x.tech, x.scene, x.out), indent=1))
    elif x.cmd == 'probe': print(json.dumps(probe(x.video, x.scene), indent=1))
    elif x.cmd == 'run': run_all(x.out, x.repeat); print('run OK')
    elif x.cmd == 'sheet': sheet(x.out, x.dest)
    elif x.cmd == 'static':
        r = static(); print(json.dumps(r, indent=1))
        if x.json: Path(x.json).write_text(json.dumps(r, indent=1))
