#!/usr/bin/env python3
"""E2A Graphics Engine V2.1: ONE file per play and ONE command from that file to the film.

  python3 tools/gev2/play21.py docs/graphics-engine-v2/kit/jugada.json --out /tmp/gev2/jugada        the whole way, as a draft
  python3 tools/gev2/play21.py jugada.json --check                                                   only read the file and say what a coach has to change
  --until play|bodies|edit|film    stop after that step          --final      film in full quality (default --draft: half size, quick look)
  --option NAME                    a second option of the file   --force      calculate again although nothing has changed
  --bodies DIR                     finished bodies of this play (they are checked, not calculated again)
  --bundle DIR                     finished bundle to render from; it must hold the bodies of this play (default: made in <out>/bundle)
  --export "--range 0-89"          more options for the exporter (scripts/gev2-export.mjs), for example only the first three seconds (a piece is not judged)

play     the file is read and checked, scenario engine (offence as written, defence simulated), rules of the game, gate of the engine, events of the play
bodies   whole bodies, hands and ball (tools/gev2/bodies.py)
edit     the montage of V2.1: A the whole play once at real speed (the hook over its first 1.6 s), B one marked REPLAY of the moment that decides, slow and with one stop, one effect,
         one or two lines, C the card, 1.5 s; music of the repository, the ball falls through the net on its drop; linter and judges without a picture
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
import shutil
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
TOP = {'name', 'id', 'idea', 'teaches', 'seconds', 'possession', 'players', 'defence', 'actions', 'timing', 'options', 'moments', 'checks', 'mistakes', 'look', 'camera', 'effects', 'texts', 'music'}
#: camera profile -> seconds of film without the last card, look, music, cameras in order of preference: the play, what is left of it after a cut at a catch, the replay (`gev2-cam.mts fill`: the first one without a fault, else the one with the fewest)
PROFILE = {'social': {'seconds': 9, 'look': 'socialV21', 'music': 'cine-02', 'play': ('socialTrack', 'tacticalMainClose', 'sideline', 'best'), 'rest': ('socialTrack', 'socialLow', 'tacticalLow', 'best'), 'again': ('socialOrbit', 'tacticalLow', 'alongPass', 'tacticalMainClose')},
           'tactical': {'seconds': 11, 'look': 'tacticalV21', 'music': 'cine-01', 'play': ('best', 'tacticalWing', 'elevated'), 'rest': ('tacticalLow', 'tacticalMainClose', 'tacticalWing', 'elevated'), 'again': ('tacticalLow', 'tacticalWing', 'alongPass', 'tacticalMainClose', 'replay')}}
FPS = 30
#: the montage (s): hook, card and how much of it rises over the last picture; longest stop; share of the game at real speed (at least) and share of the film that stands still (at most)
HOOK, CARD, COVER, STOP, REAL, STILL = 1.6, 1.5, 0.25, 1.15, 0.6, 0.12
#: what explains why a man is free, strongest first, and the effect that shows it
WHY = {'double_team': (1.5, 'doubleTeam'), 'help_commit': (1.4, 'helpCommit'), 'screen_impact': (1.2, 'screenImpact'), 'advantage': (1.0, 'advantagePulse'), 'superiority': (0.9, 'superiority'), 'closeout': (0.6, 'closeoutDistance')}
#: heights of the frame a line may stand at (share): the usual place first, then where nobody's face is; the last ones, over the play, only while no title and no REPLAY stands there
LINE_Y = (0.7375, 0.765, 0.7, 0.665, 0.63, 0.24, 0.2, 0.165)
#: what a coach changes when a judge finds one of these
ADVICE = {'through each other': 'Dale más sitio a quien pasa junto al otro: en "use", "clear" (0.85 a 1.0 m), o mueve el punto del camino que queda más cerca.', 'slide': 'Suele ser un paso demasiado corto para el tiempo que tiene: alarga ese camino o baja su "pace".',
          'too-small': 'La jugada es demasiado ancha para esa vista: prueba "camera.view": "tacticalWing" o "tacticalLow".', 'impossible pass': 'Baja "speed" en ese pase.', 'shot clock': 'Sube "shotClock" o tira antes.'}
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
    if c.get('seconds') is not None and not (isinstance(c['seconds'], (int, float)) and 5 <= c['seconds'] <= 30):
        add(f'"camera.seconds" es la duración de la película sin la tarjeta: entre 5 y 30; pone {c["seconds"]}.')
    views = re.findall(r'^  (\w+): \{role:', (TPL / 'src/gev2/cam/presets.ts').read_text(), re.M) + ['best']
    for k in ('view', 'replayView'):
        if c.get(k) and c[k] not in views:
            add(f'"camera.{k}": no hay cámara "{c[k]}".{near(c[k], views)} Hay: {", ".join(views)}.')
    for k in c:
        if k not in ('profile', 'seconds', 'format', 'view', 'replay', 'replayView') and not k.startswith('_'):
            add(f'"camera" no conoce "{k}".{near(k, ("profile", "seconds", "format", "view", "replay", "replayView"))}')
    songs = [t['id'] for t in json.loads((R / 'music/cinematic/library.json').read_text())['tracks']]
    if d.get('music') and d['music'] not in songs + ['none']:
        add(f'"music": no hay "{d["music"]}".{near(d["music"], songs)} Hay: none, {", ".join(songs)}.')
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
        if q.get('in') not in (None, 'play', 'replay'):
            add(f'La frase "{(q.get("text") or "")[:30]}": "in" es "play" (la jugada entera) o "replay" (la repetición); pone "{q["in"]}".')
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


# ------------------------------------------------------------------------------------------------ the montage of V2.1
def flights(play):
    """passes and shots of the play in order, each with who throws"""
    return [{**b, 'from': b.get('from', b.get('player'))} for b in play['ball'] if b['type'] in ('pass', 'shot', 'layup')]


def decisive(play, events, at=None, only=None):
    """the moment the replay explains -> (event or None, the flight that answers it, play second at which time stands still: the last picture before the ball leaves the hand)
    at = a play second named in the file ("camera.replay"); only = the event the file itself asks an effect for"""
    F, best = flights(play), None
    if not F:
        return None, None, None
    if at is not None:
        f = next((f for f in F if f['t0'] > at - 0.02), F[-1])
        near_ = [e for e in events if e['type'] in WHY and e['t0'] - 0.1 <= at <= e['t1'] + 0.3]
        return max(near_, key=lambda e: WHY[e['type']][0] * (0.5 + 0.5 * e.get('score', 1)), default=None), f, round(min(at, f['t0'] - 0.04), 3)
    # the pass that gives the shot, and the man of its receiver who has gone to help before it: this is why he is free, nothing explains more
    last = next((f for f in reversed(F) if f['type'] == 'pass'), None)
    left = [e for e in events if last and e['type'] == 'help_commit' and e['players'][2:3] == [last['to']] and e['t0'] + 0.3 < last['t0'] < e['t1'] + 1.3 and only in (None, e['id'])]
    if left:
        return left[-1], last, round(last['t0'] - 0.06, 3)
    for e in events:
        if e['type'] not in WHY or (only and e['id'] != only):
            continue
        for f in F:                                               # the ball leaves while it is true or right after it: this is the answer to it
            if not e['t0'] + 0.1 < f['t0'] < e['t1'] + 0.5:
                continue
            w = WHY[e['type']][0] * (0.5 + 0.5 * e.get('score', 1)) - 0.4 * max(0.0, f['t0'] - e['t1'])
            if best is None or w > best[0]:
                best = (w, e, f)
            break
    if best is None:
        f = next((f for f in reversed(F) if f['type'] == 'pass'), F[-1])
        return None, f, round(f['t0'] - 0.06, 3)
    _, e, f = best
    late = f['t0'] - 0.06
    return e, f, round(late if e['type'] == 'screen_impact' else min(late, max(e['t1'] - 0.02, late - 0.25)), 3)


def no_cut(play, events, t):
    """a cut here would hide a pass, a shot or a contact (cam/rules.ts badCut)"""
    return any(f['t0'] - 0.02 < t < f['t1'] + 0.02 for f in flights(play)) or any(e['type'] == 'screen_impact' and e['t0'] - 0.16 < t < e['t0'] + 0.48 for e in events)


def again(play, events, e, f, stop, made, seconds, film):
    """time map of the replay, exactly `seconds` long: slow to the stop, the stop, slow until the ball is gone, and with it to the man who gets it (or through the net); None when it does not fit"""
    shot, out = f['type'] != 'pass', round(f['t0'] + 0.1, 3)
    end = min(play['duration'] - 0.03, made + 0.25 if shot else f['t1'] + 0.2)
    first = max(0.05, (e['t0'] - 0.2) if e and e['type'] == 'screen_impact' else stop - 1.2)
    leads = [0.5, 0.42, 0.6, 0.72, 0.85, 1.0, 1.2] if not (e and e['type'] == 'screen_impact' and stop - e['t0'] < 1.4) else [stop - e['t0'] + 0.18, stop - e['t0'] + 0.25, stop - e['t0'] + 0.4]
    mix = lambda a, b, x: a + (b - a) * x
    for lead in leads:
        s0 = round(stop - lead, 3)
        if s0 < min(first, stop - leads[0]) - 0.3 or s0 < 0.03 or no_cut(play, events, s0):
            continue

        def parts(x):
            """x 0: as short as it can be read, 1: as long as it stays interesting"""
            v, h, w, tail = mix(0.4, 0.27, x), mix(0.7, min(STOP, (STILL - 0.005) * film), x), mix(0.4, 0.3, x), 1.0 if shot else mix(0.55, 0.4, x)      # a shot falls at real speed: nobody waits for a ball in the air
            return lead / v, h, (out - stop) / w, (end - out) / tail
        if not sum(parts(0)) <= seconds + 1e-6 <= sum(parts(1)) + 1e-6:
            continue
        lo, hi = 0.0, 1.0
        for _ in range(40):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if sum(parts(m)) < seconds else (lo, m)
        a, h, b, c = parts(hi)
        return {'time': [[0, s0], [round(a, 3), stop], [round(a + h, 3), stop], [round(a + h + b, 3), out], [round(seconds, 4), round(end, 3)]], 'stop': [round(a, 3), round(a + h, 3)], 'real': c if (end - out) / c > 0.9 else 0.0, 'out': out}
    return None


def film_plan(play, events, made, want, beat=0.5, at=None, only=None):
    """seconds of the two shots -> {'play': [from, to], 'live': seconds, 'again': time map, 'event', 'flight', 'stop', 'why'}. `why`: one sentence when the film cannot be as long as the file wants"""
    e, f, stop = decisive(play, events, at, only)
    if f is None:
        raise Fault('La jugada no tiene pases ni tiro: no hay un momento que repetir. Añade la acción que la decide.')
    q = lambda x: round(x * FPS) / FPS                            # whole pictures
    dur, last = play['duration'], flights(play)[-1]
    done = made if last['type'] != 'pass' else last['t1'] + 0.3
    first = min([x['t0'] for x in events if x['type'] in WHY] + [flights(play)[0]['t0']])
    best = None
    for tail in (1, 2, 3):                                        # the cut after the net falls on a beat, one to three beats later
        end = done + tail * beat
        if end > dur - 0.02:
            end = dur - 0.02
        for n in range(4, 17):
            two = q(n * beat)
            short, long = end - max(0.04, min(first - 1.0, end - 2.5)), end - 0.04
            one = q(min(max(want - two, short), long))
            one = one if one <= long + 1e-6 else one - 1 / FPS
            r = again(play, events, e, f, stop, made, two, one + two + CARD)
            if not r or (one + r['real']) / (one + two) < REAL:
                continue
            cost = 12 * max(0.0, abs(one + two - want) - 0.04) + 0.5 * abs(two - 3.6) + 0.25 * (tail - 1) + 0.15 * (long - one)
            if best is None or cost < best[0] - 1e-9:
                best = (cost, one, two, end, r)
        if end >= dur - 0.02:
            break
    if best is None:
        raise Fault(f'No cabe una repetición del momento de los {stop:.1f} s: alarga la jugada ("seconds") o elige otro momento en "camera.replay".')
    _, one, two, end, r = best
    x, why = one + two, ''
    if abs(x - want) > 0.5:
        why = (f'pediste {want:g} s de película y salen {x:.1f}: la jugada entera dura {end - 0.04:.1f} s a velocidad real y la repetición, que va lenta, no debe pasar del {100 * (1 - REAL):.0f} % de la película' if x < want else
               f'pediste {want:g} s de película y salen {x:.1f}: del principio de la acción a la canasta pasan {one:.1f} s a velocidad real y la repetición necesita {two:.1f}')
    return {'play': [round(end - one, 4), round(end, 4)], 'live': one, 'seconds': two, 'again': r, 'event': e, 'flight': f, 'stop': stop, 'why': why, 'done': done}


def play_end(marks):
    """the moment a drawing shows when nobody says one: the shot, or the end"""
    return max((v for k, v in marks.items() if k.endswith('.release')), default=marks.get('end', 0.0))


def takes(play, events, p0, p1):
    """how the whole play can be shown: in one take, or with one clean cut right after a catch (the last pass first) -> lists of cuts, play seconds"""
    cuts = [round(f['t1'] + 0.08, 3) for f in reversed(flights(play)) if f['type'] == 'pass']
    return [[]] + [[t] for t in cuts if p0 + HOOK + 0.3 < t < p1 - 1.6 and not no_cut(play, events, t)]


def split(shot, cuts):
    """the shot of the whole play -> one or two shots; rings and effects go with their seconds"""
    p0, one = shot['time'][0][1], shot['duration']
    edge = [0.0] + [round((t - p0) * FPS) / FPS for t in cuts] + [one]
    out = []
    for a, b in zip(edge, edge[1:]):
        s = {**shot, 'duration': b - a, 'time': [[0, round(p0 + a, 4)], [b - a, round(p0 + b, 4)]], 'cam': dict(shot['cam'])}
        for k, least in (('floor', 0.3), ('vfx', 0.9)):
            s[k] = [{**x, 'clip': [round(max(0.0, x['clip'][0] - a), 3), min(b - a, round(x['clip'][1] - a, 3))]} for x in shot.get(k) or [] if min(b, x['clip'][1]) - max(a, x['clip'][0]) >= least]
        out.append(s)
    return out


def clip_of(time, t):
    """clip second at which this second of the play is on the screen for the first time; None when it is never shown"""
    if not time[0][1] - 1e-6 <= t <= time[-1][1] + 1e-6:
        return None
    for (a, u), (b, v) in zip(time, time[1:]):
        if u <= t <= v:
            return a + (b - a) * ((t - u) / (v - u) if v > u else 0)
    return None


def share_lines(lines, plan):
    """lines of the file [(play second, text, where or None)] -> cues [t0, t1, text] of the film. The replay takes the one or two that explain its moment (or the ones the file puts there), the play the others;
    everybody gets the time to be read once, nothing stands together with the hook. Second value: what had no room"""
    A, B, (p0, _), one, r = [], [], plan['play'], plan['live'], plan['again']
    hit, T = r['stop'], r['time']
    for t, x, where in lines:
        mine = where == 'replay' or (where is None and T[0][1] - 0.7 <= t <= r['out'] + 0.02)
        (B if mine and len(B) < 2 else A).append((t, x))
    need, lost = lambda x: max(1.1, 0.06 * len(x) + 0.35), []
    out = []
    for k, (t, x) in enumerate(A):
        c = t - p0
        a = max(c, HOOK + 0.05, out[-1][1] + 0.05 if out else 0.0)
        if c < -0.05 or a - c > 0.9 or one - a < 0.75 * need(x):
            lost.append(x)
            continue
        out.append([a, min(one - 0.05, a + need(x) + 0.3), x])
    two = plan['seconds']
    if len(B) == 1:
        a = max(0.25, min(hit[0] - 0.35, two - 0.15 - need(B[0][1])))
        out.append([one + a, one + min(two - 0.12, max(hit[1] + 0.25, a + need(B[0][1]) + 0.3)), B[0][1]])
    elif B:
        m = min(max(hit[0] + 0.05, 0.2 + need(B[0][1])), two - 0.15 - need(B[1][1]))      # the second one comes with the stop, both can be read
        out += [[one + 0.2, one + m - 0.04, B[0][1]], [one + m, one + two - 0.12, B[1][1]]]
    return [[round(a, 2), round(b, 2), x] for a, b, x in out], lost, len(B)


def top_view(play, t, path, title='', who=()):
    """the play from above at one moment: where everybody is, where he came from, where he goes, the way of the ball. A PNG in a tenth of a second, no browser"""
    from PIL import Image, ImageDraw, ImageFont
    k, m = 62, 40
    W, H = int(15 * k + 2 * m), int(14 * k + 2 * m + 46)
    im = Image.new('RGB', (W, H), '#F4F1EA')
    D = ImageDraw.Draw(im)
    f = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    font, small = (ImageFont.truetype(f, n) if Path(f).exists() else ImageFont.load_default() for n in (17, 14))
    P = lambda x, y: (m + (7.5 - x) * k, 46 + m + y * k)              # what a coach sees who looks at the basket from half court: the basket is up, x positive on his left
    line = lambda pts, c='#B9B2A3', w=2: D.line([P(*q) for q in pts], fill=c, width=w)
    line([(-7.5, 0), (7.5, 0), (7.5, 14), (-7.5, 14), (-7.5, 0)]), line([(-2.45, 0), (-2.45, 5.8), (2.45, 5.8), (2.45, 0)])
    a = [math.radians(-78 + 156 * i / 40) for i in range(41)]
    line([(-6.6, 0)] + [(6.75 * math.sin(q), 1.575 + 6.75 * math.cos(q)) for q in a] + [(6.6, 0)])
    D.ellipse([*[v - 9 for v in P(0, 1.575)], *[v + 9 for v in P(0, 1.575)]], outline='#C9822B', width=3)

    def at(i, s):
        q = play['tracks'][i]
        n = max(0, min(len(q) - 2, sum(1 for w in q if w[0] <= s) - 1))
        u = min(1.0, max(0.0, (s - q[n][0]) / max(1e-6, q[n + 1][0] - q[n][0])))
        return q[n][1] + (q[n + 1][1] - q[n][1]) * u, q[n][2] + (q[n + 1][2] - q[n][2]) * u
    col = {'O': '#0B1C3D', 'X': '#C2410C'}
    for i in play['tracks']:
        L = [at(i, s / 20) for s in range(0, int(t * 20) + 1)] or [at(i, 0)]
        if len(L) > 1:
            line(L, col[i[0]], 3)
        for s in range(int(t * 20), int(min(play['duration'], t + 1.2) * 20), 3):                      # the next 1.2 s: dots
            x, y = P(*at(i, s / 20))
            D.ellipse([x - 2, y - 2, x + 2, y + 2], fill=col[i[0]])
    for b in flights(play):
        if b['type'] == 'pass' and b['t0'] <= t + 1.2:
            p, q = at(b['from'], b['t0']), at(b['to'], b['t1'])
            for n in range(0, 20, 2):
                line([tuple(p[z] + (q[z] - p[z]) * u / 20 for z in (0, 1)) for u in (n, n + 1)], '#C9A24D', 3)
    ball = next((b['player'] for b in play['ball'] if b['type'] == 'hold' and b['from'] - 0.01 <= t <= b['to'] + 0.01), None)
    for i in play['tracks']:
        x, y = P(*at(i, t))
        D.ellipse([x - 17, y - 17, x + 17, y + 17], fill=col[i[0]] if i[0] == 'O' else '#F4F1EA', outline='#E11D48' if i in who else '#C9A24D' if i == ball else col[i[0]], width=5 if i in who or i == ball else 3)
        D.text((x, y), i, font=small, fill='#FFFFFF' if i[0] == 'O' else col['X'], anchor='mm')
    D.text((m, 12), f'{t:.1f} s  {title}'[:104], font=font, fill='#0B1C3D')
    D.text((m, H - 26), 'línea = de dónde viene, puntos = 1.2 s siguientes, dorado = balón y pases, rojo = quien falla', font=small, fill='#6B6455')
    im.save(path)
    return path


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
        """first real fault of the basketball, in the words of a coach, with a drawing of that moment from above"""
        try:
            self.first_fault(play, rep)
        except Fault as x:
            t, who = getattr(x, 'at', None), getattr(x, 'who', ())
            if t is None:
                raise
            f = top_view(play, max(0.0, min(play['duration'], t)), self.out / 'desde-arriba.png', self.d['name'], who)
            raise Fault(f'{x} Dibujo desde arriba: {f}.')

    @staticmethod
    def fault(text, t=None, who=()):
        x = Fault(text)
        x.at, x.who = t, who
        return x

    def when_of(self, says, marks):
        """play second and players of a check of the file, for the drawing"""
        c = next((q for q in self.d.get('checks') or [] if q.get('says') == says), {})
        at = c.get('at') or c.get('to') or ((c.get('order') or [None])[-1])
        s = next((a['id'] for a in self.d['actions'] if a.get('do') == 'screen' and a.get('who') == c.get('screen')), None)
        at = at or (f'{s}.use' if s else None)
        who = [c.get('open'), c.get('screen'), c.get('who'), *(c.get('near') or []), *(c.get('moves') or [])]
        try:
            return self.when(at, marks) if at else play_end(marks), [w for w in who if isinstance(w, str)]
        except Fault:
            return play_end(marks), [w for w in who if isinstance(w, str)]

    def first_fault(self, play, rep):
        for n in play['notes']:
            if 'had to wait' in n:
                raise Fault(f'Dos acciones del mismo jugador se pisan ({n}). Retrasa la segunda.')
        for s in rep['screens']:
            if s['verdict'] != 'LEGAL':
                t = next((v for k, v in play['marks'].items() if k.startswith('contact.')), None) or next((v for k, v in play['marks'].items() if k.endswith('.use')), 0)
                raise self.fault(f'El bloqueo de {s["who"]} a {s["on"]} es falta ({"; ".join(s["problems"]) or s["verdict"]}): tiene que estar quieto antes del contacto. Empieza antes el bloqueo o retrasa a quien lo usa.', t, (s['who'], s['on']))
        g = rep['min_gap']
        if g[0] < 0.5:
            raise self.fault(f'{g[1]} y {g[2]} ocupan el mismo sitio a los {g[3]:.1f} s ({g[0]:.2f} m): separa sus caminos.', g[3], (g[1], g[2]))
        if rep['vmax'] > 7.0:
            w = max(rep['kinematics'], key=lambda i: rep['kinematics'][i]['vmax'])
            raise self.fault(f'{w} tendría que correr a {rep["vmax"]:.1f} m/s (un jugador llega a 7): dale más tiempo o acorta su camino.', play['duration'], (w,))
        for f in rep['lint']['findings']:
            if f['cls'] == 'ERROR':
                raise self.fault(f'{f["player"]} se mueve de una forma imposible entre los {f["t0"]:.1f} y los {f["t1"]:.1f} s ({f["what"]}).', f['t0'], (f['player'],))
        for e in rep['expected']:
            if not e['ok']:
                raise self.fault(f'La jugada no cumple lo que pides en "checks": "{e["says"]}" (medido: {e["value"]}).', *self.when_of(e['says'], play['marks']))
        cl, m = self.d['possession'].get('shotClock'), play['marks']
        b = next((q for q in play['ball'] if q['type'] in ('shot', 'layup')), None)
        if cl and b and b['t0'] > cl:
            raise Fault(f'El tiro sale a los {b["t0"]:.1f} s y al empezar quedaban {cl:g}: la posesión se acaba antes. Sube "shotClock" o acelera la jugada.')
        if b is None:
            self.notes.append('la jugada no acaba en tiro')
        elif play['duration'] < b['t1'] + 0.3:                      # said here: later the ball judge only sees a ball that stops in the air
            raise Fault(f'La jugada acaba a los {play["duration"]:.1f} s y el tiro no cae hasta los {b["t1"]:.1f}: sube "seconds" a {math.ceil(10 * (b["t1"] + 0.6)) / 10:.1f} (o tira antes).')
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
        f = self.anim / f'{self.id}.bodies.json'
        if self.a.bodies:
            r = self.copy_bodies(Path(self.a.bodies))
        else:
            r = self.sh([sys.executable, G / 'bodies.py', self.id, '--out', self.anim, '--jobs', '1'], cwd=R, ok=None, long=True)
        if not f.exists() or not (self.anim / f'{self.id}.anim.json').exists():
            raise Fault(f'No se han podido calcular los cuerpos: {(r.stdout + r.stderr).strip()[-400:]}')
        rep = json.loads(f.read_text())['final']
        b, o = rep['ball'], rep['behaviour']['overlap_frames']
        n = b.get('errors', b.get('n_errors', 0))
        n = len(n) if isinstance(n, list) else n
        if n:
            raise Fault(self.ball_cause(b, n) + f' (Detalle en {f}.)')
        if o:
            self.notes.append(f'{o} fotogramas con dos cuerpos que se tocan demasiado')
        for q in self.anim.glob(f'{self.id}.*.anim.json'):                    # steps on the way: 4 MB that no film needs
            q.unlink()
        return f'{"copiados de " + self.a.bodies + ", " if self.a.bodies else ""}0 errores de balón, {o} fotogramas con cuerpos solapados'

    def copy_bodies(self, src):
        """finished bodies of another run: taken only when they are the bodies of THIS play (same length, everybody starts where the play says, the ball leaves the hands at the same seconds)"""
        from anim import Anim
        f = src / f'{self.id}.anim.json'
        if not f.exists() or not (src / f'{self.id}.bodies.json').exists():
            raise Fault(f'En {src} no están los cuerpos de {self.id} (.anim.json y .bodies.json): quita --bodies y se calculan.')
        play, an = json.loads(self.play.read_text()), Anim.load(str(f))
        far = [i for i, q in play['tracks'].items() if math.dist(an.players[i].hips[0][:2], q[0][1:3]) > 0.6]
        if abs(an.n / an.fps - play['duration']) > 0.15 or far:
            raise Fault(f'Los cuerpos de {src} son de otra versión de {self.id} ({"otra duración" if not far else ", ".join(far) + " no empieza donde dice la jugada"}): quita --bodies y se calculan.')
        for x in src.glob(f'{self.id}.*'):
            if not x.name.endswith('.m2.anim.json'):
                shutil.copy(x, self.anim / x.name)
        return subprocess.CompletedProcess([], 0, '', '')

    def ball_cause(self, b, n):
        """why the ball has a fault in the finished bodies, and what to change: the first one, by its kind and by what happens in the play at that moment"""
        x = next((q for q in b.get('findings') or [] if q.get('level') == 'ERROR'), {})
        t, code, play = float(x.get('t', 0)), x.get('code', ''), json.loads(self.play.read_text())
        says = f'El balón tiene {n} {"error" if n == 1 else "errores"} en los cuerpos; el primero a los {t:.1f} s ({x.get("info") or code or "sin detalle"}). '
        hold = next((h for h in play['ball'] if h['type'] == 'hold' and h['from'] - 0.05 <= t <= h['to'] + 0.05), {})
        fixed = (self.d['possession'].get('hands') or {}).get(hold.get('player'))
        crossed = [a['id'] for a in self.d['actions'] if a.get('cross') is not None and a.get('who') == hold.get('player')]
        if code in ('TELEPORT', 'SNAP', 'HAND_CONTACT', 'RHYTHM', 'CARRY') and fixed:
            return says + f'La causa es "possession.hands": obliga a {hold["player"]} a botar con la {"derecha" if fixed == "R" else "izquierda"} y en ese momento el movimiento lleva el balón a la otra mano, así que salta. Quita esa línea, o pon "{"L" if fixed == "R" else "R"}"' + ('.' if crossed else ', o di dónde cambia de mano con "cross".')
        if any(q['type'] != 'pass' and q['t1'] > play['duration'] - 0.25 for q in flights(play)):
            return says + 'La jugada acaba antes de que el tiro caiga: sube "seconds".'
        if code == 'PENETRATION':
            return says + 'El balón atraviesa un cuerpo: quien recibe está de espaldas al pase o alguien está en medio. Cambia el último punto del camino de quien recibe (que llegue mirando al pasador) o saca el pase dos décimas antes o después.'
        return says + 'Suele ser un pase o un bote demasiado junto al siguiente: separa esos dos tiempos unas décimas.'

    # ---- edit
    def make_edit(self):
        """the montage of V2.1 (the one of pieces/signature21.py and tactical21.py): A the play as it happens, B why, C the card"""
        import kit as K
        from pieces.common import Play
        d, c, look, T = self.d, self.d.get('camera') or {}, self.d.get('look') or {}, self.d.get('texts') or {}
        prof = PROFILE[c.get('profile', 'social')]
        os.environ['GEV2_ANIM'] = str(self.anim)
        p = Play(self.id)
        play, marks, events = p.raw, p.raw['marks'], p.events
        song = d.get('music', prof['music'])
        track = next((t for t in json.loads((R / 'music/cinematic/library.json').read_text())['tracks'] if t['id'] == song), None)
        beat = 60 / track['bpm'] if track else 0.5
        # the effects of the file: the first one that belongs to an event of the replay is shown there, the others while the play runs
        w = d.get('effects', 'auto')
        asked = [dict(v) for v in w] if isinstance(w, list) else []
        only = next((v['event'] for v in asked if any(e['id'] == v.get('event') and e['type'] in WHY for e in events)), None)
        for v in asked:
            if v.get('event') and not any(e['id'] == v['event'] for e in events):
                raise Fault(f'"effects": el momento "{v["event"]}" no existe en esta jugada.{near(v["event"], [e["id"] for e in events])} Hay: {", ".join(e["id"] for e in events if e["type"] in WHY)}.')
        at = self.when(c['replay'], marks, '"camera.replay"') if c.get('replay') is not None else None
        plan = film_plan(play, events, p.made, float(c.get('seconds', prof['seconds'])), beat, at, only)
        if plan['why']:
            self.notes.insert(0, plan['why'])
        one, two, e, f, r = plan['live'], plan['seconds'], plan['event'], plan['flight'], plan['again']
        # what everybody shares: look, kits, court, clock
        base = {}
        for key, name in (('style', 'looks'), ('light', 'luces'), ('kits', 'equipaciones')):
            v = look.get(key, prof['look'] if key == 'style' else None)
            if v:
                base = K.merge(base, kit(name)[v]['shot'] if isinstance(v, str) else {'overrides': {key: v}})
        if look.get('court'):
            base = K.merge(base, {'overrides': {'court': look['court']}})
        base.update({'anim': f'gev2/anim/{self.id}.anim.json', 'play': str(self.play), 'fps': FPS, **({'shotClock': play['shotClock']} if 'shotClock' in play else {})})
        # texts first: the cameras are chosen with the words on the picture
        cues, lost, said = share_lines(sorted([(self.when(q['at'], marks, q['text']), q['text'], q.get('in')) for q in T.get('lines') or []], key=lambda q: q[0]), plan)
        self.notes += [f'la frase "{x}" no cabe: su momento pasa con el gancho, demasiado cerca de otra frase o del final' for x in lost]
        c0, c1 = r['stop']
        layers = []
        if T.get('hook'):
            layers.append({'type': 'hook', 't0': -0.75, 't1': HOOK, 'args': {**({'kicker': T['kicker']} if T.get('kicker') else {}), 'lines': T['hook'], 'accent': len(T['hook']) - 1, 'size': 138}})
        layers.append({'type': 'replay', 't0': round(one + 0.03, 3), 't1': round(one + max(c0 - 0.05, 1.0), 3), 'args': {'text': 'Replay'}})
        if cues:
            layers.append({'type': 'subtitles', 'args': {'cues': [{'t0': a, 't1': b, 'text': x} for a, b, x in cues]}})
        card = CARD if T.get('closing') else 0.0
        if card:
            layers.append({'type': 'closing', 't0': round(one + two - COVER, 3), 'args': {'line': T['closing'], 'pace': 2.6, 'cover': COVER * 2.6, 'logoAt': -0.7}})
        # who has to be in the replay: the people of the moment, who throws and who gets the ball
        who = list(dict.fromkeys([f['from'], *([f['to']] if f.get('to') and f['type'] == 'pass' else []), *((e or {}).get('players') or [])[:3]]))
        cams = lambda names, own, **P: [{'preset': n, 'params': P} for n in ([own] if own else names)]      # noqa: E731      a camera the file asks for is the only one
        p0, p1 = plan['play']
        A = {**base, 'duration': one, 'time': [[0, p0], [one, p1]], 'cam': {'beat': 'action', 'why': 'la jugada entera, a velocidad real'}, 'cameras': cams(prof['play'], c.get('view')), 'vfx': []}
        B = {**base, 'duration': two, 'time': r['time'], 'cam': {'beat': 'replay', 'why': (e or {}).get('text', 'el momento que decide')}, 'cameras': cams(prof['again'], c.get('replayView'), ids=who, key=plan['stop']), 'vfx': []}
        n = 0
        if w == 'auto' and c.get('profile') == 'tactical':        # one calm ring under the ball, so that the eye finds it in a wide picture
            for h in play['ball']:
                x0, x1 = (max(HOOK + 0.05, h['from'] - p0), min(one - 0.1, h['to'] - p0)) if h['type'] == 'hold' else (0, 0)
                if x1 - x0 > 0.3:
                    same = A.setdefault('floor', [])
                    if same and same[-1]['args']['ids'] == [h['player']] and x0 - same[-1]['clip'][1] < 0.1:
                        same[-1]['clip'][1] = round(x1, 3)
                    else:
                        same.append({'painter': 'playerRing', 'args': {'ids': [h['player']], 'state': 'handler'}, 'clip': [round(x0, 3), round(x1, 3)], 'in': 0.12, 'out': 0.16})
        if w != 'none':
            mine = next((v for v in asked if v.get('event') == only), None) if only else ({'effect': WHY[e['type']][1], 'event': e['id']} if w == 'auto' and e else None)
            if mine:
                hit = clip_of(r['time'], e['t0']) if e and e['type'] == 'screen_impact' else None
                B['vfx'].append({**{k: v for k, v in mine.items() if k != 't'}, 'clip': [round(hit if hit is not None else max(0.15, c0 - 0.5), 2), round(min(two - 0.12, c1 + 0.2), 2)], **({'words': False} if said else {}),
                                 **({'set': {'helpCommit': {'t1': round(max(e['t1'], min(plan['stop'], f['t0'])), 3), 'number': True}}, **mine.get('set', {})} if mine['effect'] == 'helpCommit' and e else {})})      # his way until the stop, and the metres to the man he has left (measured)
                n += 1
            for v in asked:
                if v is mine or v == mine or not v.get('t'):
                    continue
                x0 = v['t'][0] - p0
                x1 = min(one - 0.1, max(v['t'][1] - p0, x0 + 1.2))
                if x0 < HOOK or x1 - x0 < 0.9:
                    self.notes.append(f'el efecto "{v["effect"]}" no se enseña: su momento no tiene un segundo libre en la jugada entera')
                    continue
                A['vfx'].append({**{k: q for k, q in v.items() if k != 't'}, 'clip': [round(x0, 2), round(x1, 2)]})
                n += 1
        E = {'format': c.get('format', 'reel'), 'fps': FPS, 'tier': 'PRODUCTION', 'id': f'jugada-{self.id}', 'shots': [], 'cuts': [], 'layers': layers}
        E['shots'] = [*self.first_shots(E, A, takes(play, events, p0, p1), prof), B]
        if card:                                                  # the ground of the brand: no play in it, so it is no repetition
            E['shots'].append({'anim': base['anim'], 'duration': CARD, 'still': 'navy', 'camera': [{'at': 0, 'rig': {'type': 'orbit', 'target': [0, 5, 1], 'dist': 12, 'pitch': 60, 'yaw': 0, 'fov': 40}}]})
        if track:                                                 # the first time the ball falls through the net is the drop of the track, or its climax when the play is longer
            m = plan['done'] - p0
            start = next((x - m for x in (track.get('drop'), track.get('climax')) if x and x - m >= 0 and x - m + one + two + card <= track['duration'] + 0.02), 0.0)
            E['audio'] = [{'src': f'music/cinematic/{track["file"]}', 'from': round(start, 3), 'fadeIn': 0.03, 'fadeOut': 0.6}]
        E = self.fill(E)
        E.pop('fails')
        moved = self.place_lines(E)
        self.edit.write_text(json.dumps(E))
        x = self.sh(['node', 'scripts/gev2-export.mjs', self.edit, self.out / 'x.mp4', '--lint'], ok=None)
        bad = [q for q in x.stdout.splitlines() if q.startswith('FAIL')]
        if bad or x.returncode:
            raise Fault(f'El montaje no cumple una regla: {bad[0] if bad else (x.stderr or x.stdout).strip()[-300:]}')
        self.judges('qc', None)
        lies = [q for q in self.sh([*NODE, 'scripts/gev2-cam.mts', 'continuity', self.edit], ok=None).stdout.splitlines() if q.startswith(('FAIL', 'WARN'))]
        self.notes += [f'continuidad: {q}' for q in lies]
        if any(q.startswith('FAIL') for q in lies):
            raise Fault(f'La continuidad de las cámaras falla: {next(q for q in lies if q.startswith("FAIL"))} Prueba otra vista en "camera.view" o "camera.replayView".')
        self.shots(E, plan, moved)
        real = (one + r['real']) / (one + two)
        return f'{one:.1f} s de jugada + {two:.1f} s de repetición{f" + {CARD} s de tarjeta" if card else ""} = {one + two + card:.1f} s; {real:.0%} a velocidad real, parado {c1 - c0:.1f} s; {n} efectos, {len(cues)} frases' + (f'. Aviso: {plan["why"]}' if plan['why'] else '')

    def fill(self, E, name='plan'):
        """solves the cameras and the effects of an edit (`gev2-cam.mts fill`); what it tried is kept in camaras.txt"""
        a, b = self.out / f'{name}.json', self.edit if name == 'plan' else self.out / f'{name}-listo.json'
        a.write_text(json.dumps(E))
        r = self.sh([*NODE, 'scripts/gev2-cam.mts', 'fill', a, b], long=True)
        (self.out / 'camaras.txt').open('w' if name == 'toma0' else 'a').write(r.stdout + '\n')
        F = json.loads(b.read_text())
        F['fails'] = sum(int(x) for x in re.findall(r'hidden \d+ %, (\d+) FAIL', r.stdout))
        return F

    def first_shots(self, E, A, ways, prof):
        """the whole play in one take; when every camera has a fault, with one cut at a catch. The chosen cameras are written into the shots"""
        best = None
        for n, cuts in enumerate(ways):
            S = split(A, cuts)
            for s in S[1:]:
                s['cameras'] = [{'preset': q, 'params': {}} for q in prof['rest']]
            F = self.fill({**E, 'shots': S}, f'toma{n}')
            if best is None or F['fails'] < best[0]:
                best = (F['fails'], [{**s, 'cameras': [{'preset': f['cam']['preset'], 'params': {}}]} for s, f in zip(S, F['shots'])])
            for f in (self.out / f'toma{n}.json', self.out / f'toma{n}-listo.json'):
                f.unlink()
            if not F['fails']:
                break
        return best[1]

    def place_lines(self, E):
        """a line stands at its usual height unless a face is there and another height is free: every height is tried on the drawn bodies -> [(text, height, seconds over a face)]"""
        lay = next((q for q in E['layers'] if q['type'] == 'subtitles'), None)
        if not lay:
            return []
        g = self.out / 'geo.json'
        only = {**E, 'shots': [s for s in E['shots'] if not s.get('still')]}
        (self.out / 'geo-in.json').write_text(json.dumps(only))
        self.sh([*NODE, 'scripts/gev2-cam.mts', 'geo', self.out / 'geo-in.json', g])
        from pieces.common import seen
        fr, at = [], 0.0
        for q, s in zip(json.loads(g.read_text()), only['shots']):
            for f in q['frames']:                                 # the basket counts like a face: ring and net
                k = s['camera'][min(len(s['camera']) - 1, round(f['c'] * FPS))]['rig']
                r = seen(k, (0, 1.575, 2.9)) if isinstance(k.get('target'), list) else None
                fr.append((at + f['c'], {**f, 'net': r}))
            at += q['seconds']
        for x in (g, self.out / 'geo-in.json'):
            x.unlink()
        out, by = [], {}
        for q in lay['args']['cues']:
            w, h = min(0.83, 0.0235 * len(q['text'])) / 2, 0.017 * (2 if 0.0235 * len(q['text']) > 0.83 else 1)
            here = [f for t, f in fr if q['t0'] <= t < q['t1']]

            def over(y):
                """seconds in which a face, the ball or the net is under the line"""
                n = 0
                for f in here:
                    L = [((b[0] + b[2]) / 2, b[1] + 0.075 * (b[3] - b[1]), 0.075 * (b[3] - b[1])) for b in f['players'].values() if b]      # head: the upper seventh of the body
                    L += [(f['ball'][0], f['ball'][1], f['ball'][2])] if f['ball'] else []
                    L += [(*f['net'], 0.02)] if f['net'] else []
                    n += any(abs(x - 0.44) < w + r / 0.5625 and abs(z - y) < h + r for x, z, r in L)
                return n / FPS
            free = [y for y in LINE_Y if y > 0.5 or not any(x['type'] in ('hook', 'replay') and x['t0'] < q['t1'] and x['t1'] > q['t0'] for x in E['layers'])]
            best = min(free, key=lambda y: (over(y) > 0.2, round(over(y), 2) if over(y) > 0.2 else 0, LINE_Y.index(y)))
            by.setdefault(best, []).append(q)
            out.append((q['text'], best, over(best)))
        i = E['layers'].index(lay)
        E['layers'][i:i + 1] = [{'type': 'subtitles', 'args': {'cues': L, **({} if y == LINE_Y[0] else {'y': y})}} for y, L in sorted(by.items())]
        self.notes += [f'la frase "{x}" pasa {o:.1f} s sobre una cara, el balón o la red a cualquier altura' for x, _, o in out if o > 0.2]
        return out

    def shots(self, E, plan, lines):
        """planos.txt: what the film shows, for the person who looks at it"""
        L, at = [], 0.0
        for s in E['shots']:
            what = 'tarjeta' if s.get('still') else {'action': 'la jugada entera', 'replay': 'repetición'}[s['cam']['beat']]
            t = s.get('time')
            L.append(f'{at:5.2f} - {at + s["duration"]:5.2f} s  {what:18s}' + (f' jugada {t[0][1]:.2f}-{t[-1][1]:.2f}  cámara {s["cam"].get("preset")}  {s["cam"].get("why", "")}' if t and not s.get('still') else ''))
            at += s['duration']
        L += [f'tiempo parado en el segundo {plan["stop"]:.2f} de la jugada'] + [f'frase "{x}" a {100 * y:.0f} % de la altura' for x, y, _ in lines]
        (self.out / 'planos.txt').write_text('\n'.join(L) + '\n')

    @staticmethod
    def seconds(slots, t):
        """second of the film that shows this second of the play for the first time"""
        return next((at + x for at, s in slots if (x := clip_of(s['time'], t)) is not None), None)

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
            x = F[0]
            raise Fault(f'{len(F)} {"fallo" if len(F) == 1 else "fallos"} de los jueces; el primero ({x["cat"]}, {x["code"]}{", segundo %.1f de la película" % x["t"] if "t" in x else ""}{", %.1f de la jugada" % x["play_t"] if "play_t" in x else ""}): {x["text"]}. {ADVICE.get(x["code"], "")}'.rstrip())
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
                ('bodies', {'bodies': self.a.bodies} if self.a.bodies else {}, [G / 'bodies.py', G / 'anim.py', G / 'motion', G / 'ball', TPL / 'scripts/gev2-bake-v33.mts'], [self.anim / f'{self.id}.anim.json'], self.make_bodies),
                ('edit', {k: d.get(k) for k in ('look', 'camera', 'effects', 'texts', 'music')}, [S / 'cam', S / 'vfx', S / 'edit', G / 'qc', G / 'kit.py', G / 'pieces/common.py', TPL / 'scripts/gev2-cam.mts', Path(__file__)], [self.edit], self.make_edit),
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
    p.add_argument('--bodies')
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
