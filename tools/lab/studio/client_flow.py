#!/usr/bin/env python3
"""E2A Lab S2 / studio5: ONE end-to-end commercial demo flow, "a (fictional) club sends a coach request" -> delivery folder.

  python3 -I tools/lab/studio/client_flow.py tools/lab/studio/requests/s5_velmora_three.json --out DIR [--no-render] [--with-3d-stills]
  python3 -I tools/lab/studio/client_flow.py tools/lab/studio/requests/f2_velmora_detail.json --out DIR --no-render --stills [--plates brand3d]

Stages (each reuses an existing Lab tool; nothing re-implemented):
  1 request    e2a.lab.client_request/v1: club brand JSON (FICTIONAL, is_demo true) + the coach's words (input.text) + optional
               input.idea for the pipeline (situation id / play:IDs) when the text alone is not a pipeline idea + format
  2 identity   club_identity.py on the reference spec -> identity.json / IDENTITY.md (kits, fonts, court, palette, QC)
  3 pipeline   tools/lab/pipeline/run.py --until edit (idea -> play -> basketball gates -> script draft -> FormatReel props);
               2D formats only (iq | wrongright | three): cheap renders
  4 whitelabel whitelabel_format.py -> FormatReel props + `skin` (club palette, fonts, crest, name lower third, disclaimer) + QC
  5 render     FormatReel with skin (template/src/lab/formats/entry.tsx; formatskin: the studio5 fork was removed) under /tmp/lab/render.lock, concurrency 2, muted; the render
               time INSIDE the lock is measured (MEASURED line of the quote), lock wait reported apart
  6 qc         frames from the MP4: E2A-palette pixel ratio (must be < 0.1 %), size / duration / frames via ffprobe
  7 sheet      per-club identity sheet (Pillow: crest, palette, kits, fonts set in the real font files, video stills
               [+ 3D play still of LabClubIdentity with --with-3d-stills])
  8 quote      cost_estimator.client_quote: MEASURED (session-2 timings + this run) vs ASSUMPTION lines -> QUOTE.md / quote.json
  9 showcase   showcase.client_page -> showcase.html (video, stills, identity, measured costs, what is missing for a real club)
format2skin (2026-12-21): the 3D formats mind | detail | euro (composition Format2) are accepted too: stage 3 builds Format2
props (build_format2 via the pipeline), stage 4 adds the Format2 skin; NO video for them (3D plates cost ~1.5 s/frame): --stills
renders 3 Format2 STILLS (club lower third / overlay moment / end card) + 1 E2A baseline still of the same props, and runs the pixel
leak check on them (E2A must trip, skinned must pass). --plates placeholder (default: deterministic placeholder plates, proves the
composite) | e2a (real 3D plates, E2A court + kits: the plate gap stays visible and the leak check reports it) | brand3d (real 3D
plates re-skinned with the brand3d court / kits / crest, gen_format2_plates.py).
Writes DIR/CLIENT_FLOW.json + README.md. Exit 0 = delivered, 1 = a stage failed (report still written), 2 = bad request.
Never contacts anyone, never publishes, never generates voice (the quote only forecasts the credits).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(LAB))
TEMPLATE = os.path.join(REPO, 'template')
PUB = os.path.join(TEMPLATE, 'public')
sys.path.insert(0, HERE)
import club_identity as ci  # noqa: E402
import cost_estimator as ce  # noqa: E402
import showcase as sc  # noqa: E402
import whitelabel_format as wl  # noqa: E402

CHROME = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'
LOCK = '/tmp/lab/render.lock'
BUNDLE = '/tmp/lab/formats/bundle_skin'
REF_SPEC = os.path.join(LAB, 'factory', 'specs', 'p1-horns-two-reads.json')
FONT_FILE = {'Anton': 'anton.woff2', 'Inter': 'inter.woff2', 'Barlow Condensed': 'fonts/e2a/BarlowCondensed-800.woff2',
             'Barlow Semi Condensed': 'fonts/e2a/BarlowSemiCondensed-600.woff2', 'Archivo': 'fonts/e2a/Archivo-var.woff2',
             'Archivo Black': 'fonts/e2a/ArchivoBlack-400.woff2', 'Inter Tight': 'fonts/e2a/InterTight-var.woff2'}


def _abs(p):
    return p if os.path.isabs(p) else os.path.join(REPO, p)


def load_request(path):
    r = json.load(open(path))
    for k in ('request_id', 'club', 'input', 'format'):
        if k not in r:
            raise ValueError(f'request needs "{k}"')
    if r['format'] not in wl.FORMATS_2D + wl.FORMATS_3D:
        raise ValueError(f"format {r['format']!r}: the client flow handles {wl.FORMATS_2D + wl.FORMATS_3D}")
    if not (r['input'].get('text') or r['input'].get('idea')):
        raise ValueError('input needs "text" (coach words) and/or "idea"')
    brand = json.load(open(_abs(r['club']['brand_json'])))
    if not brand.get('is_demo', True):
        raise ValueError('client_flow.py is a demo flow: FICTIONAL brands only (is_demo true)')
    return r, brand


def bundle(out=BUNDLE, force=False):
    if force or not os.path.exists(os.path.join(out, 'index.html')):
        subprocess.run(['npx', 'remotion', 'bundle', 'src/lab/formats/entry.tsx', '--out-dir', out], cwd=TEMPLATE, check=True, capture_output=True)
    return out


def write_spans(target, props):
    """QC spans sidecar next to the club render (X.mp4 -> X.spans.json) = `spans.py derive --format formatreel` (keys = play ids)"""
    sys.path.insert(0, os.path.join(LAB, 'qc'))
    import spans as SP
    return SP.write_sidecar(target, props, 'formatreel')


def render(props, mp4, bdir, concurrency=2):
    """-> (rc, render_s inside the lock, lock_wait_s)"""
    os.makedirs('/tmp/lab', exist_ok=True)
    marker = mp4 + '.lockstart'
    t0 = time.time()
    inner = (f'date +%s.%N > "{marker}" && exec npx remotion render "{bdir}" FormatReel "{mp4}" --props="{props}" --gl=swangle '
             f'--concurrency={concurrency} --timeout=240000 --browser-executable={CHROME} --muted --log=error')
    rc = subprocess.run(['flock', LOCK, 'bash', '-c', inner], cwd=TEMPLATE).returncode
    t1 = time.time()
    start = float(open(marker).read()) if os.path.exists(marker) else t0
    if os.path.exists(marker):
        os.remove(marker)
    return rc, round(t1 - start, 1), round(start - t0, 1)


def probe(mp4):
    p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries',
                        'stream=width,height,nb_read_packets,r_frame_rate:format=duration', '-of', 'json', mp4], capture_output=True, text=True)
    j = json.loads(p.stdout)
    s = j['streams'][0]
    return {'width': s['width'], 'height': s['height'], 'frames': int(s['nb_read_packets']), 'duration_s': round(float(j['format']['duration']), 2),
            'size_mb': round(os.path.getsize(mp4) / 1e6, 2)}


def frame_at(mp4, t, png):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', mp4, '-frames:v', '1', png], check=True)
    return png


def font(fam, size):
    f = ImageFont.truetype(os.path.join(PUB, FONT_FILE.get(fam, 'inter.woff2')), size)
    try:
        f.set_variation_by_name('Bold')
    except Exception:
        pass
    return f


def identity_card(out_jpg, brand, ident, rep, stills, crest, still3d=None):
    """per-club identity sheet (no render needed except the optional 3D still)"""
    sk = rep['skin']
    W, H = 2000, 1000
    im = Image.new('RGB', (W, H), '#F6F5F2')
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 190], fill=sk['bgDeep'])
    d.rectangle([0, 190, W, 202], fill=sk['accent'])
    x = 40
    if crest and os.path.exists(os.path.join(PUB, crest)):
        c = Image.open(os.path.join(PUB, crest)).convert('RGBA').resize((140, 140))
        im.paste(c, (40, 25), c)
        x = 200
    d.text((x, 34), brand['name'].upper(), font=font(ident['fonts']['display'], 58), fill=sk['ink'])
    d.text((x, 122), f"{rep['disclaimer']}  ·  identity sheet  ·  {ident['layout']} family", font=font('Inter', 26), fill='#FFFFFF')
    y = 232
    d.text((40, y), 'PALETTE (white-label 2D reel)', font=font('Inter', 24), fill='#17191D')
    for i, (n, c) in enumerate((('page', sk['bgDeep']), ('court', sk['board']['primary']), ('accent', sk['accent']), ('panel', sk['panelHex']),
                                ('defence', sk['board']['defence']), ('error (defence only)', sk['error']))):
        xx = 40 + i * 140
        d.rectangle([xx, y + 40, xx + 120, y + 120], fill=c, outline='#999999')
        d.text((xx, y + 126), n, font=font('Inter', 17), fill='#17191D')
        d.text((xx, y + 148), c, font=font('Inter', 16), fill='#5E636B')
    k = ident['kits']
    y2 = y + 200
    d.text((40, y2), 'KITS (3D identity, club_identity.py)', font=font('Inter', 24), fill='#17191D')
    for i, (n, c) in enumerate((('home jersey', k['O']['jersey']), ('home shorts', k['O']['shorts']), ('trim', k['O']['trim']), ('number', k['O']['number']),
                                ('guest jersey', k['X']['jersey']), ('3D ring', ident['graphics']['overlay_accent']))):
        xx = 40 + i * 140
        d.rectangle([xx, y2 + 40, xx + 120, y2 + 110], fill=c, outline='#999999')
        d.text((xx, y2 + 116), n, font=font('Inter', 17), fill='#17191D')
    y3 = y2 + 180
    d.text((40, y3), 'TYPOGRAPHY (bundled fonts)', font=font('Inter', 24), fill='#17191D')
    d.text((40, y3 + 40), f"{ident['fonts']['display']}: WHAT WOULD YOU DO?", font=font(ident['fonts']['display'], 38), fill='#17191D')
    d.text((40, y3 + 110), f"{ident['fonts']['body']}: The low man helps, the corner is open.", font=font(ident['fonts']['body'], 32), fill='#17191D')
    d.text((40, y3 + 170), f"court {ident['court']['floor']} · scoreboard {ident['scoreboard']} · transition {ident['transition']['style']} · "
                           f"identity QC {ident['status']} · white-label QC {rep['status']}", font=font('Inter', 20), fill='#5E636B')
    # stills column (right)
    shots = list(stills) + ([('3D identity (LabClubIdentity still)', still3d)] if still3d and os.path.exists(still3d) else [])
    tw, th = 252, 448
    for i, (lab, p) in enumerate(shots[:4]):
        xx = 880 + i * (tw + 24)
        if xx + tw > W:
            break
        im.paste(Image.open(p).convert('RGB').resize((tw, th), Image.LANCZOS), (xx, 240))
        d.text((xx, 240 + th + 8), lab[:30], font=font('Inter', 16), fill='#5E636B')
    d.text((40, H - 50), 'FICTIONAL brand: generated name, colours and crest; not a real club. Lab prototype, not an offer.', font=font('Inter', 20), fill='#5E636B')
    im.save(out_jpg, quality=88)
    return out_jpg


def f2_frames(P):
    """3 informative Format2 frames: club lower third, the first overlay moment outside slow motion / layer fades, the end card"""
    fps = 30
    lt = P['skin']['club'].get('lowerThird')
    picks = [('club lower third', int(((lt['t0'] + lt['t1']) / 2) * fps) if lt else 30)]
    for o in sorted(P['overlays'], key=lambda o: o['t0']):
        f = int(((o['t0'] + o['t1']) / 2) * fps)
        s = next((x for x in P['segs'] if x['t0'] <= f / fps < x['t1']), None)
        if s and not s.get('slow'):
            picks.append(('overlay ' + str(o.get('label') or o['kind']).split(' ')[0].lower(), f))
            break
    end = [c for c in P.get('cards', []) if c['type'] == 'end']
    picks.append(('end card', int((end[0]['t0'] + 1.0) * fps) if end else int(P['duration'] * fps) - 15))
    return picks


def f2_stills(src, P, out, plates='placeholder', brand=None, crest=None):
    """Format2 stills of the skinned props + 1 E2A baseline of the SAME props (no skin) and the pixel leak check on each"""
    sys.path.insert(0, os.path.join(LAB, 'formats'))
    import format2_fixture as fx
    picks = f2_frames(P)
    base_f = picks[1][1] if len(picks) > 2 else picks[0][1]
    real = None
    info = {'plates': plates}
    if plates in ('e2a', 'brand3d'):
        import gen_format2_plates as gp
        frames = sorted({f for _, f in picks})
        pdir = os.path.join(out, f'plates_{plates}')
        info['plate_render'] = gp.render(P, frames, pdir, brand if plates == 'brand3d' else None, crest if plates == 'brand3d' else None)
        real = {'club': pdir}
        if plates == 'e2a':
            real['e2a'] = pdir
        else:
            edir = os.path.join(out, 'plates_e2a')
            info['plate_render_e2a_baseline'] = gp.render(P, [base_f], edir)
            real['e2a'] = edir
    sdir = os.path.join(out, '_stills')
    res = fx.stills({'club': P, 'e2a': src}, [('club', f) for _, f in picks] + [('e2a', base_f)], sdir, real, extra=[crest] if crest else ())
    stills = []
    for (lab, f) in picks:
        dst = os.path.join(out, f"still_{lab.replace(' ', '_')}.png")
        shutil.move(res[f'club_{f}'], dst)
        stills.append((lab, dst))
    base_png = os.path.join(out, 'still_e2a_baseline.png')
    shutil.move(res[f'e2a_{base_f}'], base_png)
    shutil.rmtree(sdir, ignore_errors=True)
    splits = {lab: wl.leak_split(p) for lab, p in stills}
    base = wl.leak_split(base_png)
    info.update({'frames': {lab: f for lab, f in picks}, 'e2a_baseline_frame': base_f, 'leak': splits, 'e2a_baseline': base,
                 'baseline_detected': not base['pass'], 'skinned_pass': all(x['pass'] for x in splits.values()),
                 'limits': {'gold': wl.GOLD_MAX, 'navy': wl.NAVY_MAX}})
    return stills, info


def run(req_path, out, do_render=True, with_3d=False, bdir=BUNDLE, do_stills=False, plates='placeholder'):
    t_all = time.monotonic()
    os.makedirs(out, exist_ok=True)
    rep = {'schema': 'e2a.lab.client_flow/v1', 'request': os.path.relpath(req_path, REPO) if req_path.startswith(REPO) else req_path,
           'stages': [], 'status': None, 'deliverables': {}}

    def stage(name, status, t0, **info):
        rep['stages'].append({'stage': name, 'status': status, 'seconds': round(time.monotonic() - t0, 2), **info})
        return status

    def finish(status):
        rep['status'] = status
        rep['seconds'] = round(time.monotonic() - t_all, 1)
        json.dump(rep, open(os.path.join(out, 'CLIENT_FLOW.json'), 'w'), indent=1)
        write_readme(out, rep)
        return rep

    t0 = time.monotonic()
    try:
        req, brand = load_request(req_path)
    except (ValueError, OSError, KeyError) as e:
        stage('request', 'FAIL', t0, error=str(e))
        return finish('FAIL')
    shutil.copy(req_path, os.path.join(out, 'request.json'))
    rep.update({'client_id': brand['client_id'], 'club': brand['name'], 'format': req['format'], 'concept': req.get('concept')})
    crest = req['club'].get('crest') or f"lab/brands/{brand['client_id']}_crest.png"
    stage('request', 'PASS', t0, coach_text=req['input'].get('text'), idea=req['input'].get('idea') or req['input'].get('text'))
    # 2 identity (same tool as studio3, reference spec: kits / court / fonts / transitions)
    t0 = time.monotonic()
    idir = os.path.join(out, 'identity')
    ident, _ = ci.build(_abs(req['club']['brand_json']), REF_SPEC, idir, sc.NS(out=idir, source=REF_SPEC, crest=crest))
    if stage('identity', 'FAIL' if ident['status'] == 'ERROR' else 'PASS', t0, identity_status=ident['status'], issues=len(ident['issues'])) == 'FAIL':
        return finish('FAIL')
    # 3 pipeline (idea -> candidate props, no render)
    t0 = time.monotonic()
    pdir = os.path.join(out, 'pipeline')
    idea = req['input'].get('idea') or req['input']['text']
    p = subprocess.run([sys.executable, '-I', os.path.join(LAB, 'pipeline', 'run.py'), '--idea', idea, '--format', req['format'], '--out', pdir,
                        '--until', 'edit'], cwd=REPO, capture_output=True, text=True)
    open(os.path.join(out, 'pipeline.log'), 'w').write(p.stdout + '\n' + p.stderr[-4000:])
    vers = sorted(d for d in os.listdir(pdir) if d.startswith('v')) if os.path.isdir(pdir) else []
    props_src = os.path.join(pdir, vers[-1], '05_edit', 'props.json') if vers else None
    stages_p = {}
    if vers:
        for s_ in ('idea', 'play', 'gates', 'script', 'edit'):
            fp = os.path.join(pdir, vers[-1], 'stages', f'{s_}.json')
            if os.path.exists(fp):
                j = json.load(open(fp))
                stages_p[s_] = {'status': j.get('status'), 'reason': str(j.get('reason', ''))[:200]}
    ok = props_src and os.path.exists(props_src) and all(v['status'] in ('PASS', 'WARN', 'SKIPPED') for v in stages_p.values())
    rep['pipeline_verdict'] = 'edit PASS (basketball gates passed, candidate props built)' if ok else 'FAILED: ' + json.dumps(stages_p)[:300]
    if stage('pipeline', 'PASS' if ok else 'FAIL', t0, version=vers[-1] if vers else None, stages=stages_p) == 'FAIL':
        return finish('FAIL')
    # 4 white-label
    t0 = time.monotonic()
    src = json.load(open(props_src))
    P, wrep, _ = wl.whitelabel(src, brand, crest)
    wprops = os.path.join(out, 'club_props.json')
    json.dump(P, open(wprops, 'w'))
    json.dump(wrep, open(os.path.join(out, 'whitelabel_report.json'), 'w'), indent=1)
    if stage('whitelabel', 'FAIL' if wrep['status'] == 'ERROR' else 'PASS', t0, whitelabel_status=wrep['status'],
             issues=[f"{i['level']} {i['check']}: {i['note']}" for i in wrep['issues']]) == 'FAIL':
        return finish('FAIL')
    slug = brand['client_id'].lower().replace('demo_', '')
    mp4 = os.path.join(out, f'{slug}_{req["format"]}_whitelabel.mp4')
    run_measured = None
    stills = []
    is3d = req['format'] in wl.FORMATS_3D
    if is3d:
        # 5 render: never a 3D video here; 6 qc on stills (--stills)
        stage('render', 'SKIPPED', time.monotonic(), reason='3D format: stills only (--stills), no video in the client flow')
        if do_stills:
            t0 = time.monotonic()
            try:
                stills, info = f2_stills(src, P, out, plates, brand, crest)
            except (RuntimeError, ValueError, subprocess.CalledProcessError) as e:
                stage('stills', 'FAIL', t0, error=str(e)[:400])
                return finish('FAIL')
            rep['stills'] = info
            # plates 'e2a' keep the E2A court / kits: the skinned stills are EXPECTED to fail the pixel check (the plate gap)
            ok = info['baseline_detected'] and (info['skinned_pass'] or plates == 'e2a')
            note = 'plate gap: real E2A plates keep the E2A court / kits (expected leak)' if plates == 'e2a' and not info['skinned_pass'] else ''
            if stage('stills', 'PASS' if ok else 'FAIL', t0, **{k: v for k, v in info.items() if k != 'plate_render'}, note=note) == 'FAIL':
                return finish('FAIL')
    elif do_render:
        # 5 render
        t0 = time.monotonic()
        bundle(bdir)
        rc, rs, wait = render(wprops, mp4, bdir)
        info = probe(mp4) if rc == 0 and os.path.exists(mp4) else {}
        if info:
            rep['spans_sidecar'] = write_spans(mp4, P)
        rep['render'] = {'rc': rc, 'render_s_in_lock': rs, 'lock_wait_s': wait, 'concurrency': 2, **info}
        if stage('render', 'PASS' if info else 'FAIL', t0, **rep['render']) == 'FAIL':
            return finish('FAIL')
        run_measured = {'render_s': rs, 'concurrency': 2, 'source': f"this run: {os.path.basename(out)}/CLIENT_FLOW.json render.render_s_in_lock "
                        f"({info['frames']} frames, {info['duration_s']} s video)"}
        # 6 qc: E2A palette pixels + format
        t0 = time.monotonic()
        fdir = os.path.join(out, '_frames')
        os.makedirs(fdir, exist_ok=True)
        dur = info['duration_s']
        splits = [wl.leak_split(frame_at(mp4, 0.2 + (dur - 0.5) * i / 9, os.path.join(fdir, f'f{i}.png'))) for i in range(10)]
        # baseline: the SAME props without skin (= E2A look, same composition, same bundle) must trip the detector, proving it can see a leak
        base_png = os.path.join(fdir, 'e2a_baseline.png')
        rb = subprocess.run(['flock', LOCK, 'npx', 'remotion', 'still', bdir, 'FormatReel', base_png, f'--props={props_src}',
                             f'--frame={int(dur * 15)}', '--gl=swangle', '--timeout=240000', f'--browser-executable={CHROME}', '--log=error'],
                            cwd=TEMPLATE, capture_output=True, text=True)
        base = wl.leak_split(base_png) if rb.returncode == 0 and os.path.exists(base_png) else None
        lt = wrep['club_lower_third']
        picks = [('club lower third', (lt['start'] + lt['end']) / 2 if lt else 1.0), ('mid play', dur * 0.55), ('final question', dur - 0.6)]
        for lab, t in picks:
            stills.append((lab, frame_at(mp4, t, os.path.join(out, f'still_{lab.split()[0]}_{lab.split()[-1]}.png'))))
        shutil.rmtree(fdir, ignore_errors=True)
        fmt_ok = info['width'] == 1080 and info['height'] == 1920
        qc_ok = all(x['pass'] for x in splits) and fmt_ok and (base is None or not base['pass'])
        rep['qc'] = {'e2a_gold_max': max(x['gold'] for x in splits), 'e2a_navy_max': max(x['navy'] for x in splits), 'frames_checked': len(splits),
                     'limits': {'gold': wl.GOLD_MAX, 'navy': wl.NAVY_MAX}, 'e2a_baseline_same_props': base,
                     'baseline_detected': None if base is None else not base['pass'], 'format_1080x1920': fmt_ok}
        if stage('qc', 'PASS' if qc_ok else 'FAIL', t0, **rep['qc']) == 'FAIL':
            return finish('FAIL')
    else:
        stage('render', 'SKIPPED', time.monotonic(), reason='--no-render')
    # 7 identity sheet (+ optional 3D still of the club identity)
    t0 = time.monotonic()
    still3d = None
    if with_3d:
        import identity_sheet as isheet
        b3 = isheet.bundle('/tmp/lab/studio5/bundle3d')
        fr = isheet.frames_for(json.load(open(os.path.join(idir, 'props.json'))))
        still3d = os.path.join(out, 'still_3d_identity.png')
        t3 = time.time()
        isheet.still(b3, os.path.join(idir, 'props.json'), fr['play'], still3d)
        rep['still_3d_s'] = round(time.time() - t3, 1)
    sheet = identity_card(os.path.join(out, 'identity_sheet.jpg'), brand, ident, wrep, stills, crest, still3d)
    stage('sheet', 'PASS', t0, sheet=os.path.basename(sheet), still_3d=bool(still3d))
    # 8 quote
    t0 = time.monotonic()
    cfg = json.load(open(ce.DEFAULT_CONFIG))
    Q = ce.client_quote({'name': f"{brand['name']} · {req['format']} white-label demo", 'client_id': brand['client_id'], 'format': req['format'],
                         'duration_s': src['duration'], 'frames': int(round(src['duration'] * 30)), 'with_voice': True, 'include_3d_option': True},
                        cfg, run_measured)
    json.dump(Q, open(os.path.join(out, 'quote.json'), 'w'), indent=1)
    open(os.path.join(out, 'QUOTE.md'), 'w').write(ce.quote_md(Q))
    stage('quote', 'PASS', t0, totals=Q['totals'], counts=Q['counts'])
    # 9 showcase page
    t0 = time.monotonic()
    timings = {'pipeline (idea -> props)': f"{rep['stages'][2]['seconds']} s"}
    if 'stills' in rep:
        st_ = next(x for x in rep['stages'] if x['stage'] == 'stills')
        timings[f"Format2 stills ({rep['stills']['plates']} plates, incl. E2A baseline)"] = f"{st_['seconds']} s (MEASURED)"
    if do_render and 'render' in rep:
        timings['render 2D (inside the lock, concurrency 2)'] = f"{rep['render']['render_s_in_lock']} s for {rep['render']['duration_s']} s of video (MEASURED)"
        timings['lock wait'] = f"{rep['render']['lock_wait_s']} s"
    html = sc.client_page(os.path.join(out, 'showcase.html'), brand, req, mp4, stills, sheet, Q, wrep, rep['pipeline_verdict'], timings)
    stage('showcase', 'PASS', t0, html=os.path.basename(html))
    rep['deliverables'] = {k: os.path.basename(v) for k, v in (('video', mp4), ('identity_sheet', sheet), ('showcase', html),
                                                                ('quote', os.path.join(out, 'QUOTE.md'))) if os.path.exists(v)}
    return finish('PASS')


def write_readme(out, rep):
    L = [f"# Flujo de cliente (demo, marca ficticia): {rep.get('club', '?')} — {rep['status']}", '',
         'DEMO CON MARCA FICTICIA · nadie ha sido contactado · nada publicado · sin voz generada.', '',
         '| etapa | estado | s | notas |', '|---|---|---|---|']
    for s in rep['stages']:
        note = s.get('error') or s.get('issues') or s.get('reason') or ''
        L.append(f"| {s['stage']} | {s['status']} | {s['seconds']} | {str(note)[:150]} |")
    L += ['', 'Entregables: ' + ', '.join(f'{k} = `{v}`' for k, v in rep.get('deliverables', {}).items())]
    open(os.path.join(out, 'README.md'), 'w').write('\n'.join(L) + '\n')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('request'); ap.add_argument('--out', required=True)
    ap.add_argument('--no-render', action='store_true'); ap.add_argument('--with-3d-stills', action='store_true')
    ap.add_argument('--bundle', default=BUNDLE)
    ap.add_argument('--stills', action='store_true', help='3D formats: Format2 stills + pixel leak check (no video)')
    ap.add_argument('--plates', choices=['placeholder', 'e2a', 'brand3d'], default='placeholder', help='plates of the 3D-format stills')
    a = ap.parse_args(argv)
    rep = run(os.path.abspath(a.request), os.path.abspath(a.out), not a.no_render, a.with_3d_stills, a.bundle, a.stills, a.plates)
    print(f"{rep.get('client_id')}: {rep['status']} in {rep.get('seconds')} s -> {a.out}/README.md")
    for s in rep['stages']:
        print(f"  {s['stage']:<10} {s['status']:<8} {s['seconds']} s")
    if rep['stages'] and rep['stages'][0]['stage'] == 'request' and rep['stages'][0]['status'] == 'FAIL':
        return 2
    return 0 if rep['status'] == 'PASS' else 1


if __name__ == '__main__':
    sys.exit(main())
