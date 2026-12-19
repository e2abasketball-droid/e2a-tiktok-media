import json, re, csv, glob, collections
ptr = [l.rstrip('\n').split('\t') for l in open('pointers.tsv')]
probe = [l.rstrip('\n').split('\t') for l in open('probe.tsv')]
lastpr = json.load(open('lastpr.json'))
prov = {l.split()[0]: l.split() for l in open('prov_cur.txt')}
INPLACE = {'045': 'V2', '047': 'V2', '050': 'V2', '051': 'V2', '054': 'V2', '055': 'V2', '056': 'V2', '057': 'V2', '059': 'V2', '060': 'V2', '058': 'V3'}
PEND = {
 '003': 'Rótulos superiores a veces sobre el tablero; O5 se queda bajo el aro tras la bandeja de 05-drop (límites anotados en V4).',
 '006': 'Deslizamientos de pie muy breves y algún paso cruzado al arrancar (aceptados en V4).',
 '007': 'Cruces de pies cortos y 3 hundimientos leves de ~0,2 m (auditoría de piernas V4).',
 '009': 'C-009-4: bajón de audio en 0:09.5, APLAZADO por el propietario.',
 '011': 'A-DROPOUT aplazado por el propietario.',
 '015': 'Pendientes sistémicos S-PANEL / S-SRT / resto de S-READ (según ENTREGA V2).',
 '017': 'Re-auditoría QA del máster V2 pendiente (ENTREGA V2).',
 '018': 'A-DROPOUT 0:09.8 aplazado por el propietario.',
 '019': 'A-DROPOUT aplazado por el propietario.',
 '020': 'A-DROPOUT aplazado; 3 clips llegan ~1,4 s tarde al momento nombrado; panel izquierdo tapa la esquina en cap. 6.',
 '021': 'A-DROPOUT aplazado por el propietario.',
 '022': 'A-DROPOUT aplazado por el propietario.',
 '024': 'Escucha humana pendiente del corte de voz de 0:14 ("We attacked it.").',
 '026': 'El propietario pidió confirmar que el corte de voz suena natural (V2).',
 '030': 'Un rótulo superior puede tapar una etiqueta del suelo (p. ej. 2:04).',
 '044': 'C-044-3 A-DROPOUT aplazado por el propietario.',
 '045': 'C-045-5 A-DROPOUT aplazado por el propietario.',
 '046': 'C-046-2 A-DROPOUT aplazado por el propietario.',
 '047': 'C-047-2 A-DROPOUT aplazado por el propietario.',
 '048': 'A-DROPOUT aplazado por el propietario.',
 '049': 'C-049-5 A-DROPOUT aplazado por el propietario.',
 '050': 'C-050-3 A-DROPOUT aplazado por el propietario.',
 '051': 'A-DROPOUT aplazado por el propietario.',
 '052': 'C-052-3 A-DROPOUT aplazado por el propietario.',
 '053': 'A-DROPOUT aplazado por el propietario.',
 '054': 'C-054-2: escucha de la mezcla pendiente del propietario.',
 '055': 'Corte de voz C-055-2 (misma toma): conviene escucha.',
 '056': 'C-056-2: escucha de la mezcla pendiente del propietario. NO tocar el audio V2.',
 '057': 'C-057-4 A-DROPOUT aplazado por el propietario.',
 '058': 'C-058-3 A-DROPOUT aplazado por el propietario.',
}
OWNER_LISTEN = {'009', '024', '026', '054', '055', '056'}
THEME_FIX = {'Attacking-Defensive-Closeouts': 'Ataque: acciones y principios', 'Attacking-a-Switching-Defense': 'Ataque: acciones y principios',
             'Zone-Overload-Offense': 'Ataque a zonas y mixtas', 'Screening-Against-Zone-Defense': 'Ataque a zonas y mixtas'}
def theme(t):
    for k, v in THEME_FIX.items():
        if k in t: return v
    t = t.lower()
    if 'press' in t and ('break' in t or 'inbounder' in t or 'pressure' in t): return 'Press break (ataque a presión)'
    if 'press' in t or 'trap' in t and 'breaking' not in t: return 'Presión / trampas (defensa)'
    if 'breaking' in t and 'trap' in t: return 'Press break (ataque a presión)'
    if 'attack' in t and ('zone' in t or 'box' in t or 'triangle' in t or 'matchup' in t): return 'Ataque a zonas y mixtas'
    if 'zone' in t or 'box-and-one' in t or 'triangle-and-two' in t: return 'Defensas zonales y mixtas'
    if 'pick-and-roll' in t or 'pick and roll' in t or 'short-roll' in t or 'handoff' in t: return 'Pick and roll / handoff'
    if any(k in t for k in ('defense', 'defensive', 'closeouts', 'denial', 'rebounding', 'scram', 'post-defense', 'defending')): return 'Defensa individual y principios'
    return 'Ataque: acciones y principios'
rows = []
for (path, oid, size), (oid2, pr) in zip(ptr, probe):
    assert oid == oid2
    n = path[5:8]
    fn = path.split('/')[-1]
    m = re.search(r'_V(\d)\b|_V(\d)_', fn)
    ver = ('V' + (m.group(1) or m.group(2))) if m else INPLACE.get(n, 'V1?')
    title = re.sub(r'^E2AL-\d{3}_', '', fn)
    title = re.sub(r'(_V\d)?_16x9.*$|_master.*$', '', title).replace('_', ' ').replace('-', ' ')
    title = title.replace('1 2 1 1', '1-2-1-1').replace('2 3', '2-3').replace('3 2', '3-2').replace('2 2 1', '2-2-1').replace('1 3 1', '1-3-1').replace('1 2 2', '1-2-2').replace('2 1 2', '2-1-2')
    parts = pr.split()
    dur = float(parts[-1]); ach = parts[1].split('|')[1]
    qa = json.load(open(f'qa_cur/{n}.json'))
    fs = qa['findings']
    c = collections.Counter()
    for f in fs:
        if f['severity'] == 'info': continue
        c[f"{f['cat']}:{f['severity']}:{f['confidence']}"] += 1
    errs = sum(v for k, v in c.items() if ':error:' in k)
    hiw = sum(v for k, v in c.items() if k.endswith('warn:high'))
    medw = sum(v for k, v in c.items() if k.endswith('warn:medium'))
    loww = sum(v for k, v in c.items() if k.endswith('warn:low'))
    v1 = json.load(open(f'qa_v1/{n}.json'))['findings']
    hiw_v1 = sum(1 for f in v1 if f['severity'] == 'warn' and f['confidence'] == 'high')
    pend = PEND.get(n, '')
    if errs or n in OWNER_LISTEN: prio = 'P1'
    elif pend or hiw: prio = 'P2'
    else: prio = 'P3'
    pnum, pdate, pbr, ptitle = lastpr[n]
    b = prov[n]
    rows.append(dict(id=f'E2AL-{n}', title=title, theme=theme(fn), duration=f'{int(dur // 60)}:{dur % 60:04.1f}', duration_s=round(dur, 2),
        version=ver, master=f'e2a-learn-masters@claude/project-thread-gd0mz7:{path}', lfs_sha256=oid[:12], size_mb=round(int(size) / 1e6, 1),
        audio_channels=ach, last_masters_pr=f'#{pnum} ({pdate[:10]})', media_branch=f'claude/project-thread-{b[1]}', media_commit=b[2],
        review='Corregido tras auditoría (fusionado en git)' if ver != 'V1?' else 'Sin revisar',
        approval='Sin aprobación final registrada · NO publicado', qa_error=errs, qa_warn_high=hiw, qa_warn_medium=medw, qa_warn_low=loww,
        qa_warn_high_v1=hiw_v1, pending_known=pend, priority=prio))
with open('out/E2A_LEARN_REGISTRY.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
json.dump(rows, open('out/E2A_LEARN_REGISTRY.json', 'w'), indent=1, ensure_ascii=False)
tot = sum(r['duration_s'] for r in rows)
L = ['# E2A Learn: registro central de masterclasses', '',
     f'Fecha: 19 dic 2026 · Fuente: rama por defecto `claude/project-thread-gd0mz7` de e2a-learn-masters (head 2c1a85a) + PR fusionadas + ramas del repo de medios.', '',
     f'**{len(rows)} masterclasses**, exactamente 1 MP4 por carpeta, {tot / 3600:.1f} h en total ({int(tot // 60)} min). Todas 1920x1080, 30 fps, H.264 + AAC.',
     '**Ninguna está publicada ni tiene aprobación final registrada.** "Fusionado en git" solo significa que es la versión vigente del máster, no que esté aprobada.', '',
     'Columnas QA = escáner automático `learn_qa.py` sobre el props de la versión vigente (apariciones en pantalla, sin `info`). '
     'warn alta = conviene revisar; media/baja = indicio, requiere criterio. Detalle por segundo en `qa/E2AL-NNN.md`.', '',
     'Prioridad: **P1** = escucha/decisión del propietario pendiente o error QA de confianza alta · **P2** = pendiente conocido o avisos QA de confianza alta · **P3** = solo indicios.', '',
     '| ID | Título | Temática | Duración | Versión | Última PR | Rama de medios (commit) | QA err | QA warn alta/media/baja | Pendiente conocido | Prio |',
     '|---|---|---|---|---|---|---|---|---|---|---|']
for r in rows:
    L.append(f"| {r['id']} | {r['title']} | {r['theme']} | {r['duration']} | {r['version']} | {r['last_masters_pr']} | `{r['media_branch'][22:]}` ({r['media_commit']}) | {r['qa_error']} | "
             f"{r['qa_warn_high']}/{r['qa_warn_medium']}/{r['qa_warn_low']} | {r['pending_known'] or '—'} | {r['priority']} |")
L += ['', 'Ubicación de cada máster: `e2al-NNN/` en la rama por defecto de e2a-learn-masters (ver CSV: ruta exacta, sha256 LFS y tamaño).',
      f"Audio estéreo (el resto mono): {', '.join(r['id'] for r in rows if r['audio_channels'] == '2')}.", '',
      f"P1: {', '.join(r['id'] for r in rows if r['priority'] == 'P1')}", f"P2: {len([r for r in rows if r['priority'] == 'P2'])} vídeos · P3: {len([r for r in rows if r['priority'] == 'P3'])} vídeos."]
open('out/E2A_LEARN_REGISTRY.md', 'w').write('\n'.join(L) + '\n')
print(collections.Counter(r['priority'] for r in rows), collections.Counter(r['version'] for r in rows), round(tot / 3600, 2))
