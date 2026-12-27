"""Delivery documents: footage catalogue (8 categories) + fragment list, timelines V002/V003, SRT, founders' screen time."""
import json, sys, csv
sys.path.insert(0, '/tmp/ose2/edit'); import tl2, tl3, cues2
FPS = 30
mo = json.load(open('/tmp/ose2/proxy/motion.json'))
probe = {}
for line in open('/tmp/ose2/foot/probe.txt'):
    p = line.split()
    if len(p) >= 3: probe[p[0].split('.')[0]] = (p[1], float(p[2]))
CAT = {
 '1 Fundadores / narradores': ['01_Alfred_Hook', '02_Adria_Basketball_Culture', '03_Marcos_Team_Tours', '04_Alfred_Experience', '05_Adria_Custom_Program',
                               '06_Alfred_Better_Players', '07_Adria_Better_Team', '08_Marcos_Bring_Your_Team', 'FM_DSCF4453', 'FM_DSCF4454', 'FM_DSCF4455',
                               'FM_DSCF4456', 'FM_DSCF4457', 'FM_DSCF4458', 'FM_DSCF4459', 'FM_DSCF4460'],
 '2 Acción de juego (1c1, ataque, defensa)': ['G_DSCF4347', 'G_DSCF4348', 'G_DSCF4353', 'G_DSCF4355', 'G_DSCF4356', 'G_DSCF4357', 'G_DSCF4358', 'G_DSCF4362',
                               'G_DSCF4363', 'G_DSCF4364', 'G_DSCF4367', 'G_DSCF4372', 'G_DSCF4373', 'G_DSCF4374', 'G_DSCF4376', 'G_DSCF4377', 'G_DSCF4378',
                               'G_DSCF4380', 'G_DSCF4381', 'G_DSCF4387', 'G_DSCF4388', 'G_DSCF4398', 'G_DSCF4399', 'v2', 'v4', 'v5', 'V1'],
 '3 Trabajo en equipo / colectivo': ['G_DSCF4346', 'G_DSCF4359', 'G_DSCF4360', 'G_DSCF4361', 'G_DSCF4379', 'G_DSCF4382', 'G_DSCF4384', 'G_DSCF4393',
                               'G_DSCF4394', 'G_DSCF4395', 'G_DSCF4401', 'G_DSCF4402'],
 '4 Instalación / marca OSE (pista, banner)': ['G_DSCF4341', 'G_DSCF4342', 'G_DSCF4344', 'G_DSCF4383', 'G_DSCF4396', 'vid1'],
 '5 Preparación / pizarra / entrenador': ['vid2', 'vid3', 'G_DSCF4331', 'G_DSCF4389', 'G_DSCF4403'],
 '6 Finalizaciones y canastas (cámara lenta real 59,94 fps)': ['G_DSCF4366', 'G_DSCF4368', 'G_DSCF4385', 'G_DSCF4397', 'G_DSCF4405', 'v3', 'P_DSCF4408', 'P_DSCF4410'],
 '7 Momentos humanos / grupo': ['G_DSCF4350', 'G_DSCF4352', 'G_DSCF4404', 'G_DSCF4375', 'G_DSCF4386', 'G_DSCF4369', 'G_DSCF4370'],
 '8 Detalles, texturas y transiciones': ['G_DSCF4332', 'G_DSCF4334', 'G_DSCF4335', 'G_DSCF4336', 'G_DSCF4337', 'G_DSCF4338', 'G_DSCF4339', 'G_DSCF4351',
                               'G_DSCF4354', 'G_DSCF4365', 'G_DSCF4371', 'G_DSCF4390', 'G_DSCF4391', 'G_DSCF4392', 'G_DSCF4340', 'G_DSCF4400', 'G_DSCF4349'],
}
NOTE = {'G_DSCF4340': 'NO USAR: quemado en blanco', 'G_DSCF4400': 'NO USAR: pared blanca / desenfocado', 'G_DSCF4405': 'la pelota en la red es un FALLO: no usar como canasta',
        'v3': 'swish limpio 4,72–5,20 s; evitar fallo 8,66–9,33 s', 'v2': 'evitar fallo 8,3–10,5 s', 'G_DSCF4356': 'mucho desenfoque de movimiento',
        'G_DSCF4363': 'jugador de rojo entra y se queda: mal como cortinilla', 'G_DSCF4404': 'llegada con mochilas: transmite viaje (no usado, candidato)',
        'G_DSCF4390': 'siluetas a contraluz: atmosférico', 'G_DSCF4391': 'siluetas a contraluz: atmosférico', 'G_DSCF4350': 'equipo sentado junto: momento de grupo',
        'FM_DSCF4456': 'Alfred tirando (sin sonido útil)', 'FM_DSCF4457': 'Alfred tirando (sin sonido útil): match cut en V003', 'FM_DSCF4458': 'Alfred tirando',
        'vid2': 'pizarra: preparación', 'G_DSCF4366': 'bandeja disputada con banner OSE: plano 1 de la intro', 'G_DSCF4368': 'bandeja: BETTER PLAYERS',
        'G_DSCF4352': 'grupo mirando al aro: BETTER TEAM', 'G_DSCF4383': 'pista amplia limpia: E2A PRESENTS', 'G_DSCF4401': 'entrenador y equipo cenital'}
FOLDER = lambda n: ('BasquetGeneral' if n.startswith('G_') else 'BasquetPerfil' if n.startswith('P_') else 'Videos_OSE/FalloMicros' if n.startswith('FM_')
                    else 'Videos_OSE (tomas de voz)' if n[0].isdigit() else 'Material V001 (BasquetPerfil/BasquetGeneral)')
def key(src):
    if src in cues2.V001 or src in tl2.VOICE: return {'A0%d' % i: v for i, v in enumerate(
        ['', '01_Alfred_Hook', '02_Adria_Basketball_Culture', '03_Marcos_Team_Tours', '04_Alfred_Experience', '05_Adria_Custom_Program',
         '06_Alfred_Better_Players', '07_Adria_Better_Team', '08_Marcos_Bring_Your_Team'])}[src]
    if src.startswith('FM'): return 'FM_DSCF' + src[2:]
    if src[0] in 'GP' and src[1:].isdigit(): return src[0] + '_DSCF' + src[1:]
    return src
ramps = json.load(open('/tmp/ose2/pic3/ramps.json'))
def rows(version):
    shots = tl3.shots() if version == 'V003' else tl2.shots('D')
    out = []
    for s in shots:
        sid, a, b, src = s[:4]; si, sp = s[4], s[5]; z = s[6] if len(s) > 6 else 1.0
        if src in tl2.VOICE: si = (a - tl2.VOICE[src]) / FPS; sp = 1.0; kind = 'voz (lip sync)'
        else: kind = 'B-roll'
        if sp == 'ramp':
            span = ramps[sid]['src_span_s']; so = si + span; spd = 'rampa 1.0→0.5 (fotogramas reales 59,94)'
        else:
            so = si + (b - a) / FPS * sp; spd = 'x%.2f' % sp + (' (cámara lenta real, sin interpolación)' if sp < 1 else '')
        out.append(dict(shot=sid, rec_in=a / FPS, rec_out=b / FPS, src=key(src), src_in=si, src_out=so, speed=spd, zoom=z, kind=kind))
    return out
def founders(version):
    return sum(r['rec_out'] - r['rec_in'] for r in rows(version) if r['kind'].startswith('voz'))
use = {}
for v in ('V002', 'V003'):
    for r in rows(v): use.setdefault(r['src'], []).append(f"{v} {r['shot']} {r['src_in']:.2f}-{r['src_out']:.2f}s")
with open('FRAGMENTOS_catalogo_8_categorias.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['categoria', 'clip', 'carpeta', 'duracion_s', 'fps', 'mov_camara_p90', 'calidad_y_notas', 'uso_en_V002_V003 (in-out fuente)'])
    for cat, names in CAT.items():
        for n in names:
            m = mo.get(n, {}); fps = probe.get(n, ('',))[0].split(',')[2] if n in probe else ('59.94' if n[0] in 'Gv' or n == 'V1' else '')
            fps = {'60000/1001': '59.94', '30000/1001': '29.97'}.get(fps, fps)
            mv = m.get('p90'); mvq = '' if mv is None else ('estable' if mv < 1.5 else 'movida' if mv < 4 else 'muy movida')
            w.writerow([cat, n, FOLDER(n), m.get('dur', ''), fps, f"{mv} ({mvq})" if mv is not None else '', NOTE.get(n, ''), '; '.join(use.get(n, []))])
for v in ('V002', 'V003'):
    with open(f'TIMELINE_{v}.md', 'w') as fh:
        fh.write(f'# Timeline {v} (30 fps, 1140 fotogramas = 38,0 s)\n\n| plano | in | out | fuente | in fuente | out fuente | velocidad | zoom | tipo |\n|---|---|---|---|---|---|---|---|---|\n')
        for r in rows(v):
            fh.write(f"| {r['shot']} | {r['rec_in']:.2f} | {r['rec_out']:.2f} | {r['src']} | {r['src_in']:.2f} | {r['src_out']:.2f} | {r['speed']} | {r['zoom']} | {r['kind']} |\n")
        fh.write(f"\nFundadores en pantalla: {founders(v):.1f} s de 38,0 s ({founders(v) / 38 * 100:.0f} %).\n")
print('founders V002 %.2f V003 %.2f' % (founders('V002'), founders('V003')))
# SRT: full narration grouped like the V002 captions (narration identical in V002 and V003)
d = cues2.build('D'); caps = [c for c in d['cues'] if c['kind'] in ('cap', 'program')]
def ts(t): h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60; return f'{h:02d}:{m:02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}'
with open('E2A_X_OSE_Spain_Team_Tours_V002_V003_EN.srt', 'w') as fh:
    k = 0
    for c in caps:
        orig = {cues2.wt(tk, i): cues2.W[tk][i]['text'] for tk in cues2.W for i in range(len(cues2.W[tk]))}
        txt = 'E2A Spain Team Tours.' if c['kind'] == 'program' else ' '.join(orig.get(w['t'], w['text']) for l in c['lines'] for w in l['words'])
        k += 1; fh.write(f"{k}\n{ts(c['start'])} --> {ts(c['end'])}\n{txt}\n\n")
    k += 1; fh.write(f"{k}\n{ts(35.0)} --> {ts(37.6)}\nBRING YOUR TEAM TO SPAIN · DM US \"SPAIN\"\n\n")
