#!/usr/bin/env python3
"""E2A Graphics Engine V2.1: ONE file per play and ONE command from that file to the film.

  python3 tools/gev2/play21.py docs/graphics-engine-v2/kit/jugada.json --out /tmp/gev2/jugada        the whole way, as a draft
  python3 tools/gev2/play21.py jugada.json --check                                                   only read the file and say what a coach has to change
  --until play|bodies|edit|film    stop after that step          --final      film in full quality (default --draft: half size, quick look)
  --option NAME                    a second option of the file   --force      calculate again although nothing has changed
  --bundle DIR                     finished bundle to render from; it must hold the bodies of this play (default: made in <out>/bundle)
  --export "--range 0-89"          more options for the exporter (scripts/gev2-export.mjs), for example only the first three seconds (a piece is not judged)

play     the file is read and checked, scenario engine (offence as written, defence simulated), rules of the game, gate of the engine, events of the play
bodies   whole bodies, hands and ball (tools/gev2/bodies.py)
edit     camera by itself (profile social or tactical), effects from the events, texts at the marks of the play; linter and judges without a picture
film     bundle, export, judges with the picture
It stops at the first real fault and says in one sentence what it is and where to change it. Every step keeps its result: the next run starts at the first
step whose input (this file, the code behind it or the step before) has changed. <out>/informe.md: what was made, seconds per step, faults and warnings.
The play itself goes to template/tactical/plays/<id>.json, where every other tool of the engine finds it; a play that was not made from the same file is
never overwritten. Renders wait for tools/gev2/lock.sh; $GEV2_CPU = a command in front of long calculations (a queue of the machine).
Format of the file: docs/graphics-engine-v2/kit/JUGADA.md. Nothing is published here and a PASS is not an approval.
"""
import argparse
import copy
import difflib
import hashlib
import json
import math
import os
import re
import shlex
import subprocess
import sys
import time
from pathlib import Path

R = Path(__file__).resolve().parents[2]
G, TPL, KIT = R / 'tools/gev2', R / 'template', R / 'docs/graphics-engine-v2/kit'
PLAYS = TPL / 'tactical/plays'
for p in (G, G / 'tactics'):
    sys.path.insert(0, str(p))
NODE = ['node', '--experimental-strip-types', '--no-warnings', '--import', '../tools/lab/ball/json_hook.mjs']
STEPS = ('play', 'bodies', 'edit', 'film')
TOP = {'name', 'id', 'idea', 'teaches', 'seconds', 'possession', 'players', 'defence', 'actions', 'timing', 'options', 'moments', 'checks', 'mistakes', 'look', 'camera', 'effects', 'texts'}
#: camera profile -> style of the automatic direction, seconds of film without the last card, length of a shot is left to the director
PROFILE = {'social': {'style': 'signature', 'seconds': 12, 'look': 'signatureV2'}, 'tactical': {'style': 'tactical', 'seconds': 16, 'look': 'tacticalPro'}}
#: effects whose words come step by step on a picture that stands still: a running shot gives them no time
STILL_ONLY = {'decisionTree', 'breakdownChain'}
#: what an attacker can do, with the keys each one cannot do without (tools/gev2/tactics/scenario.py)
DO = {'pass': ('from', 'to'), 'handoff': ('from', 'to'), 'screen': ('who', 'on', 'for'), 'use': ('who', 'screen', 'path'), 'shoot': ('who', 'start'), 'pullup': ('who', 'start'), 'layup': ('who', 'start'), 'dunk': ('who', 'make'),
      **{k: ('who', 'path') for k in ('dribble', 'drive', 'cut', 'roll', 'pop', 'lift', 'drift', 'fill', 'space', 'relocate', 'jab', 'move', 'run', 'sprint', 'jog', 'walk')}}
KEYS = set('id who do from to path start end pace guess guess_end guess_set style speed arc lob eyes catch flight make contested hand cross plan splice screen kind on for near spot via set angle exit toward leave ref want use '
           'clear shoulder_speed before face'.split())
DEF = {'scheme': ('man', 'zone23'), 'one_pass': ('gap', 'deny'), 'ball_screen': ('drop', 'switch', 'hedge', 'show', 'blitz', 'ice'), 'on_ball': ('over', 'under', 'ice'), 'off_screen': ('trail', 'under', 'switch'), 'rotate': ('x-out',),
       **{k: None for k in ('help', 'hug', 'delay', 'shade', 'closeout', 'reaction', 'braking', 'meet', 'recover', 'trail', 'hip', 'tag_gap')}}
STYLES = ('chest', 'bounce', 'overhead', 'handoff')
EVENTS = {'beat', 'help', 'start', 'end'}                              # marks the simulated defence gives; more of them: help.set, tag, switch, contact.<screen>


class Fault(Exception):
    """one sentence for the coach: what is wrong and what to change"""


def say(x):
    print(x, flush=True)


def near(x, among):
    m = difflib.get_close_matches(str(x), [str(a) for a in among], 1, 0.6)
    return f' ¿Querías decir "{m[0]}"?' if m else ''


def kit(name):
    return {k: v for k, v in json.loads((KIT / f'{name}.json').read_text()).items() if not k.startswith('_')}


# ------------------------------------------------------------------------------------------------ reading the file
def read(path):
    try:
        return json.loads(Path(path).read_text())
    except FileNotFoundError:
        raise Fault(f'No encuentro el archivo {path}.')
    except json.JSONDecodeError as e:
        raise Fault(f'El archivo no se puede leer: línea {e.lineno}, columna {e.colno} ({e.msg}). Suele faltar una coma o unas comillas justo antes.')


def option(d, name):
    """the file with a second option in it: everything up to the action named in "from" stays, then the option goes on in its own way"""
    L = d.get('options') or []
    o = next((q for q in L if q.get('name') == name), None)
    if o is None:
        raise Fault(f'La jugada no tiene la segunda opción "{name}".' + (f' Tiene: {", ".join(q.get("name", "?") for q in L)}.' if L else ' No tiene ninguna.'))
    d = copy.deepcopy(d)
    ids = [a.get('id') for a in d['actions']]
    if o.get('from'):
        if o['from'] not in ids:
            raise Fault(f'La opción "{name}" empieza en la acción "{o["from"]}", que no existe.{near(o["from"], ids)}')
        d['actions'] = d['actions'][:ids.index(o['from'])]
    d['actions'] += copy.deepcopy(o.get('actions') or [])
    d['id'] = f'{d["id"]}-{o.get("id", name)}'
    d['name'] = f'{d["name"]}: {o.get("title", name)}'
    for k in ('defence', 'texts', 'possession', 'look', 'camera', 'timing'):
        if k in o:
            d[k] = {**(d.get(k) or {}), **o[k]} if isinstance(o[k], dict) else o[k]
    d['checks'], d['moments'], d['seconds'] = o.get('checks', []), o.get('moments', {}), o.get('seconds', d.get('seconds'))
    d.pop('options')
    return d


def check(d):
    """every fault of the file that can be seen without calculating anything -> [sentence]"""
    F, P = [], d.get('players') or {}
    add = F.append
    for k in d:
        if not k.startswith('_') and k not in TOP:
            add(f'No conozco el apartado "{k}".{near(k, TOP)}')
    for k, what in (('name', 'un nombre'), ('id', 'un identificador'), ('players', 'los jugadores'), ('possession', 'quién tiene el balón'), ('actions', 'las acciones')):
        if not d.get(k):
            add(f'Falta "{k}": {what}.')
    if d.get('id') and not re.fullmatch(r'gev2-[a-z0-9]+(-[a-z0-9]+)*', str(d['id'])):
        add(f'El identificador "{d["id"]}" tiene que empezar por "gev2-" y llevar solo minúsculas, números y guiones, por ejemplo "gev2-mi-jugada".')
    O, X = [f'O{i}' for i in range(1, 6)], [f'X{i}' for i in range(1, 6)]
    for i in P:
        if i not in O + X:
            add(f'"{i}" no es un jugador: el ataque son O1 a O5 y la defensa X1 a X5.')
    if P:
        for i in O + X:
            if i not in P:
                add(f'Falta el jugador {i}: siempre se juega cinco contra cinco.')
    at = {}
    for i in O:
        q = (P.get(i) or {}).get('at')
        if i in P and not (isinstance(q, list) and len(q) == 2 and all(isinstance(v, (int, float)) for v in q)):
            add(f'{i} no tiene sitio de salida: escribe "at": [x, y] en metros.')
        elif i in P:
            at[i] = q
            if abs(q[0]) > 7.5 or not 0 <= q[1] <= 14:
                add(f'{i} empieza fuera de la pista ({q[0]}, {q[1]}): x va de -7.5 a 7.5 (0 = centro) e y de 0 (línea de fondo) a 14 (medio campo).')
    L = list(at)
    for n, a in enumerate(L):
        for b in L[n + 1:]:
            if math.dist(at[a], at[b]) < 1.0:
                add(f'{a} y {b} empiezan a {math.dist(at[a], at[b]):.1f} m uno del otro: sepáralos al menos 1 m.')
    men = [(P.get(x) or {}).get('guards') for x in X if x in P]
    for o in O:
        if P and all(x in P for x in X) and men.count(o) != 1:
            add(f'{"Nadie defiende a " + o if not men.count(o) else o + " tiene " + str(men.count(o)) + " defensores"}: cada X lleva "guards" con un atacante distinto.')
    b = d.get('possession') or {}
    if b and b.get('ball') not in O:
        add(f'"possession.ball" tiene que ser uno de O1 a O5; pone "{b.get("ball")}".')
    c = b.get('shotClock')
    if c is not None and not (isinstance(c, (int, float)) and 0 < c <= 24):
        add(f'El reloj de posesión va de 0 a 24 segundos; pone {c}.')
    for i, h in (b.get('hands') or {}).items():
        if h not in ('R', 'L'):
            add(f'La mano de {i} es "R" (derecha) o "L" (izquierda); pone "{h}".')
    sec = d.get('seconds', 8)
    if not (isinstance(sec, (int, float)) and 3 <= sec <= 14):
        add(f'"seconds" es la duración de la jugada: entre 3 y 14; pone {sec}.')
    ids, start = [], ((d.get('timing') or {}).get('start') or {})
    for n, a in enumerate(d.get('actions') or []):
        nm = a.get('id', f'número {n + 1}')
        if not a.get('id'):
            add(f'La acción {nm} no tiene "id": ponle un nombre corto, los tiempos de las demás lo usan.')
        elif a['id'] in ids:
            add(f'Hay dos acciones con el nombre "{nm}".')
        ids.append(a.get('id'))
        if a.get('do') not in DO:
            add(f'La acción "{nm}" pide "{a.get("do")}", que no existe.{near(a.get("do"), DO)} Puede ser: {", ".join(sorted(DO))}.')
            continue
        for k in DO[a['do']]:
            if a.get(k) in (None, [], '') and not (k == 'start' and a.get('id') in start):
                add(f'A la acción "{nm}" ({a["do"]}) le falta "{k}".')
        for k in a:
            if k not in KEYS and not k.startswith('_'):
                add(f'La acción "{nm}" tiene "{k}", que no existe.{near(k, KEYS)}')
        for k in ('who', 'from', 'to', 'for'):
            if a.get(k) and a[k] not in O:
                add(f'La acción "{nm}": "{k}" tiene que ser un atacante (O1 a O5); pone "{a[k]}".')
        if a.get('on') and a['on'] not in X:
            add(f'La acción "{nm}": se bloquea a un defensor (X1 a X5); pone "{a["on"]}".')
        if a.get('style') and a['style'] not in STYLES:
            add(f'El pase "{nm}" no puede ser "{a["style"]}": {", ".join(STYLES)}.')
        for q in a.get('path') or []:
            if not (isinstance(q, list) and len(q) >= 2 and all(isinstance(v, (int, float)) for v in q[:2])):
                add(f'El camino de "{nm}" son puntos [x, y] en metros; no entiendo {q}.')
            elif abs(q[0]) > 7.5 or not 0 <= q[1] <= 14:
                add(f'El camino de "{nm}" sale de la pista en ({q[0]}, {q[1]}).')
        s = start.get(a.get('id'), a.get('start'))
        for w in re.findall(r'[A-Za-z_]\w*(?=\.)', s) if isinstance(s, str) else []:
            if w not in ids and w not in EVENTS | {'contact'} and a.get('guess') is None:
                later = w in [q.get('id') for q in d['actions']]
                add(f'La acción "{nm}" espera a "{w}", ' + (f'que está más abajo en la lista: pon "{w}" antes.' if later else f'que no es ninguna acción.{near(w, [i for i in ids if i])}'))
    for k in start:
        if k not in ids:
            add(f'"timing.start" habla de la acción "{k}", que no existe.{near(k, [i for i in ids if i])}')
    for k, v in (d.get('defence') or {}).items():
        if k not in DEF:
            add(f'La defensa no conoce "{k}".{near(k, DEF)}')
        elif DEF[k] and v not in DEF[k]:
            add(f'"defence.{k}" puede ser {", ".join(DEF[k])}; pone "{v}".')
    k = d.get('look') or {}
    for key, name in (('style', 'looks'), ('light', 'luces'), ('kits', 'equipaciones')):
        if isinstance(k.get(key), str) and k[key] not in kit(name):
            add(f'"look.{key}": no hay "{k[key]}" en {name}.json.{near(k[key], kit(name))} Hay: {", ".join(kit(name))}.')
    if k.get('court') and not isinstance(k['court'], dict):
        add('"look.court" son los colores de la pista, por ejemplo {"key": "#0F5245", "wood": "clearMaple"}.')
    elif k.get('court'):
        woods = sorted(set(re.findall(r"wood: '(\w+)'", (TPL / 'src/gev2/styles.ts').read_text())))
        if k['court'].get('wood', woods[0]) not in woods:
            add(f'"look.court.wood": no hay madera "{k["court"]["wood"]}".{near(k["court"]["wood"], woods)} Hay: {", ".join(woods)}.')
        for q, v in k['court'].items():
            if isinstance(v, str) and v.startswith('#') and not re.fullmatch(r'#[0-9A-Fa-f]{6}', v):
                add(f'"look.court.{q}": el color "{v}" se escribe con seis cifras, por ejemplo "#0B1C3D".')
    c = d.get('camera') or {}
    if c.get('profile', 'social') not in PROFILE:
        add(f'La cámara es "social" o "tactical"; pone "{c.get("profile")}".')
    if not (d.get('effects', 'auto') in ('auto', 'none') if isinstance(d.get('effects', 'auto'), str) else isinstance(d['effects'], list)):
        add('"effects" es "auto", "none" o una lista de efectos.')
    t = d.get('texts') or {}
    if len(t.get('hook') or []) > 2:
        add('El gancho ("texts.hook") tiene como mucho dos líneas.')
    for q in t.get('hook') or []:
        if len(q) > 14:
            add(f'La línea del gancho "{q}" tiene {len(q)} letras: con más de 14 no se lee en el móvil.')
    for q in t.get('lines') or []:
        if 'at' not in q or not q.get('text'):
            add(f'Cada frase de "texts.lines" lleva "at" (cuándo) y "text" (qué): {q}.')
        elif len(q['text']) > 84:
            add(f'La frase "{q["text"][:30]}..." es demasiado larga para dos líneas (84 letras).')
    return F


def scenario_of(d):
    """parameter file -> spec of the scenario engine (tools/gev2/tactics/scenario.py)"""
    P, A = d['players'], copy.deepcopy(d['actions'])
    for a in A:
        a.update({'start': v for k, v in ((d.get('timing') or {}).get('start') or {}).items() if k == a.get('id')})
    b = d['possession']
    s = {'id': d['id'], 'title': d['name'], 'concept': d.get('idea', ''), 'teaches': d.get('teaches', ''), 'target': d.get('teaches', '')[:60], 'duration': float(d.get('seconds', 8)), 'ball': b['ball'], 'live': b.get('live', True)}
    for k in ('shotClock', 'hands'):
        if k in b:
            s[k] = b[k]
    s['offence'] = {k: v for k, v in P.items() if k[0] == 'O'}
    s['defence'] = {k: v for k, v in P.items() if k[0] == 'X'}
    s['coverage'] = {'scheme': 'man', **(d.get('defence') or {})}
    s.update({'actions': A, 'expect': d.get('checks') or [], 'key_moments': d.get('moments') or {}, 'mistakes': d.get('mistakes') or []})
    return s


# ------------------------------------------------------------------------------------------------ steps
class Run:
    def __init__(self, src, d, a):
        self.d, self.a, self.src, self.out = d, a, Path(src), Path(a.out)
        self.id = d['id']
        self.play, self.intel = PLAYS / f'{self.id}.json', PLAYS / f'{self.id}.intel.json'
        self.anim, self.edit, self.film = self.out / 'anim', self.out / 'edit.json', self.out / f'{self.id}.mp4'
        self.env = {**os.environ, 'GEV2_ANIM': str(self.anim), 'OMP_NUM_THREADS': '1'}
        self.cache_file = self.out / 'cache.json'
        self.cache = json.loads(self.cache_file.read_text()) if self.cache_file.exists() and not a.force else {}
        self.rows, self.notes, self.key = [], [], ''

    def sh(self, cmd, cwd=TPL, ok=(0,), long=False, env=None):
        pre = shlex.split(os.environ.get('GEV2_CPU', '')) if long else []
        r = subprocess.run([*pre, *[str(c) for c in cmd]], cwd=cwd, capture_output=True, text=True, env=env or self.env)
        (self.out / 'log.txt').open('a').write(f'$ {" ".join(str(c) for c in cmd)[:400]}\n{r.stdout[-6000:]}\n{r.stderr[-3000:]}\n')
        if ok is not None and r.returncode not in ok:
            tool = next((Path(str(c)).name for c in cmd if str(c).endswith(('.py', '.mts', '.mjs', '.sh'))), str(cmd[0]))
            last = [q.strip() for q in (r.stderr or r.stdout).splitlines() if re.search(r'Error|error|FAIL', q)] or [(r.stderr or r.stdout).strip()[-200:]]
            raise Fault(f'La herramienta {tool} ha fallado: {last[0][:300]} (todo en {self.out / "log.txt"}).')
        return r

    def step(self, name, parts, code, makes, work):
        """runs `work` when its input, the code behind it or the step before has changed, or a result is missing"""
        h = hashlib.sha1((self.key + json.dumps(parts, sort_keys=True)).encode())
        for f in sorted(p for c in code for p in (Path(c).rglob('*') if Path(c).is_dir() else [Path(c)]) if p.suffix in ('.py', '.ts', '.tsx', '.mts', '.mjs') and '__pycache__' not in str(p)):
            h.update(f.read_bytes())
        self.key, t, old = h.hexdigest()[:16], time.time(), self.cache.get(name) or {}
        kept = old.get('key') == self.key and all(Path(m).exists() for m in makes)
        if kept:
            res = old['said']
        else:
            res = work()
            self.cache[name] = {'key': self.key, 'said': res}
            self.cache_file.write_text(json.dumps(self.cache, indent=1))
        s = time.time() - t
        self.rows.append((name, s, 'guardado' if kept else 'hecho', res))
        say(f'{name:7s} {s:6.1f} s  {"(guardado) " if kept else ""}{res}')

    # ---- play
    def make_play(self):
        import intel as IN
        import scenario as SC
        spec, mark = scenario_of(self.d), f'play21:{self.src.name}'
        if self.play.exists():
            was = json.loads(self.play.read_text()).get('madeBy')
            if was != mark:
                raise Fault(f'Ya existe una jugada "{self.id}" que no viene de este archivo. Cambia "id" y no se pierde nada.')
        try:
            play, S = SC.build(spec)
        except SC.Missing as e:
            raise Fault(f'Una acción espera a "{e}", pero eso no ocurre en esta jugada (la defensa no hace ese movimiento o la acción no existe). Cambia su "start" o la defensa.')
        except (KeyError, ValueError, TypeError, IndexError) as e:
            raise Fault(f'El motor no entiende la jugada: {type(e).__name__} {e}. Compárala con kit/jugada.json.')
        play['madeBy'] = mark
        rep = SC.validate(play, spec)
        (self.out / 'escenario.json').write_text(json.dumps(spec, indent=1, ensure_ascii=False))
        (self.out / 'jugada.txt').write_text(SC.summary(rep))
        self.facts(play, rep)
        it = IN.analyse(play)
        if it.get('rejected'):
            self.notes.append(f'{len(it["rejected"])} momentos no son verdad en el movimiento y no se usan')
        tmp = [self.out / self.play.name, self.out / self.intel.name]
        for f, x in zip(tmp, (play, it)):
            f.write_text(json.dumps(x, separators=(',', ':')))
        r = self.sh([*NODE[:3], 'scripts/test-play.mts', tmp[0]], ok=None)
        bad = [q.strip() for q in (r.stdout + r.stderr).splitlines() if re.search(r'\bFAIL\b|✗', q)]
        if r.returncode:
            raise Fault(f'El control del motor no la acepta: {" / ".join(bad[:2]) or (r.stderr or r.stdout).strip()[-300:]}')
        for f, x in zip(tmp, (self.play, self.intel)):
            os.replace(f, x)
        m = play['marks']
        fin = next((k for k in m if k.endswith('.release') and m[k] == max(v for q, v in m.items() if q.endswith('.release'))), None)
        return f'{len(it["events"])} momentos, velocidad máxima {rep["vmax"]:.1f} m/s, último tiro o pase a los {m.get(fin, 0):.1f} s, {sum(e["ok"] for e in rep["expected"])}/{len(rep["expected"])} comprobaciones'

    def facts(self, play, rep):
        """first real fault of the basketball, in the words of a coach"""
        for n in play['notes']:
            if 'had to wait' in n:
                raise Fault(f'Dos acciones del mismo jugador se pisan ({n}). Retrasa la segunda.')
        for s in rep['screens']:
            if s['verdict'] != 'LEGAL':
                raise Fault(f'El bloqueo de {s["who"]} a {s["on"]} es falta ({"; ".join(s["problems"]) or s["verdict"]}): tiene que estar quieto antes del contacto. Empieza antes el bloqueo o retrasa a quien lo usa.')
        g = rep['min_gap']
        if g[0] < 0.5:
            raise Fault(f'{g[1]} y {g[2]} ocupan el mismo sitio a los {g[3]:.1f} s ({g[0]:.2f} m): separa sus caminos.')
        if rep['vmax'] > 7.0:
            w = max(rep['kinematics'], key=lambda i: rep['kinematics'][i]['vmax'])
            raise Fault(f'{w} tendría que correr a {rep["vmax"]:.1f} m/s (un jugador llega a 7): dale más tiempo o acorta su camino.')
        for f in rep['lint']['findings']:
            if f['cls'] == 'ERROR':
                raise Fault(f'{f["player"]} se mueve de una forma imposible entre los {f["t0"]:.1f} y los {f["t1"]:.1f} s ({f["what"]}).')
        for e in rep['expected']:
            if not e['ok']:
                raise Fault(f'La jugada no cumple lo que pides en "checks": "{e["says"]}" (medido: {e["value"]}).')
        cl, m = self.d['possession'].get('shotClock'), play['marks']
        b = next((q for q in play['ball'] if q['type'] in ('shot', 'layup')), None)
        if cl and b and b['t0'] > cl:
            raise Fault(f'El tiro sale a los {b["t0"]:.1f} s y al empezar quedaban {cl:g}: la posesión se acaba antes. Sube "shotClock" o acelera la jugada.')
        if b is None:
            self.notes.append('la jugada no acaba en tiro')
        self.notes += [w['text'] for w in rep['spacing']['warnings'][:3]]
        for q in (self.d.get('texts') or {}).get('lines') or []:
            self.when(q['at'], m, q['text'])

    @staticmethod
    def when(x, marks, what=''):
        import scenario as SC
        try:
            return SC.ev(x, marks)
        except SC.Missing as e:
            raise Fault(f'La frase "{what[:40]}" sale en "{e}", que no existe en la jugada.{near(str(e), marks)} Hay: {", ".join(list(marks)[:18])}...')

    # ---- bodies
    def make_bodies(self):
        self.anim.mkdir(parents=True, exist_ok=True)
        r = self.sh([sys.executable, G / 'bodies.py', self.id, '--out', self.anim, '--jobs', '1'], cwd=R, ok=None, long=True)
        f = self.anim / f'{self.id}.bodies.json'
        if not f.exists() or not (self.anim / f'{self.id}.anim.json').exists():
            raise Fault(f'No se han podido calcular los cuerpos: {(r.stdout + r.stderr).strip()[-400:]}')
        rep = json.loads(f.read_text())['final']
        b, o = rep['ball'], rep['behaviour']['overlap_frames']
        n = b.get('errors', b.get('n_errors', 0))
        n = len(n) if isinstance(n, list) else n
        if n:
            raise Fault(f'El balón tiene {n} errores en los cuerpos finales (detalle en {f}). Suele ser un pase o un bote demasiado junto al siguiente: separa esos dos tiempos unas décimas.')
        if o:
            self.notes.append(f'{o} fotogramas con dos cuerpos que se tocan demasiado')
        for q in self.anim.glob(f'{self.id}.*.anim.json'):                    # steps on the way: 4 MB that no film needs
            q.unlink()
        return f'0 errores de balón, {o} fotogramas con cuerpos solapados'

    # ---- edit
    def make_edit(self):
        d, P = self.d, PROFILE[(self.d.get('camera') or {}).get('profile', 'social')]
        c, look = d.get('camera') or {}, d.get('look') or {}
        plan, fx = self.out / 'plan.json', self.out / 'fx.json'
        self.sh([*NODE, 'scripts/gev2-cam.mts', 'auto', self.id, plan, '--style', P['style'], '--seconds', c.get('seconds', P['seconds'])])
        E = {'format': c.get('format', 'reel'), 'fps': 30, 'tier': 'PRODUCTION', **json.loads(plan.read_text())}
        base = {}
        import kit as K
        for key, name in (('style', 'looks'), ('light', 'luces'), ('kits', 'equipaciones')):
            v = look.get(key, P['look'] if key == 'style' else None)
            if v:
                base = K.merge(base, kit(name)[v]['shot'] if isinstance(v, str) else {'overrides': {key: v}})
        if look.get('court'):
            base = K.merge(base, {'overrides': {'court': look['court']}})
        play = json.loads(self.play.read_text())
        if 'shotClock' in play:
            base['shotClock'] = play['shotClock']
        E['shots'] = [{**s, **base} for s in E['shots']]
        at, slots = 0.0, []
        for s in E['shots']:
            slots.append((at, s))
            at += round(s['duration'] * E['fps']) / E['fps']
        n = self.effects(E, slots, fx)
        T, marks = d.get('texts') or {}, play['marks']
        E['layers'], over = [], at
        if T.get('hook'):
            E['layers'].append({'type': 'hook', 't0': 0.1, 't1': round(min(slots[0][1]['duration'] - 0.1, 2.6), 2), 'args': {**({'kicker': T['kicker']} if T.get('kicker') else {}), 'lines': T['hook'], 'accent': len(T['hook']) - 1, 'size': 138}})
        cues = []
        for q in sorted(T.get('lines') or [], key=lambda q: self.when(q['at'], marks, q['text'])):
            t = self.seconds(slots, self.when(q['at'], marks, q['text']))
            if t is None:
                self.notes.append(f'la frase "{q["text"]}" cae en un momento que la película no enseña')
                continue
            cues.append([max(t, cues[-1][1] + 0.05 if cues else 0.0), 0, q['text']])
            cues[-1][1] = cues[-1][0] + max(1.1, 0.06 * len(q['text']) + 0.35)          # time to read it once
        for i, q in enumerate(cues):
            q[1] = min(q[1], over)
            if q[1] - q[0] < 0.6:
                self.notes.append(f'la frase "{q[2]}" no cabe antes del final')
        cues = [q for q in cues if q[1] - q[0] >= 0.6]
        if cues:
            E['layers'].append({'type': 'subtitles', 'args': {'cues': [{'t0': round(a, 2), 't1': round(b, 2), 'text': t} for a, b, t in cues]}})
        if T.get('closing'):
            E['shots'].append({**base, 'play': play, 'anim': f'gev2/anim/{self.id}.anim.json', 'duration': 2.3, 'still': 'navy', 'camera': [{'at': 0, 'rig': {'type': 'orbit', 'target': [0, 5, 1], 'dist': 13.5, 'pitch': 58, 'yaw': 14, 'fov': 42}}]})
            E['cuts'] = [{'after': len(E['shots']) - 2, 'type': 'navyCurtain'}]
            E['layers'].append({'type': 'closing', 't0': round(at + 0.0, 2), 'args': {'line': T['closing']}})
        self.edit.write_text(json.dumps(E))
        r = self.sh(['node', 'scripts/gev2-export.mjs', self.edit, self.out / 'x.mp4', '--lint'], ok=None)
        bad = [q for q in r.stdout.splitlines() if q.startswith('FAIL')]
        if bad or r.returncode:
            raise Fault(f'El montaje no cumple una regla: {bad[0] if bad else (r.stderr or r.stdout).strip()[-300:]}')
        self.judges('qc', None)
        return f'{len(E["shots"])} planos, {at + (2.3 if T.get("closing") else 0):.1f} s, {n} efectos, {len(cues)} frases'

    @staticmethod
    def seconds(slots, t):
        """second of the film that shows this second of the play for the first time"""
        for at, s in slots:
            T = s['time']
            if T[0][1] - 1e-6 <= t <= T[-1][1] + 1e-6:
                for (a, u), (b, v) in zip(T, T[1:]):
                    if u <= t <= v:
                        return at + a + (b - a) * ((t - u) / (v - u) if v > u else 0)
                return at
        return None

    def effects(self, E, slots, fx):
        """effects of the director, each one in the first shot that shows its moment long enough; one per shot, none on the hook"""
        w = self.d.get('effects', 'auto')
        if w == 'none':
            return 0
        if w == 'auto':
            self.sh([*NODE, 'scripts/gev2-vfx.mts', 'direct', self.id, fx, '--anims', self.anim, '--no-freeze', '--ideas', '4'])
            w = [{'effect': b['effect'], **({'event': b['event']} if b.get('event') else {'players': b['players']}), 't': b['t']} for b in json.loads(fx.read_text())['beats'] if b.get('effect') and b['effect'] not in STILL_ONLY]
        used, n = set(), 0
        for v in w:
            v = dict(v)
            t = v.pop('t', None) or [0, 0]
            for i, (at, s) in enumerate(slots):
                a = self.seconds([(0.0, s)], t[0])
                if a is None or i in used or s['duration'] - a < 1.0:
                    continue
                b = self.seconds([(0.0, s)], t[1])
                b = min(s['duration'] - 0.1, max(b if b is not None else s['duration'], a + 1.2))
                s.setdefault('vfx', []).append({**v, 'clip': [round(a, 2), round(b, 2)]})
                used.add(i)
                n += 1
                break
        self.edit.write_text(json.dumps(E))
        self.sh([*NODE, 'scripts/gev2-cam.mts', 'fill', self.edit, self.edit])
        F = json.loads(self.edit.read_text())
        E['shots'] = F['shots']
        return n

    def judges(self, name, video):
        cmd = [sys.executable, G / 'qc/run.py', '--spec', self.edit, '--out', self.out / name]
        r = self.sh([*cmd, *(['--video', video] if video else [])], cwd=R, ok=None)
        f = self.out / name / 'qc.json'
        if not f.exists():
            raise Fault(f'Los jueces no han podido trabajar: {(r.stderr or r.stdout).strip()[-300:]}')
        q = json.loads(f.read_text())
        F = [x for x in q['findings'] if x['level'] == 'FAIL']
        W = {}
        for x in q['findings']:
            if x['level'] == 'WARN':
                W.setdefault((x['cat'], x['code'], x.get('shot')), []).append(x)
        self.notes += [f'{L[0]["cat"]}, {L[0]["code"]}{" (%.1f s)" % L[0]["t"] if "t" in L[0] else ""}: {L[0]["text"]}' + (f' (y {len(L) - 1} más en ese plano)' if len(L) > 1 else '') for L in W.values()][:10]
        if F:
            raise Fault(f'{len(F)} fallos de los jueces; el primero ({F[0]["cat"]}, {F[0]["code"]}{", segundo %.1f" % F[0]["t"] if "t" in F[0] else ""}): {F[0]["text"]}')
        return q

    # ---- film
    def make_film(self):
        b = Path(self.a.bundle) if self.a.bundle else self.out / 'bundle'
        if not self.a.bundle:
            self.sh(['bash', 'scripts/gev2-bundle.sh', b], long=True, env={'GEV2_SEQ': '/none', **self.env})
        elif not (b / f'public/gev2/anim/{self.id}.anim.json').exists():
            raise Fault(f'El paquete {b} no lleva los cuerpos de {self.id}: quita --bundle y se prepara uno.')
        self.sh(['node', 'scripts/gev2-export.mjs', self.edit, self.film, '--preset', 'reel' if self.a.final else 'draft', '--serve', b, '--budget', '50', *shlex.split(self.a.export)])            # short turns at the lock: others wait too
        if not self.film.exists():
            raise Fault('La exportación ha terminado sin película; mira log.txt.')
        if '--range' in self.a.export:                                            # seconds of a piece do not match the seconds of the edit
            return f'{self.film} ({self.film.stat().st_size / 1e6:.1f} MB), solo un trozo: los jueces de la imagen necesitan la película entera'
        q = self.judges('qc-film', self.film)
        return f'{self.film} ({self.film.stat().st_size / 1e6:.1f} MB), jueces {q["verdict"]}'

    def report(self, fault=None):
        L = [f'# {self.d["name"]}', '', f'Jugada `{self.id}` de `{self.src.name}`' + (f', opción "{self.a.option}"' if self.a.option else '') + '.', '', '| Paso | Segundos | | Resultado |', '|---|---|---|---|']
        L += [f'| {n} | {s:.1f} | {k} | {r} |' for n, s, k, r in self.rows]
        L += ['', f'**Parado:** {fault}' if fault else 'Sin fallos. No es una aprobación: hay que mirarla.']
        if self.notes:
            L += ['', 'Avisos:', *[f'- {n}' for n in dict.fromkeys(self.notes)]]
        (self.out / 'informe.md').write_text('\n'.join(L) + '\n')

    def go(self):
        until, d = STEPS.index(self.a.until), self.d
        T, S = G / 'tactics', TPL / 'src/gev2'
        todo = [('play', {k: d.get(k) for k in ('id', 'name', 'seconds', 'possession', 'players', 'defence', 'actions', 'timing', 'checks', 'moments')}, [T], [self.play, self.intel], self.make_play),
                ('bodies', {}, [G / 'bodies.py', G / 'anim.py', G / 'motion', G / 'ball', TPL / 'scripts/gev2-bake-v33.mts'], [self.anim / f'{self.id}.anim.json'], self.make_bodies),
                ('edit', {k: d.get(k) for k in ('look', 'camera', 'effects', 'texts')}, [S / 'cam', S / 'vfx', S / 'edit', G / 'qc', G / 'kit.py', Path(__file__)], [self.edit], self.make_edit),
                ('film', {'final': self.a.final, 'bundle': self.a.bundle, 'export': self.a.export}, [S, TPL / 'scripts/gev2-export.mjs'], [self.film], self.make_film)]
        for x in todo[:until + 1]:
            self.step(*x)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('file')
    p.add_argument('--out')
    p.add_argument('--until', choices=STEPS, default='film')
    p.add_argument('--draft', dest='final', action='store_false')
    p.add_argument('--final', dest='final', action='store_true')
    p.add_argument('--option')
    p.add_argument('--check', action='store_true')
    p.add_argument('--force', action='store_true')
    p.add_argument('--bundle')
    p.add_argument('--export', default='')
    p.set_defaults(final=False)
    a = p.parse_args()
    run = None
    try:
        d = read(a.file)
        F = check(d)
        if not F and a.option:
            d = option(d, a.option)
            F = check(d)
        if not F and a.check:
            for o in d.get('options') or []:
                F += [f'Opción "{o.get("name")}": {x}' for x in check(option(d, o.get('name')))]
        if F:
            say(f'{a.file}: {len(F)} cosas que cambiar')
            for x in F:
                say(f'  - {x}')
            sys.exit(1)
        if a.check:
            say(f'{a.file}: se entiende. {len(d["actions"])} acciones, {len(d.get("options") or [])} segundas opciones.')
            return
        a.out = os.path.abspath(a.out or f'/tmp/gev2/play21/{d["id"]}')
        Path(a.out).mkdir(parents=True, exist_ok=True)
        run = Run(a.file, d, a)
        run.go()
        run.report()
        say(f'Informe: {run.out / "informe.md"}')
    except Fault as e:
        if run:
            run.report(e)
        say(f'PARADO: {e}')
        sys.exit(1)


if __name__ == '__main__':
    main()
