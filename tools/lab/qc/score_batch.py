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
            'runtime_s': rep.get('runtime_s')}


def fmt_def(d):
    tb = 'jugada' if d['time_base'] == 'play' else 'video'
    who = (f" {d['play']}" if d.get('play') else '') + (f" {d['player']}" if d.get('player') else '')
    t0 = '-' if d['t0'] is None else f"{float(d['t0']):.2f}"
    t1 = '-' if d['t1'] is None else f"{float(d['t1']):.2f}"
    return f"{d['cls']} {d['check']} x{d['n']} @ {t0}-{t1} s ({tb}{who})"


def to_md(rows, manifest):
    L = ['# E2A Video Score: todos los videos demo de la sesion 2 + masters de referencia', '',
         f'Generado {time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())} con `tools/lab/qc/score_batch.py` '
         f'(manifiesto `{manifest}`) sobre `video_score.py --kind`. Datos completos: `scores.json`; un informe por video en `runs/<slug>/`.', '',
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
         '- Limite conocido: la jugada se analiza ENTERA aunque la demo muestre solo unos segundos (un clip de 4 s hereda los defectos de toda '
         'su jugada). Videos mixtos (3D con tramos de pizarra 2D o tarjeta final oscura) disparan FLOOR_BAD_FRAMES en esos tramos: ver notas.', '']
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
    open(os.path.join(a.out, 'SCORES.md'), 'w').write(to_md(rows, os.path.relpath(a.manifest, VS.REPO) if a.manifest.startswith(VS.REPO) else a.manifest))
    print(f'[score_batch] {len(rows)} videos -> {a.out}')


if __name__ == '__main__':
    main()
