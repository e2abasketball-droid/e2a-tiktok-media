"""ACADEMY.md (owner-facing, Spanish) generated from academy.json + academy_src.py by build_academy.py."""
import collections

import academy_src as S

CAT = {'A': 'A · Fundamentos de IQ', 'B': 'B · Ataque individual', 'C': 'C · Ataque colectivo',
       'D': 'D · Defensa individual', 'E': 'E · Defensa colectiva', 'F': 'F · Posiciones / roles',
       'G': 'G · Inteligencia colectiva y mentalidad'}
STATUS_ES = {'MASTER': 'master', 'CANDIDATE': 'piloto en producción', 'PLANNED': 'planificada'}

DECISIONS = [
    ('E2AL-009 Help Defense and Rotations', 'L1 (no L2)', 'Solo exige postura (016) y es la raíz de todo el grafo '
     'defensivo (la citan 002, 004, 022, 028, 034, 038, 048). Sus capítulos de rotación anticipan L2.'),
    ('E2AL-020 Attacking Defensive Closeouts', 'L2', 'Integra tres lecciones L1 (007, 009, 016) y lee al defensor de '
     'ayuda: es una lectura construida sobre principios, no un principio.'),
    ('E2AL-019 Breaking Man to Man Full Court Pressure', 'L2 (el pack decía Foundation)', 'Supone cortes (015) y '
     'manejo bajo presión; abre el módulo de presión.'),
    ('E2AL-050 The Horns Offense', 'L3 (el pack decía Intermediate)', 'Encadena PnR, pop, Spain PnR y DHO: es un '
     'sistema; exige 003, 004 y 047.'),
    ('E2AL-014 How to Attack a 1-3-1 Zone', 'L3 (el pack decía Intermediate)', 'Exige conocer la 1-3-1 que atrapa '
     '(013, L3); un prerrequisito nunca puede ser de nivel superior.'),
    ('E2AL-034 The Short Roll', 'L3', 'Contraataque a hedge/blitz con lecturas 4c3: exige 004 (L2) y PnR básico.'),
    ('Zonas y presiones', 'L2 las básicas, L3 las especiales', '2-3, 3-2, 2-1-2, 1-2-2 y presiones 2-2-1 / 1-2-2 en '
     'L2; 1-3-1, matchup, box-and-one, triangle-and-two, diamante, run and jump y 3/4 en L3.'),
]


def render(academy, catalog):
    L = {l['id']: l for l in academy['lessons']}
    cat_by_id = {i['id']: i for i in catalog['items']}
    o = ['# E2A Learn — Estructura académica (V005)', '',
         'Estado: **PENDING_HUMAN_REVIEW** · todo el contenido táctico REVIEW_REQUIRED (coach). Generado por '
         '`build_academy.py` desde `academy_src.py`; no editar a mano.', '',
         '> Develop your Basketball IQ. Understand the game. Make better decisions.', '',
         '## Resumen', '']
    tot_m = sum(x['masters'] for x in academy['levels'])
    tot_n = sum(x['new_lessons'] for x in academy['levels'])
    o.append('| Nivel | Masters | Nuevas | Módulos | Horas est. | Examen |')
    o.append('|---|---|---|---|---|---|')
    for lv in academy['levels']:
        o.append('| %s %s | %d | %d | %d | %s | %s |' % (lv['id'], lv['name'], lv['masters'], lv['new_lessons'],
                                                      len(lv['modules']), lv['est_hours'], lv['final_assessment']))
    o.append('| **Total** | **%d** | **%d** | **%d** | **%s** | 3 |' % (
        tot_m, tot_n, sum(len(x['modules']) for x in academy['levels']),
        sum(x['est_hours'] for x in academy['levels'])))
    o += ['', 'Horas estimadas = minutos de vídeo × 3 (ver, repasar, quiz) + 1 h de examen final; las lecciones '
          'nuevas cuentan 4:00. Duraciones de los masters: registro anterior al 20 dic (el inventario V005 las '
          'actualizará).', '',
          '## Regla de clasificación', '',
          'El nivel de cada lección se decide por el **conocimiento que exige** para entenderla, no por lo compleja que '
          'parezca. Los prerrequisitos son las lecciones cuyo conocimiento la narración da por sabido sin enseñarlo '
          '(evidencia por master en `academy.json` → `prerequisite_evidence`: capítulos, palabras de la narración y '
          'el pack de la lección). Validación automática: ningún prerrequisito es de nivel superior, ninguno aparece '
          'después en el orden recomendado y el grafo no tiene ciclos.', '',
          '**Decisiones para revisar (owner/coach):**', '']
    for t, lvl, why in DECISIONS:
        o.append('- **%s → %s.** %s' % (t, lvl, why))
    o += ['', 'Grafo de dependencias: `academy_graph.svg` (masters = tarjetas blancas, nuevas = doradas).', '']
    for lv in academy['levels']:
        o += ['## %s · %s' % (lv['id'], lv['name']), '', '**Objetivo.** %s' % lv['objective'], '',
              '**Prerrequisitos.** %s' % '; '.join(lv['prerequisites']), '',
              '**Examen final:** %s · **Horas estimadas:** %s' % (lv['final_assessment'], lv['est_hours']), '',
              '**Competencias**', '']
        for c in lv['competencies']:
            o.append('- **%s %s** — %s Conceptos: %s.' % (c['id'], c['name'], c['description'],
                                                         ', '.join('`%s`' % k for k in c['concepts'])))
        o.append('')
        for m in lv['modules']:
            o += ['### %s · %s' % (m['id'], m['name']), '', '| # | Lección | Cat. | Estado | Prerrequisitos |',
                  '|---|---|---|---|---|']
            for i, lid in enumerate(m['lessons'], 1):
                l = L[lid]
                acc = ' (FREE_DEMO propuesta)' if cat_by_id[lid]['access'] == 'FREE_DEMO' else ''
                o.append('| %d | %s %s%s | %s | %s | %s |' % (
                    i, lid, l['title'], acc, l['category'], STATUS_ES[l['status']],
                    ', '.join(p.replace('E2AL-', '') for p in l['prerequisites']) or '—'))
            o.append('')
    # gap analysis
    o += ['## Análisis de huecos (categorías A–G del owner)', '',
          'Masters por nivel y categoría (masters + nuevas propuestas):', '',
          '| Nivel | ' + ' | '.join(CAT[c] for c in 'ABCDEFG') + ' |', '|---|' + '---|' * 7]
    cnt = collections.Counter()
    for l in academy['lessons']:
        cnt[(l['level'], l['category'], l['status'] == 'MASTER')] += 1
    for lv in ('L1', 'L2', 'L3'):
        o.append('| %s | ' % lv + ' | '.join('%d + %d' % (cnt[(lv, c, True)], cnt[(lv, c, False)])
                                             for c in 'ABCDEFG') + ' |')
    zp = sum(1 for l in academy['lessons'] if l['status'] == 'MASTER' and
             l['module'] in ('M2-5', 'M2-6', 'M3-3', 'M3-4', 'M3-5'))
    o += ['', '**Lo que los 60 cubren bien:** zonas y su ataque, defensas combinadas y presiones/traps (%d de 60 '
          'masters), acciones con bloqueo indirecto (stagger, floppy, Iverson, hammer, elevator), coberturas de PnR y '
          'DHO, defensa de poste, rebote defensivo y transición defensiva.' % zp, '',
          '**Lo que falta o es fino:** Foundation solo tiene 6 masters; 0 masters de categoría A (leer el juego), F '
          '(posiciones como roles) y G (mentalidad / inteligencia colectiva); no hay pase y corte ni drive and kick '
          'como lección propia; no hay PnR básico (10+ masters lo suponen), ni bloqueos como fundamento, ni ataque en '
          'transición, ni juego de poste ofensivo, ni defensa del balón en media pista, ni defensa del cortador.', '',
          '### Lecciones nuevas prioritarias (E2AL-N01…N21)', '',
          'Cada una se comprobó contra los 60 títulos y los 656 capítulos (`chapters.json`); los solapes parciales '
          'están declarados en su ficha y en `lessons_new.json` (`overlap`, `differs`). Fichas de producción: '
          '`lessons/Nxx.md` (estándar de 10 secciones, linter PASS).', '',
          '| Id | Título | Nivel | Cat. | Prerrequisitos | Por qué |', '|---|---|---|---|---|---|']
    for lid, n in S.NEW.items():
        o.append('| %s | %s | %s | %s | %s | %s |' % (lid, n['title'], n['level'], n['category'],
                                                     ', '.join(p.replace('E2AL-', '') for p in n['prerequisites']) or '—',
                                                     n['why']))
    o += ['', '### Backlog (huecos sin ficha todavía)', '']
    for g in academy['gaps']:
        if g.get('status') == 'BACKLOG':
            o.append('- %s · %s · %s — %s' % (g['level'], g['category'], g['topic'], g['why']))
    o += ['', '## Catálogo', '',
          '`catalog.json`: %d elementos (60 masters + 21 nuevas), todos `UNPUBLISHED`. `video_location` = ruta privada de '
          'la versión actual en la carpeta del proyecto (o la carpeta de versión si el master no está allí) o '
          '`NOT_RENDERED`. Acceso `FREE_DEMO` = **propuesta** para %d lecciones (%s); el resto `MEMBERS`. Sin precios '
          '(TBD, decisión del owner).' % (len(catalog['items']), len(S.FREE_DEMO), ', '.join(S.FREE_DEMO)), '',
          '## Qué requiere revisión', '',
          '- Coach: niveles y prerrequisitos de las decisiones de arriba; todas las lecturas tácticas de las fichas '
          'N01–N21; afirmaciones de reglas (FIBA 2024) en N04, N05, N06, N09, N10, N13, N14, N21 (N21 también árbitro).',
          '- Owner: propuesta FREE_DEMO; prioridad de producción de N03–N21; idioma y tono de los guiones.',
          '- Validación automática (VALIDATED_AUTO) ≠ aprobación del coach o del owner.', '']
    return '\n'.join(o)
