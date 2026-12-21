#!/usr/bin/env python3
"""E2A Video Score over MANY videos (Innovation Lab S2 wave 4, team H qascore).

Reads a manifest (JSON list), runs tools/lab/qc/video_score.py --kind <kind> on every entry (one at a time: CPU is shared),
keeps each full report under OUT/runs/<slug>/, makes a 6-frame contact strip per video when none exists, and writes
OUT/scores.json + OUT/SCORES.md (Spanish, for the owner): score, covered / applicable weight, per-minute score, top 3 defects
with timestamps, N/A checks and the items that need HUMAN review. Estimates are labelled ESTIMACION, never "medido".

Manifest entry: {"name", "mp4", "kind", "group" (session2 | reference), optional "plays": {"K": "id-or-path"}, "plays_note",
                 "clean", "srt", "words", "edit_map", "voice", "music", "sfx", "mix", "duration_range": [a, b], "note"}

  python3 -I tools/lab/qc/score_batch.py --manifest tools/lab/qc/manifests/s2_showroom.json \
      --out /mnt/project-files/E2A_INNOVATION_LAB/SHOWROOM/S2/H_qascore/ [--only SLUG ...] [--reuse]
"""
import argparse
import collections
import glob
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import video_score as VS  # noqa: E402

TAG_ES = {'OBJECTIVE': 'OBJETIVO', 'ESTIMATE': 'ESTIMACION', 'HUMAN-PENDING': 'PENDIENTE HUMANO', 'N/A': 'N/A'}
SUB_ES = {'tactical_accuracy': 'precision tactica', 'animation_realism': 'realismo animacion', 'educational_clarity': 'claridad educativa',
          'visual_quality': 'calidad visual', 'narration_mix': 'narracion y mezcla', 'rhythm_structure': 'ritmo y estructura',
          'brand_consistency': 'marca'}


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def existing_strip(mp4, out_dir, sl):
    mine = os.path.join(out_dir, f'{sl}_strip6.jpg')
    if os.path.exists(mine):
        return mine, True          # made by an earlier run of this tool
    stem = os.path.splitext(os.path.basename(mp4))[0]
    for f in sorted(glob.glob(os.path.join(os.path.dirname(mp4), stem + '*.jpg'))):
        b = os.path.basename(f).lower()
        if 'contact' in b or 'strip' in b:
            return f, False
    return None, True


def make_strip(mp4, dst, dur, n=6, w=160):
    """n frames at the middle of n equal slices, scaled to w px wide, tiled 1 x n on navy (small jpg)."""
    fps = n / max(dur, 0.1)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp4, '-vf', f'fps={fps:.6f},scale={w}:-2,tile={n}x1:padding=4:color=0x0B1C3D',
                    '-frames:v', '1', '-q:v', '5', dst], check=True)
    return dst


def run_one(e, out_dir, reuse=False):
    sl = slug(e['name'])
    rd = os.path.join(out_dir, 'runs', sl)
    js = os.path.join(rd, 'video_score.json')
    if not (reuse and os.path.exists(js)):
        argv = ['--name', e['name'], '--mp4', e['mp4'], '--kind', e['kind'], '--out', rd]
        for k in ('clean', 'srt', 'words', 'edit_map', 'voice', 'music', 'sfx', 'mix'):
            if e.get(k):
                argv += ['--' + k.replace('_', '-'), e[k]]
        if e.get('plays'):
            argv += ['--plays'] + [f'{k}={v}' for k, v in e['plays'].items()]
        if e.get('duration_range'):
            argv += ['--duration-range'] + [str(x) for x in e['duration_range']]
        if e.get('spans'):      # wave 6 opt-in: kind spans / designed spans / play windows (tools/lab/qc/spans.py)
            os.makedirs(rd, exist_ok=True)
            sj = os.path.join(rd, 'spans.json')
            json.dump(e['spans'], open(sj, 'w'), indent=1)
            argv += ['--spans-json', sj]
        a = VS.parser().parse_args(argv)
        if a.edit_map and a.cuts is None:
            a.cuts = [s['edit'][0] for s in json.load(open(a.edit_map))['map'][1:]]
        t = time.time()
        rep = VS.run(a)
        rep['runtime_s'] = round(time.time() - t, 1)
        json.dump(rep, open(js, 'w'), indent=1, default=float)
    rep = json.load(open(js))
    strip, need = existing_strip(e['mp4'], out_dir, sl)
    if need:
        strip = make_strip(e['mp4'], os.path.join(out_dir, f'{sl}_strip6.jpg'), rep.get('video_seconds') or 10)
    return sl, rep, strip, need


def summary_row(e, sl, rep, strip, made):
    subs = {k: {'score': v['score'], 'tag': v['tag'], 'per_min': (v.get('norm') or {}).get('score_per_min'), 'coverage': v.get('coverage', 1.0)}
            for k, v in rep['subscores'].items()}
    return {'name': e['name'], 'slug': sl, 'group': e.get('group', 'session2'), 'mp4': e['mp4'], 'kind': rep.get('kind'),
            'kind_source': rep.get('kind_source'), 'video_seconds': rep.get('video_seconds'),
            'points': rep['points'], 'covered_weight': rep['covered_weight'], 'applicable_weight': rep.get('applicable_weight'),
            'coverage_of_applicable': rep.get('coverage_of_applicable'), 'score_over_covered': rep['score_over_covered'],
            'score_over_covered_per_min': rep.get('score_over_covered_per_min'), 'subscores': subs,
            'top_defects': rep.get('top_defects', []),
            'not_applicable': sorted({f['check'] for f in rep.get('not_applicable_findings', [])}),
            'human_review': rep.get('human_review', []), 'skeleton': rep.get('skeleton'),
            'plays': e.get('plays'), 'plays_note': e.get('plays_note'), 'note': e.get('note'), 'review': e.get('review'),
            'report': os.path.join('runs', sl, 'video_score.md'), 'strip': strip, 'strip_made_here': made,
            'runtime_s': rep.get('runtime_s'), 'errors': error_checks(rep), 'gone': gone_reasons(rep),
            'outside_shown': dict(collections.Counter(f['cls'] for f in (rep.get('spans') or {}).get('outside_shown_findings', []))),
            'spans_declared': bool(rep.get('spans')), 'spans': {k: v for k, v in (rep.get('spans') or {}).items() if k in ('kind_spans', 'designed', 'source', 'play_shown')}, 'engine_isolation': rep.get('engine_isolation')}


def error_checks(rep):
    """{check: n} of the ERROR findings that still count (applicable sub-scores, not N/A, not outside the shown play)"""
    out = {}
    for ek, F in (rep.get('evidence') or {}).items():
        if rep['subscores'].get(VS.EVIDENCE_SUB.get(ek, ek), {}).get('tag') == 'N/A':
            continue
        for f in F:
            if f['cls'] == 'ERROR':
                out[f['check']] = out.get(f['check'], 0) + 1
    return out


def gone_reasons(rep):
    """{check: [(category, reason)]} for ERROR findings removed by the profile, the declared spans or the play window"""
    out = {}
    for f in rep.get('not_applicable_findings', []):
        if f['cls'] != 'ERROR':
            continue
        r = f.get('na_reason', '')
        cat = 'diseñado' if r.startswith('DESIGNED') else ('tramo de otro tipo' if r.startswith('SPAN') else 'no aplica al tipo')
        out.setdefault(f['check'], set()).add((cat, r[:160]))
    for f in (rep.get('spans') or {}).get('outside_shown_findings', []):
        if f['cls'] == 'ERROR':
            out.setdefault(f['check'], set()).add(('fuera del tramo mostrado', f"jugada {f.get('play')} t={f.get('t0')}"))
    return {k: sorted(v) for k, v in out.items()}


def fmt_def(d):
    tb = 'jugada' if d['time_base'] == 'play' else 'video'
    who = (f" {d['play']}" if d.get('play') else '') + (f" {d['player']}" if d.get('player') else '')
    t0 = '-' if d['t0'] is None else f"{float(d['t0']):.2f}"
    t1 = '-' if d['t1'] is None else f"{float(d['t1']):.2f}"
    return f"{d['cls']} {d['check']} x{d['n']} @ {t0}-{t1} s ({tb}{who})"


def load_before(path):
    """before = a directory of earlier video_score.json reports (<slug>.json or runs/<slug>/video_score.json) or a compact
    JSON {slug: {score_over_covered, score_over_covered_per_min, errors}} written by an earlier --before run."""
    if not path:
        return {}
    if os.path.isfile(path):
        return json.load(open(path))
    B = {}
    for f in glob.glob(os.path.join(path, '*.json')) + glob.glob(os.path.join(path, 'runs', '*', 'video_score.json')):
        sl = os.path.basename(os.path.dirname(f)) if f.endswith('video_score.json') else os.path.splitext(os.path.basename(f))[0]
        r = json.load(open(f))
        B[sl] = {'score_over_covered': r.get('score_over_covered'), 'score_over_covered_per_min': r.get('score_over_covered_per_min'),
                 'errors': error_checks(r)}
    return B


def fmt_counts(d):
    return ', '.join(f'{k} x{v}' for k, v in sorted(d.items())) or '-'


def before_after_md(rows, before):
    L = ['## Antes / despues (ola 4 -> ola 6: tramos por tipo, negros/parpadeos disenados, ventana de jugada mostrada)', '',
         'ERROR = clave de comprobacion con su numero de hallazgos. "Desaparecen" dice POR QUE: `disenado` (tramo declarado como efecto '
         'intencionado, con la razon), `tramo de otro tipo` (p. ej. pizarra 2D o tarjeta final dentro de un video 3D: la puerta del suelo 3D no '
         'aplica alli), `no aplica al tipo`, `fuera del tramo mostrado` (defecto de la jugada en segundos que el video NO ensena). '
         '"Siguen" = ERROR que el sistema sigue considerando reales (revision humana).', '',
         '| video | sobre 100 antes | sobre 100 despues | ERROR antes | ERROR que desaparecen (motivo) | ERROR que siguen |', '|---|---|---|---|---|---|']
    for r in rows:
        b = before.get(r['slug'])
        nout = r.get('outside_shown') or {}
        out_txt = (f" [+ fuera del tramo mostrado: {nout.get('ERROR', 0)} ERROR, {nout.get('HEURISTIC', 0)} HEURISTIC]" if nout else '')
        if b is None:     # new video: only what the wave-6 spans removed (the wave-4 kind N/A is the normal behaviour)
            gone = [f"{chk} ({', '.join(sorted({c for c, _ in why if c != 'no aplica al tipo'}))})" for chk, why in sorted(r['gone'].items())
                    if any(c != 'no aplica al tipo' for c, _ in why)]
            L.append(f"| {r['name']} | NUEVO | {r['score_over_covered']} | - | {'; '.join(gone) or '-'}{out_txt} | {fmt_counts(r['errors'])} |")
            continue
        vanished = {k: v for k, v in b['errors'].items() if k not in r['errors']}
        fewer = {k: (v, r['errors'][k]) for k, v in b['errors'].items() if k in r['errors'] and r['errors'][k] < v}
        gone = []
        for chk, n in sorted(vanished.items()):
            cats = sorted({c for c, _ in r['gone'].get(chk, [])}) or ['sin motivo declarado: cambio de medida o de tipo']
            gone.append(f"{chk} x{n} ({', '.join(cats)})")
        gone += [f"{chk} {a}->{c} ({', '.join(sorted({x for x, _ in r['gone'].get(chk, [])})) or 'cambio de medida'})" for chk, (a, c) in fewer.items()]
        L.append(f"| {r['name']} | {b['score_over_covered']} | {r['score_over_covered']} | {fmt_counts(b['errors'])} | {'; '.join(gone) or '-'}{out_txt} | {fmt_counts(r['errors'])} |")
    return L + ['']


def to_md(rows, manifest, before=None, preface=None):
    L = ['# E2A Video Score: todos los videos demo de la sesion 2 + masters de referencia', '',
         f'Generado {time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())} con `tools/lab/qc/score_batch.py` '
         f'(manifiesto `{manifest}`) sobre `video_score.py --kind`. Datos completos: `scores.json`; un informe por video en `runs/<slug>/`.', '',
         *([open(preface).read().rstrip(), ''] if preface else []),
         '## Como leer esta tabla', '',
         '- **Puntuacion / peso cubierto**: puntos sobre el peso que las comprobaciones automaticas cubren de verdad. Lo que no se mide no '
         'lleva numero (PENDIENTE HUMANO) y lo que no aplica a ese tipo de video (N/A) se quita del peso aplicable: nunca cuenta como aprobado.',
         '- **Sobre 100 cubierto** = puntos / peso cubierto. **Por minuto** = la misma formula con los defectos por minuto (segundos de jugada '
         'o de video, minimo 30 s): compara videos de distinta duracion.',
         '- Etiquetas: OBJETIVO (regla con numero: FIBA, limite fisico, loudness, fotogramas malos), ESTIMACION (formula sobre heuristicas: '
         'sirve para comparar versiones, **no es una medida**), PENDIENTE HUMANO (sin senal automatica).',
         '- Tipos: `3d_reel_with_audio` (reel entregado, todo aplica), `silent_3d_prototype` (demo 3D muda: narracion N/A),',
         '  `silent_2d_prototype` (pizarra 2D muda: narracion y suelo 3D N/A, sin esqueleto), `real_footage` (camara real o sustituto: '
         'realismo de animacion N/A). El tipo lo declara el manifiesto tras mirar la tira de fotogramas.',
         '- Tiempos de los defectos: "jugada" = segundos del archivo de jugada (no del video editado), "video" = segundos del MP4.',
         '- Ola 6 (opcional por video, campo `spans` del manifiesto): tramos por tipo (3D / pizarra 2D / tarjeta), tramos DISENADOS (negro o '
         'parpadeo intencionado, siempre con su razon) y ventana de jugada (segundos de jugada <-> segundos de video). Lo que cae dentro pasa a '
         'N/A con la razon (nunca se borra); FLOOR_BAD_FRAMES se vuelve a medir fotograma a fotograma con el criterio exacto de la puerta. '
         'Videos sin `spans` se puntuan igual que en la ola 4 (la jugada entera).', '']
    for grp, title in (('reference', 'Masters de referencia (escala)'), ('session2', 'Videos demo de la sesion 2')):
        R = [r for r in rows if r['group'] == grp]
        if not R:
            continue
        L += [f'## {title}', '', '| video | tipo | dur (s) | puntos / peso cubierto (aplicable) | sobre 100 cubierto | por minuto | top 3 defectos (tiempo) | N/A |',
              '|---|---|---|---|---|---|---|---|']
        for r in sorted(R, key=lambda r: -(r['score_over_covered'] or 0)):
            d = '<br>'.join(fmt_def(x) for x in r['top_defects']) or 'ninguno detectado'
            L.append(f"| {r['name']} | {r['kind']} | {r['video_seconds']} | {r['points']} / {r['covered_weight']} ({r['applicable_weight']}) | "
                     f"{r['score_over_covered']} | {r['score_over_covered_per_min']} | {d} | {', '.join(r['not_applicable']) or '-'} |")
        L.append('')
    if before:
        L += before_after_md(rows, before)
    L += ['## Lista de revision HUMANA (ola 6)', '',
          'Por video: los ERROR que siguen (con tiempo) y cada tramo declarado como disenado o de otro tipo, que una persona debe CONFIRMAR '
          '(el agente los declaro tras mirar fotogramas o leer las props del render; no es una medida).', '']
    for r in rows:
        items = [fmt_def(d) for d in r['top_defects'] if d['cls'] == 'ERROR']
        sp = r.get('spans') or {}
        items += [f"confirmar tramo DISENADO {x['t0']:.2f}-{x['t1']:.2f} s ({', '.join(x['checks'])}): {x['why']}" for x in sp.get('designed', [])]
        n_ks = len(sp.get('kind_spans', []))
        if n_ks:
            items.append(f"confirmar {n_ks} tramos por tipo ({sp.get('source') or 'manifiesto'})")
        if items:
            L.append(f"- **{r['name']}**: " + '; '.join(items))
    L.append('')
    L += ['## Sub-puntuaciones por video (valor y etiqueta)', '',
          '| video | ' + ' | '.join(f'{SUB_ES[k]} ({w})' for k, w in VS.WEIGHTS.items()) + ' |', '|---|' + '---|' * len(VS.WEIGHTS)]
    for r in rows:
        cells = []
        for k in VS.WEIGHTS:
            s = r['subscores'][k]
            if s['score'] is None:
                cells.append(TAG_ES[s['tag']])
            else:
                c = f" x{s['coverage']:.0%} cub." if s['coverage'] < 1 else ''
                cells.append(f"{s['score']} {TAG_ES[s['tag']]}{c}")
        L.append(f"| {r['name']} | " + ' | '.join(cells) + ' |')
    L += ['', '## Revision HUMANA necesaria (en todos los videos)', '',
          '- Precision tactica: revision de un entrenador de la lectura y la cobertura (los validadores prueban geometria, no criterio).',
          '- Claridad educativa: si el espectador aprende el concepto. Ritmo: gancho y retencion. Marca: version del logo, tipografias, cada uso del rojo.',
          '- Calidad visual: ver una vez a tamano movil y confirmar cada tramo HEURISTICO (parpadeo, corte, zona segura).',
          '- Realismo (3D): ver cada tramo HEURISTICO de movimiento. Si no se resolvio el esqueleto V3.3, pies y articulaciones quedan sin medir.',
          '- Audio (solo masters con voz): escuchar con cascos y altavoz de movil (sin bote de balon, regla 2) y STT real de los ultimos 10 s (regla 8).', '',
          '## Notas por video', '']
    for r in rows:
        extra = []
        if r.get('plays'):
            extra.append('jugadas: ' + ', '.join(f'{k}={os.path.basename(str(v))}' for k, v in r['plays'].items()) + (f" ({r['plays_note']})" if r.get('plays_note') else ''))
        else:
            extra.append('sin jugada canonica asignada: precision tactica y realismo = PENDIENTE HUMANO')
        if r.get('skeleton'):
            extra.append('esqueleto V3.3: ' + ', '.join(f'{k} {v}' for k, v in r['skeleton'].items()))
        if r.get('note'):
            extra.append(r['note'])
        if r.get('review'):
            extra.append('REVISION VISUAL DEL AGENTE (no es medida): ' + r['review'])
        L.append(f"- **{r['name']}** (`{r['report']}`, tira `{os.path.basename(r['strip']) if r['strip'] else '-'}`): " + '; '.join(extra))
    return '\n'.join(L) + '\n'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--manifest', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--only', nargs='*', help='slugs to (re)run; the summary still covers every entry with a stored report')
    ap.add_argument('--reuse', action='store_true', help='reuse runs/<slug>/video_score.json when present')
    ap.add_argument('--preface', help='Markdown file inserted at the top of SCORES.md (run summary written by a person / agent)')
    ap.add_argument('--before', help='earlier reports (dir of <slug>.json / runs/<slug>/video_score.json, or a compact JSON) for the '
                                     'before / after table; a compact copy is written to OUT/before.json')
    a = ap.parse_args()
    M = json.load(open(a.manifest))
    os.makedirs(a.out, exist_ok=True)
    rows = []
    for e in M:
        sl = slug(e['name'])
        reuse = a.reuse or (a.only is not None and sl not in a.only)
        if reuse and not os.path.exists(os.path.join(a.out, 'runs', sl, 'video_score.json')) and a.only is not None:
            continue
        print(f'[score_batch] {e["name"]} ({e["kind"]})', flush=True)
        sl, rep, strip, made = run_one(e, a.out, reuse)
        if strip and os.path.abspath(strip).startswith(os.path.abspath(a.out)):
            strip = os.path.relpath(strip, a.out)
        rows.append(summary_row(e, sl, rep, strip, made))
        json.dump(rows, open(os.path.join(a.out, 'scores.json'), 'w'), indent=1, default=float)
    before = load_before(a.before)
    if before and not (a.before and os.path.abspath(a.before) == os.path.abspath(os.path.join(a.out, 'before.json'))):
        json.dump(before, open(os.path.join(a.out, 'before.json'), 'w'), indent=1, default=float)
    open(os.path.join(a.out, 'SCORES.md'), 'w').write(to_md(rows, os.path.relpath(a.manifest, VS.REPO) if a.manifest.startswith(VS.REPO) else a.manifest,
                                                         before, a.preface))
    print(f'[score_batch] {len(rows)} videos -> {a.out}')


if __name__ == '__main__':
    main()
