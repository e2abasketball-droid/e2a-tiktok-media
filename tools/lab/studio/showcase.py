#!/usr/bin/env python3
"""E2A Lab S2 studio3 (6.3): COMMERCIAL SHOWCASE GENERATOR, one command -> a PRIVATE showcase folder for a prospect TYPE.

  python3 -I tools/lab/studio/showcase.py --prospect club|academy|federation|brand|school --out DIR
        [--brand template/src/lab/brands/<ID>.json] [--no-render] [--clip existing.mp4]

Uses a FICTIONAL demo identity of that type (default map below; never a real organisation) and builds:
  01_reel_candidate/      club_identity.py on the reference factory spec (same validated horns play) + stills intro/play/end
                          (+ a clip only if one is passed with --clip: 3D video render is budgeted separately)
  02_tactical_animation/  coach_request.py: board -> pb2v (validation, reads, factory spec) -> club skin props + play still
  03_education_sample/    one lesson card (PNG): learning points, coach questions, the real stills of 01
  04_comparison_sheet.jpg three identity DIRECTIONS for the same brand (its own layout family + 2 alternates), same play
  05_format_proposal/     the one-page pitch pack (tools/lab/client/pitch_pack.py, JPG + PDF) + FORMAT_PROPOSAL.md
                          (formats for this prospect type) + INTERNAL_ESTIMATE.md (cost_estimator.py, internal, not an offer)
  SHOWCASE.md             index, disclaimers, what is real / what is a draft
Nothing is sent to anyone; prices are never put in the prospect-facing files.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(LAB))
sys.path.insert(0, HERE)
import club_identity as ci  # noqa: E402
import cost_estimator as ce  # noqa: E402
import identity_sheet as isheet  # noqa: E402

DEMO_FOR = {'club': 'DEMO_P10_A_CLUB', 'academy': 'DEMO_P10_B_ACADEMY_V2', 'federation': 'DEMO_P10_C_FEDERATION',
            'brand': 'DEMO_P10_D_BRAND', 'school': 'DEMO_P10_E_SCHOOL'}
REF_SPEC = os.path.join(LAB, 'factory', 'specs', 'p1-horns-two-reads.json')
REF_BOARD = os.path.join(LAB, 'playbook', 'boards', 'pb2v-high-pnr-corner-lift.playbook.json')
ALTS = {'arena': ['campaign', 'institutional'], 'campaign': ['arena', 'grid'], 'institutional': ['grid', 'arena'], 'grid': ['institutional', 'campaign']}
FORMATS = {  # prospect-facing format menu (no prices)
    'club': [('Matchday tactics reel', '9:16, 30-40 s, your kit and court, one read per video'),
             ('Opponent-read clip', '9:16, 15-20 s, the play your coaches want the team to recognise'),
             ('Season series opener', 'intro + end screen in your identity for a weekly series')],
    'academy': [('Player development reel', '9:16, 30-40 s, one skill or read, learning points on the end screen'),
                ('Practice plan animation', '9:16 or 16:9, the drill or read your coaches run this week'),
                ('Parent / player explainer', 'short lesson card + clip for your channels')],
    'federation': [('Coaching education module clip', '16:9 lesson clip + 9:16 cut, shared terminology'),
                   ('Rules / reads explainer', '9:16, 30-40 s, neutral identity, institutional style'),
                   ('Course asset pack', 'lesson cards, stills and end screens for your platform')],
    'brand': [('Campaign reel', '9:16, 15-30 s, your campaign line and colours, basketball read as the hook'),
              ('Athlete-read series', 'weekly 9:16 clips in your visual language'),
              ('Launch teaser', '6-10 s identity opener + end screen')],
    'school': [('Class-to-court reel', '9:16, 30 s, one read the students run at practice'),
               ('Lesson card', 'printable sheet with learning points and questions'),
               ('Season highlights frame', 'intro + end screen for school channels')],
}
EST_JOB = {'club': [('tactical_reel', 35, 4), ('tactical_animation', 12, 2)], 'academy': [('tactical_reel', 35, 4), ('education_lesson', 60, 2)],
           'federation': [('education_lesson', 90, 4), ('tactical_reel', 35, 2)], 'brand': [('tactical_reel', 25, 3), ('motion_graphics', 8, 2)],
           'school': [('tactical_reel', 30, 3), ('education_lesson', 60, 2)]}


class NS:
    def __init__(self, **k):
        self.__dict__.update({'overrides': None, 'crest': None, 'camera_json': None, 'dur': None, 'window': None, 'intro_frames': 75,
                              'outro_frames': 90, 'score': None, 'no_score': False, **k})


def identity_dir(brand_path, out, overrides=None, camera=None):
    os.makedirs(out, exist_ok=True)
    op = None
    if overrides:
        op = os.path.join(out, 'overrides.json')
        json.dump(overrides, open(op, 'w'))
    ident, _ = ci.build(brand_path, REF_SPEC, out, NS(out=out, overrides=op, camera_json=camera, source=REF_SPEC))
    return ident


def render_rows(d, rows, bundle):
    P = json.load(open(os.path.join(d, 'props.json')))
    fr = isheet.frames_for(P)
    for r in rows:
        isheet.still(bundle, os.path.join(d, 'props.json'), fr[r], os.path.join(d, f'{r}.png'))


def education_card(brand, ident, stills_dir, points, out_png):
    W, H = 1654, 2339
    im = Image.new('RGB', (W, H), '#F6F5F2')
    d = ImageDraw.Draw(im)
    idc = ident['palette']['identity']
    d.rectangle([0, 0, W, 260], fill=idc)
    on = '#FFFFFF' if ci.ob.contrast('#FFFFFF', idc) >= 4.5 else '#15171A'
    d.text((90, 70), 'EDUCATION SAMPLE · LESSON CARD', font=isheet.font(34), fill=on)
    d.text((90, 130), f"{brand['name']} · Read the help (horns roll and pop)", font=isheet.font(44), fill=on)
    y = 320
    for name, label in (('play', 'The moment of the read'), ('end', 'The end screen')):
        p = os.path.join(stills_dir, f'{name}.png')
        x = 90 if name == 'play' else 90 + 560
        if os.path.exists(p):
            im.paste(Image.open(p).convert('RGB').resize((500, 889)), (x, y))
        d.text((x, y + 900), label, font=isheet.font(24, False), fill='#5E636B')
    x0 = 1210
    d.text((x0, y), 'Learning points', font=isheet.font(32), fill='#17191D')
    for i, pt in enumerate(points):
        d.text((x0, y + 60 + i * 60), f'{i + 1}. {pt}', font=isheet.font(24, False), fill='#17191D')
    qy = y + 1000
    d.text((90, qy), 'Questions for the players', font=isheet.font(32), fill='#17191D')
    qs = ['Who is the helper, and what does he do when the five rolls?', 'If the helper stays home, where is the pass?',
          'What must the four do before the catch to be ready to shoot?']
    for i, q in enumerate(qs):
        d.text((90, qy + 60 + i * 52), f'{i + 1}. {q}', font=isheet.font(26, False), fill='#17191D')
    d.text((90, qy + 280), 'Practice: 3 v 3 + help defender, the coach chooses tag or stay before each rep.', font=isheet.font(26, False), fill='#17191D')
    d.text((90, H - 120), f"{ident['disclaimer'] or ''} · Lab prototype · play validated by the E2A validators; coach review required.",
           font=isheet.font(22, False), fill='#5E636B')
    im.save(out_png)
    return out_png


def build(prospect, out, brand_path=None, render=True, clip=None, bundle='/tmp/lab/studio3/bundle'):
    t0 = time.monotonic()
    brand_path = brand_path or os.path.join(REPO, 'template', 'src', 'lab', 'brands', DEMO_FOR[prospect] + '.json')
    brand = json.load(open(brand_path))
    if not brand.get('is_demo', True):
        raise SystemExit('showcase.py only builds FICTIONAL demo identities (is_demo true); real clients need authorisation')
    os.makedirs(out, exist_ok=True)
    log = {'prospect': prospect, 'brand': brand['client_id'], 'steps': []}
    if render:
        isheet.bundle(bundle)
    # 01 reel candidate
    d1 = os.path.join(out, '01_reel_candidate')
    ident = identity_dir(brand_path, d1)
    if render:
        render_rows(d1, ['intro', 'play', 'end'], bundle)
    if clip and os.path.exists(clip):
        shutil.copy(clip, os.path.join(d1, os.path.basename(clip)))
    log['steps'].append(('01_reel_candidate', ident['status']))
    # 02 tactical animation (coach request: board -> pb2v -> club skin)
    d2 = os.path.join(out, '02_tactical_animation')
    import coach_request as cr
    req = {'request_id': f'showcase-{prospect}', 'concept': 'High pick and roll: read the corner helper',
           'input': {'board': REF_BOARD}, 'club': {'brand_json': brand_path}, 'max_s': 6}
    rep = cr.run(req, d2)
    if render and rep['status'] == 'PASS':
        render_rows(os.path.join(d2, 'club_identity'), ['play'], bundle)
    log['steps'].append(('02_tactical_animation', rep['status']))
    # 03 education sample
    d3 = os.path.join(out, '03_education_sample')
    os.makedirs(d3, exist_ok=True)
    points = json.load(open(os.path.join(d1, 'props.json')))['points']
    education_card(brand, ident, d1, points, os.path.join(d3, 'lesson_card.png'))
    log['steps'].append(('03_education_sample', 'BUILT'))
    # 04 comparison: three directions for the same brand
    dirs = [d1]
    # the campaign intro card is designed for dark primaries (light tagline): light brands get the other families
    alts = ALTS[ident['layout']]
    if ci.ob.is_light(brand['primary']):
        alts = [x for x in ['grid', 'institutional', 'arena'] if x != ident['layout']][:2]
    for alt in alts:
        dd = os.path.join(out, '_directions', alt)
        identity_dir(brand_path, dd, {'layout': alt, 'scoreboard': {'arena': 'block', 'campaign': 'slash', 'institutional': 'minimal', 'grid': 'pill'}[alt],
                                      'floor': {'campaign': 'ebony', 'grid': 'ash'}.get(alt, 'maple')})
        if render:
            render_rows(dd, ['intro', 'play', 'end'], bundle)
        dirs.append(dd)
    isheet.sheet(dirs, os.path.join(out, '04_comparison_sheet.jpg'), ['intro', 'play', 'end'],
                 title=f"{brand['name']}: three identity directions, same play")
    log['steps'].append(('04_comparison_sheet', 'BUILT'))
    # 05 format proposal: pitch pack (one page) + formats + internal estimate
    d5 = os.path.join(out, '05_format_proposal')
    st = os.path.join(d5, 'stills')
    os.makedirs(st, exist_ok=True)
    for src, dst in (('intro', 'intro'), ('play', 'play'), ('play', 'overlays'), ('end', 'outro')):
        if os.path.exists(os.path.join(d1, f'{src}.png')):
            shutil.copy(os.path.join(d1, f'{src}.png'), os.path.join(st, f'sc_{dst}.png'))
    p = subprocess.run([sys.executable, '-I', os.path.join(LAB, 'client', 'pitch_pack.py'), brand_path, st, 'sc', os.path.join(d5, 'one_page')],
                       capture_output=True, text=True)
    log['steps'].append(('05_pitch_pack', 'PASS' if p.returncode == 0 else 'FAIL: ' + p.stderr[-200:]))
    L = [f"# Format proposal for a {prospect} (concept: {brand['name']})", '', f"{ident['disclaimer']} · prepared by E2A Studio (Lab prototype).", '',
         '| format | what it is |', '|---|---|'] + [f'| {a} | {b} |' for a, b in FORMATS[prospect]]
    L += ['', 'Every video starts from a validated play (E2A basketball validator), then the identity layer shown in the stills: kit, court,',
          'scoreboard, transitions and end screen in your colours. Voice, music and publishing are separate steps decided with you.', '',
          'No prices in this document. Nothing has been sent to anyone.']
    open(os.path.join(d5, 'FORMAT_PROPOSAL.md'), 'w').write('\n'.join(L) + '\n')
    job = {'name': f'{prospect} pilot (fictional)', 'customisation': 'identity_plus_plays', 'revisions': 2, 'versions': 1, 'narration': True,
           'deliverables': [{'type': t, 'duration_s': s, 'count': c} for t, s, c in EST_JOB[prospect]]}
    E = ce.estimate(job, json.load(open(ce.DEFAULT_CONFIG)), ce.load_measured())
    open(os.path.join(out, 'INTERNAL_ESTIMATE.md'), 'w').write(ce.to_md(E))
    log['steps'].append(('internal_estimate', f"{E['totals']['human_hours']} h, render {E['totals']['render_hours']} h"))
    log['seconds'] = round(time.monotonic() - t0, 1)
    idx = [f"# Private showcase · prospect type: {prospect}", '', f"Concept identity **{brand['name']}** ({brand['client_id']}): {ident['disclaimer']}.",
           'Private Lab folder: do not send. Nothing was sent to anyone. Prices only in INTERNAL_ESTIMATE.md (internal, not an offer).', '',
           '| item | status | path |', '|---|---|---|']
    paths = {'01_reel_candidate': '01_reel_candidate/ (identity.json, props.json, intro/play/end.png)',
             '02_tactical_animation': '02_tactical_animation/REQUEST_REPORT.md (+ club_identity/play.png)',
             '03_education_sample': '03_education_sample/lesson_card.png', '04_comparison_sheet': '04_comparison_sheet.jpg',
             '05_pitch_pack': '05_format_proposal/one_page.pdf + FORMAT_PROPOSAL.md', 'internal_estimate': 'INTERNAL_ESTIMATE.md'}
    idx += [f'| {k} | {v} | {paths.get(k, "")} |' for k, v in log['steps']]
    idx += ['', f"Built in {log['seconds']} s. Render a clip: cd template && flock /tmp/lab/render.lock npx remotion render "
                "src/lab/studio/entry.tsx LabClubIdentity out.mp4 --props=01_reel_candidate/props.json --gl=swangle --concurrency=2 ..."]
    open(os.path.join(out, 'SHOWCASE.md'), 'w').write('\n'.join(idx) + '\n')
    json.dump(log, open(os.path.join(out, 'showcase.json'), 'w'), indent=1)
    return log



# ------------------------------------------------------------------------------------------------ studio5: client page (HTML)
def client_page(out_html, club, request, video, stills, sheet, quote, wl_report, pipeline_verdict, timings):
    """one self-contained showcase page per club (relative links to the files in the same folder). No prices shown to the
    prospect: the internal quote is linked as a separate file and labelled internal. Disclaimer at top and bottom."""
    import html as H
    e = H.escape
    sk = wl_report['skin']
    disc = wl_report['disclaimer']
    sw = ''.join(f'<div class="sw"><i style="background:{c}"></i><b>{e(n)}</b><code>{c}</code></div>' for n, c in (
        ('page', sk['bgDeep']), ('court', sk['board']['primary']), ('accent', sk['accent']), ('panel', sk['panelHex']), ('defence', sk['board']['defence'])))
    st = ''.join(f'<figure><img src="{e(os.path.basename(p))}" alt="{e(lbl)}"><figcaption>{e(lbl)}</figcaption></figure>' for lbl, p in stills)
    qrows = ''.join(f"<tr><td>{e(l['section'])}</td><td>{e(l['label'])}</td><td>{e(str(l['value']))} {e(l['unit'])}</td><td class='{l['tag']}'>{l['tag']}</td></tr>"
                    for l in quote['lines'] if l['section'] in ('render', 'voice', 'option_3d'))
    tim = ''.join(f'<li>{e(k)}: {e(str(v))}</li>' for k, v in timings.items())
    req_text = request.get('input', {}).get('text') or request.get('input', {}).get('idea', '')
    doc = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(club['name'])} · demo de flujo de cliente (marca ficticia)</title>
<style>
body{{margin:0;font-family:Inter,Arial,sans-serif;background:#f5f4f1;color:#17191d}}
header{{background:{sk['bgDeep']};color:#fff;padding:28px 32px;border-bottom:8px solid {sk['accent']}}}
header h1{{margin:6px 0 0;font-size:30px}} .disc{{display:inline-block;background:#000a;color:#fff;font-weight:800;padding:6px 12px;border-radius:6px;letter-spacing:1px}}
main{{max-width:1100px;margin:0 auto;padding:24px 32px}} section{{background:#fff;border-radius:12px;padding:20px 24px;margin:18px 0;box-shadow:0 2px 8px #0001}}
.row{{display:flex;gap:24px;flex-wrap:wrap}} video{{width:320px;border-radius:10px;background:#000}} figure{{margin:0;width:170px}} figure img{{width:170px;border-radius:8px}}
figcaption{{font-size:12px;color:#5e636b}} .sw{{display:inline-flex;align-items:center;gap:6px;margin:4px 14px 4px 0}} .sw i{{width:28px;height:28px;border-radius:6px;display:inline-block;border:1px solid #0002}}
code{{font-size:12px;color:#5e636b}} table{{border-collapse:collapse;width:100%;font-size:13px}} td{{border-bottom:1px solid #eee;padding:5px 6px}}
.MEASURED{{color:#0a7d33;font-weight:800}} .ASSUMPTION{{color:#a15c00;font-weight:800}} .DERIVED{{color:#555}} blockquote{{margin:0;padding:10px 14px;border-left:5px solid {sk['accent']};background:#fafafa}}
ol li{{margin:4px 0}} footer{{text-align:center;padding:24px;color:#5e636b;font-size:13px}}
</style></head><body>
<header><span class="disc">{e(disc)}</span><h1>{e(club['name'])}: de la petición del entrenador al vídeo con su identidad</h1>
<div>Demo del flujo comercial E2A Studio (Lab, prototipo) · formato {e(wl_report['format'])} · {wl_report['duration_s']} s · 9:16</div></header>
<main>
<section><h2>1 · Petición del entrenador (ficticia)</h2><blockquote>{e(req_text)}</blockquote>
<p>Concepto: <b>{e(request.get('concept', ''))}</b> · id {e(request.get('request_id', ''))}</p></section>
<section><h2>2 · Identidad del club aplicada</h2><div>{sw}</div>
<p>Tipografía: <b>{e(sk['display'].split(',')[0])}</b> (títulos) / <b>{e(sk['body'].split(',')[0])}</b> (texto) · escudo generado (marca ficticia) · rótulo con el nombre del club.</p>
<img src="{e(os.path.basename(sheet))}" style="max-width:100%;border-radius:10px" alt="identity sheet"></section>
<section><h2>3 · Vídeo táctico producido por el pipeline</h2><div class="row">
<video src="{e(os.path.basename(video))}" controls muted playsinline></video><div class="row" style="flex:1">{st}</div></div>
<p>Pipeline (idea → jugada → validación baloncesto → edición): <b>{e(pipeline_verdict)}</b>. Vídeo SIN voz (la voz se genera solo con aprobación).</p></section>
<section><h2>4 · Tiempos y coste de producción (medido vs supuesto)</h2><ul>{tim}</ul>
<table>{qrows}</table><p>Presupuesto interno completo (no es una oferta): <a href="QUOTE.md">QUOTE.md</a> · <a href="quote.json">quote.json</a></p></section>
<section><h2>5 · Qué falta para un cliente real</h2><ol><li>Autorización escrita del club para usar su nombre, colores y escudo (aquí todo es ficticio).</li>
<li>Revisión del entrenador de la jugada y de los textos.</li><li>Voz (una toma Nathaniel, presupuesto con estimate_only) y música, solo con aprobación.</li>
<li>Nada se ha enviado ni publicado.</li></ol></section>
</main><footer>{e(disc)} · E2A Innovation Lab · prototipo funcional</footer></body></html>"""
    open(out_html, 'w').write(doc)
    return out_html

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--prospect', required=True, choices=sorted(DEMO_FOR)); ap.add_argument('--out', required=True)
    ap.add_argument('--brand'); ap.add_argument('--no-render', action='store_true'); ap.add_argument('--clip')
    a = ap.parse_args(argv)
    log = build(a.prospect, os.path.abspath(a.out), a.brand and os.path.abspath(a.brand), not a.no_render, a.clip)
    print(json.dumps(log['steps']), log['seconds'], 's')
    return 0 if all(not str(s).startswith('FAIL') for _, s in log['steps']) else 1


if __name__ == '__main__':
    sys.exit(main())
