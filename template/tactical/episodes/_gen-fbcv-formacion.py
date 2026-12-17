#!/usr/bin/env python3
"""FBCV x E2A pilot (2026-12-03): Video B, educational 16:9 'Spain Pick & Roll: ejecucion, lecturas y respuestas
defensivas' (8 chapters). Writes tactical/episodes/fbcv-spain-b-formacion-es.json (composition Tactical3DLandscape).
Voice: Alfonso (ojQay683Djgv4wTV7JZW, eleven_v4), 8 chapter takes concatenated sample-accurately (voice-raw.flac);
narrator override recorded below (owner MASTER PROMPT: Spanish voices from Spain).
Camera presets (brief A-E): A overhead tactical, B high 3/4 from half court, C side, D detail, E broadcast."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))

def orb(target, dist, pitch, yaw, fov=36):
    return {"type": "orbit", "target": target, "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
CAM = {
    'A': orb([-0.4, 5.6, 0], 16.5, 10, 0, 40),      # overhead tactical (near top-down)
    'B': orb([-0.6, 5.8, 0], 15.0, 38, 0, 38),      # high 3/4 from half court
    'C': orb([-0.6, 5.6, 0.6], 13.5, 52, 70, 38),   # side
    'D': orb([-1.0, 7.4, 1.0], 8.0, 50, 15, 40),    # detail (ball screen area)
    'E': orb([-0.4, 5.2, 0.8], 15.5, 58, 20, 34),   # broadcast
}
def cam(*keys):
    """keys: (at, preset or rig, ease)"""
    out = []
    for k in keys:
        at, r = k[0], k[1]
        rig = CAM[r] if isinstance(r, str) else r
        d = {"at": at, "rig": rig}
        if len(k) > 2: d["ease"] = k[2]
        out.append(d)
    return out
def title(lines, frm, to, y=70, size=78, gold=(0,), sub=None):
    t = {"type": "title", "lines": lines, "gold": list(gold), "from": frm, "to": to, "y": y, "size": size}
    if sub: t["sub"] = sub
    return t
def chip(text, frm, to, tone=None, align='left', y=70, size=46):
    c = {"type": "chip", "text": text, "from": frm, "to": to, "align": align, "y": y, "size": size}
    if tone: c["tone"] = tone
    return c
def card(n, name, frm, to):
    """chapter card: small number tag + chapter title, top left"""
    return title([f"{n} · {name}"], frm, to, y=60, size=64, gold=(0,))
ring = lambda p, f, t, pulse=False: {"type": "ring", "player": p, "from": f, "to": t, **({"pulse": True} if pulse else {})}
pin = lambda p, text, f, t, tone=None, dy=-90, size=34: {"type": "pin", "player": p, "text": text, "from": f, "to": t, "dy": dy, "size": size, **({"tone": tone} if tone else {})}
route = lambda p, t0, t1, f, t, **k: {"type": "route", "player": p, "t0": t0, "t1": t1, "from": f, "to": t, **k}
HIDE3 = ["O3", "O4", "X3", "X4"]

shots = []
def shot(id, name, at, play, remap, camera, ov3=(), screen=(), hide=None, sfx=(), split=None):
    s = {"id": id, "name": name, "at": at, "play": play, "remap": remap, "camera": camera, "ov3": list(ov3), "screen": list(screen), "sfx": list(sfx)}
    if hide: s["hide"] = hide
    if split: s["split"] = split
    shots.append(s)

# ---------------- CAP 1 intro (real speed, broadcast camera, title)
shot("c1_action", "Cap 1 - action at real speed", 0, "A", [[0, 0.0], [5.0, 5.0]],
     cam((0, 'E'), ("@end", orb([-0.6, 5.4, 0.6], 13.5, 50, 8, 36), "inOut")),
     screen=[title(["SPAIN PICK & ROLL"], 0.2, "Veremos-0.2", y=70, size=96, sub="Ejecución, lecturas y respuestas defensivas")])
shot("c1_menu", "Cap 1 - what we will see", "Veremos-0.1", "B", [[0, 0.0], [5.0, 5.0]],
     cam((0, 'B'), ("@end", orb([-0.6, 6.0, 0], 14.0, 40, -8, 38), "linear")),
     screen=[chip("EJECUCIÓN → LECTURAS → DEFENSA → ENTRENAMIENTO", "ejecución", "@end", y=70, size=40)])

# ---------------- CAP 2 structure (play B: ball screen, roll, blind screen, pop) overhead + freeze
shot("c2", "Cap 2 - structure", "La acción-0.2", "B",
     [[0, 0.0], ["con un bloqueo directo", 0.0], ["utiliza el bloqueo", 0.85, "inOut"], ["Tras bloquear", 1.4], ["continúa hacia canasta.>", 1.75],
      ["Entonces", 1.75], ["sobre X5", 1.95, "inOut"], ["se abre", 2.05], ["al perímetro.>", 2.5, "out"], ["@end", 2.5]],
     cam((0, 'A'), ("El tres", orb([-0.4, 5.0, 0], 17.0, 14, 0, 40), "inOut"), ("@end", orb([-0.4, 5.0, 0], 16.5, 18, 0, 40), "linear")),
     ov3=[{"type": "screen", "player": "O5", "n": 1, "facing": 0.0, "from": "utiliza el bloqueo-0.2", "to": "@end"},
          route("O5", 1.4, 2.5, "Tras bloquear", "@end", trail=True),
          {"type": "screen", "at": [-1.0, 5.2], "n": 2, "facing": 2.214, "from": "sobre X5", "to": "@end"},
          route("O2", 2.05, 3.2, "se abre", "@end", trail=True),
          ring("X5", "sobre X5", "y después"), ring("O3", "El tres", "Así"), ring("O4", "El tres", "Así"),
          ring("O1", "el jugador con balón", "@end", True), ring("O5", "continuación interior", "@end", True), ring("O2", "apertura exterior", "@end", True)],
     screen=[card(2, "ESTRUCTURA DE LA ACCIÓN", 0.1, "Así aparecen-0.1"),
             pin("O1", "O1", "La acción", "Tras bloquear", size=30), pin("O5", "O5", "La acción", "Tras bloquear", size=30),
             pin("O2", "O2", "La acción", "Entonces", size=30), pin("X5", "X5", "Entonces", "y después", tone="red", size=30),
             pin("O3", "ESPACIADO", "El tres", "Así", tone="white", size=28), pin("O4", "ESPACIADO", "El tres", "Así", tone="white", size=28),
             {"type": "freeze", "label": "PAUSA", "from": "Así aparecen-0.1", "to": "@end"},
             title(["TRES AMENAZAS"], "Así", "@end", y=60, size=70),
             pin("O1", "BALÓN", "el jugador con balón", "@end", size=30), pin("O5", "CONTINUACIÓN", "continuación interior", "@end", size=30),
             pin("O2", "APERTURA", "apertura exterior", "@end", size=30)])

# ---------------- CAP 3 execution and timing
shot("c3_real", "Cap 3 - real speed", "Colocar-0.2", "A", [[0, 0.0], ["Momento A-0.3", 4.0]],
     cam((0, 'B'), ("@end", orb([-0.6, 6.0, 0.3], 14.0, 42, 6, 38), "linear")),
     screen=[card(3, "EJECUCIÓN Y SINCRONIZACIÓN", 0.1, "@end"), chip("VELOCIDAD REAL", 0.3, "@end", align='right', y=70, size=36)])
shot("c3_slow", "Cap 3 - moments A B C (slow, freezes)", "Momento A-0.25", "A",
     [[0, 0.3], ["fija a su defensor", 0.6], ["sale pegado", 0.85, "inOut"], ["al bloqueo.>", 1.3], ["El ángulo", 1.3], ["Momento B", 1.3],
      ["supera el bloqueo", 1.4], ["atacando el aro.>", 1.65, "inOut"], ["Momento C", 1.65], ["cuando este se gira", 1.75], ["para recuperar.>", 1.95, "out"], ["@end", 1.95]],
     cam((0, 'D'), ("Momento B", orb([-0.8, 6.8, 0.8], 9.0, 46, 10, 40), "inOut"), ("Momento C", orb([-1.0, 5.6, 0.8], 8.2, 44, -20, 40), "inOut"),
         ("Debe estar", orb([-1.0, 5.4, 0.8], 7.0, 40, -35, 40), "inOut"), ("@end", orb([-1.0, 5.4, 0.8], 6.8, 40, -40, 40), "linear")),
     ov3=[ring("O1", "Momento A", "Momento B"), ring("X1", "fija a su defensor", "Momento B"),
          {"type": "screen", "player": "O5", "n": 1, "facing": 0.0, "from": "El ángulo", "to": "@end"},
          ring("O5", "Momento B", "Momento C", True), route("O5", 1.4, 2.95, "Momento B", "Momento C", trail=True),
          ring("O2", "Momento C", "@end", True), ring("X5", "Momento C", "@end"),
          {"type": "screen", "at": [-1.0, 5.2], "n": 2, "facing": 2.214, "from": "cuando este se gira", "to": "@end"}],
     screen=[{"type": "freeze", "label": "MOMENTO A", "from": "al bloqueo.>", "to": "Momento B-0.05"},
             chip("A · EL 1 FIJA, CAMBIA DE RITMO Y SALE PEGADO", "Momento A", "Momento B-0.05", y=70, size=38),
             chip("B · EL 5 CONTINÚA AL SUPERAR EL BLOQUEO", "Momento B", "Momento C-0.05", y=70, size=38),
             {"type": "freeze", "label": "MOMENTO B", "from": "atacando el aro.>", "to": "Momento C-0.05"},
             chip("C · EL 2 BLOQUEA A X5 CUANDO SE GIRA", "Momento C", "Si llega-0.2", y=70, size=38),
             {"type": "freeze", "label": "MOMENTO C", "from": "para recuperar.>", "to": "@end"},
             pin("O2", "PARADO · EN SU CILINDRO", "Debe estar", "como el bloqueo", size=30),
             pin("O2", "CIEGO: ≥ 1 PASO NORMAL", "como el bloqueo", "@end", size=30)])
shot("c3_early", "Cap 3 - too early / too late", "Si llega-0.15", "H", [[0, 0.0], ["@end", 4.4]],
     cam((0, 'B'), ("@end", orb([-0.4, 5.4, 0.3], 13.5, 44, 4, 38), "linear")),
     ov3=[ring("O2", 0.1, "Si llega tarde"), ring("X5", "se anticipa", "@end", True)],
     screen=[chip("DEMASIADO PRONTO: LA DEFENSA SE ANTICIPA", 0.1, "Si llega tarde-0.05", tone='red', y=70, size=38),
             chip("TARDE: X5 YA HA RECUPERADO", "Si llega tarde", "@end", tone='red', y=70, size=38)])

# ---------------- CAP 4 three reads from the same decision point
shot("c4_fork", "Cap 4 - common decision point", "Desde-0.2", "A", [[0, 1.0], ["surgen", 1.45, "out"], ["@end", 1.45]],
     cam((0, 'B'), ("@end", orb([-0.8, 6.2, 0.3], 13.0, 40, 0, 38), "linear")),
     ov3=[ring("O1", "tres lecturas", "@end", True), ring("O5", "tres lecturas", "@end", True), ring("O2", "tres lecturas", "@end", True)],
     screen=[card(4, "TRES LECTURAS OFENSIVAS", 0.1, "@end"), {"type": "freeze", "label": "PUNTO DE DECISIÓN", "from": "surgen", "to": "@end"},
             pin("O1", "1", "tres lecturas", "@end", size=34), pin("O5", "2", "tres lecturas", "@end", size=34), pin("O2", "3", "tres lecturas", "@end", size=34)])
shot("c4_r1", "Cap 4 - read 1: the ball handler", "Primera-0.15", "C", [[0, 1.45], ["Si nadie", 1.55], ["penetrar o lanzar.>", 3.4, "inOut"], ["@end", 4.4]],
     cam((0, 'B'), ("Si nadie", orb([-1.6, 5.0, 0.6], 11.5, 46, 10, 38), "inOut"), ("@end", orb([-0.8, 3.4, 0.8], 9.5, 50, 14, 40), "linear")),
     ov3=[ring("O1", "Primera", "@end", True), route("O1", 1.5, 3.3, "Si nadie", "@end", trail=True), ring("X1", "contiene", "penetrar")],
     screen=[{"type": "rewind", "from": 0, "to": 0.35}, chip("1 · EL JUGADOR CON BALÓN", 0.1, "@end", y=70),
             pin("X1", "LLEGA TARDE", "contiene", "penetrar o lanzar.>", tone="red", size=30),
             {"type": "stamp", "text": "PENETRA", "badge": "+2", "from": "penetrar o lanzar.>", "to": "@end", "y": 760}])
shot("c4_r2", "Cap 4 - read 2: the roll", "Segunda-0.15", "A", [[0, 1.45], ["El bloqueo ciego", 1.7], ["retrasa a X5.>", 1.95], ["Si X2", 1.95], ["nadie cierra", 2.25],
      ["ventana de pase", 2.35], ["hacia el aro.>", 3.65, "inOut"], ["@end", 4.4]],
     cam((0, 'B'), ("Si X2", orb([-0.4, 5.0, 0.4], 12.0, 46, 10, 38), "inOut"), ("ventana de pase", orb([0.2, 3.2, 0.9], 9.0, 56, 18, 40), "inOut"), ("@end", orb([0.3, 2.6, 1.0], 8.0, 60, 20, 40), "linear")),
     ov3=[ring("X5", "El bloqueo ciego", "ventana de pase"), ring("X2", "Si X2", "ventana de pase"), route("O5", 1.4, 2.95, "nadie cierra", "@end", trail=True),
          {"type": "passLane", "src": "O1", "dst": "O5", "from": "ventana de pase", "to": "hacia el aro.>"}, ring("O5", "nadie cierra", "@end", True)],
     screen=[{"type": "rewind", "from": 0, "to": 0.35}, chip("2 · LA CONTINUACIÓN", 0.1, "@end", y=70),
             pin("X5", "RETRASADO", "El bloqueo ciego", "Si X2", tone="red", size=30), pin("X2", "SE QUEDA CON O2", "Si X2", "ventana de pase", tone="red", size=30),
             {"type": "stamp", "text": "CANASTA FÁCIL", "badge": "+2", "from": "hacia el aro.>-0.2", "to": "@end", "y": 760}])
shot("c4_r3", "Cap 4 - read 3: the pop", "Tercera-0.15", "B", [[0, 1.45], ["Si X2 ayuda", 1.9], ["sobre la continuación.>", 2.25], ["el dos se abre", 2.3], ["y recibe", 3.2, "inOut"],
      ["para lanzar.>", 4.65], ["@end", 5.0]],
     cam((0, 'B'), ("el dos se abre", orb([-0.4, 6.8, 0.8], 11.0, 48, -10, 38), "inOut"), ("@end", orb([0.2, 8.2, 1.2], 8.0, 58, -5, 40), "linear")),
     ov3=[ring("X2", "Si X2 ayuda", "y recibe"), route("X2", 1.9, 2.9, "Si X2 ayuda", "y recibe", trail=True, width=0.14), route("O2", 2.05, 3.2, "el dos se abre", "@end", trail=True),
          {"type": "passLane", "src": "O1", "dst": "O2", "from": "y recibe-0.3", "to": "para lanzar"}, ring("O2", "y recibe", "@end", True)],
     screen=[{"type": "rewind", "from": 0, "to": 0.35}, chip("3 · LA APERTURA EXTERIOR", 0.1, "@end", y=70),
             pin("X2", "SALTA A LA CONTINUACIÓN", "Si X2 ayuda", "y recibe", tone="red", size=30),
             {"type": "stamp", "text": "TIRO LIBERADO", "badge": "+3", "from": "para lanzar.>", "to": "@end", "y": 760}])
shot("c4_rule", "Cap 4 - read the advantage", "No se trata de elegir-0.15", "B", [[0, 2.0], ["@end", 2.0]],
     cam((0, 'A'), ("@end", orb([-0.4, 5.4, 0], 16.0, 14, 0, 40), "linear")),
     ov3=[ring("O1", 0.1, "@end"), ring("O5", 0.1, "@end"), ring("O2", 0.1, "@end")],
     screen=[{"type": "scrim", "opacity": 0.45, "from": 0, "to": "@end"}, title(["NO ELEGIR ANTES.", "IDENTIFICAR LA VENTAJA."], 0.1, "@end", y=380, size=92, gold=(1,))])

# ---------------- CAP 5 defensive responses
shot("c5_drop", "Cap 5 - scenario A drop", "Escenario A-0.2", "D", [[0, 0.0], ["X5 se queda", 0.4], ["penetración y la continuación.>", 1.4, "inOut"], ["Al estar hundido", 1.6], ["el uno gana", 2.0],
      ["tras bote.>", 2.45], ["ayuda dentro.>", 3.6, "inOut"], ["@end", 4.2]],
     cam((0, 'B'), ("Al estar hundido", orb([-1.2, 6.2, 0.6], 11.0, 44, 8, 38), "inOut"), ("@end", orb([-1.8, 7.0, 1.0], 9.0, 48, 10, 40), "linear")),
     ov3=[ring("X5", "X5 se queda", "pero el uno", True), {"type": "screen", "at": [-1.0, 5.2], "n": 2, "facing": 2.214, "from": "Al estar hundido", "to": "pero el uno"},
          ring("O1", "el uno gana", "@end", True), {"type": "separation", "a": "O1", "b": "X5", "from": "el uno gana", "to": "@end"}, ring("O2", "el dos puede", "@end")],
     screen=[card(5, "RESPUESTAS DEFENSIVAS", 0.1, "X5 se queda"), chip("ESCENARIO A · DROP", "X5 se queda", "@end", y=70),
             pin("X5", "HUNDIDO", "X5 se queda", "pero el uno", tone="red", size=30),
             {"type": "stamp", "text": "TIRO TRAS BOTE", "from": "tras bote.>", "to": "@end", "y": 760}])
shot("c5_switch", "Cap 5 - scenario B switch", "Escenario B-0.2", "E", [[0, 0.0], ["X1 y X5", 0.85], ["intercambian", 1.3, "inOut"], ["lo comunican.>", 1.9], ["Si X2 también", 1.9],
      ["desajustes.>", 2.6, "inOut"], ["El cinco puede sellar", 2.6], ["cerca del aro.>", 3.95, "inOut"], ["No es lo mismo", 4.2], ["@end", 4.4]],
     cam((0, 'B'), ("El cinco puede sellar", orb([-0.6, 3.6, 0.8], 10.0, 50, 15, 40), "inOut"), ("@end", orb([-0.4, 3.0, 0.9], 9.0, 54, 18, 40), "linear")),
     ov3=[ring("X1", "X1 y X5", "@end"), ring("X5", "X1 y X5", "El cinco puede sellar"), ring("O5", "El cinco puede sellar", "@end", True),
          {"type": "passLane", "src": "O1", "dst": "O5", "from": "cerca del aro-0.4", "to": "cerca del aro.>"}],
     screen=[chip("ESCENARIO B · CAMBIOS", 0.1, "No es lo mismo-0.1", y=70), pin("X5", "CAMBIO", "intercambian", "Si X2 también", size=30), pin("X1", "CAMBIO", "intercambian", "Si X2 también", size=30),
             pin("X1", "DESAJUSTE: X1 SOBRE O5", "desajustes", "@end", tone="red", size=30),
             title(["CAMBIAR EL DIRECTO", "≠ CAMBIARLO TODO"], "No es lo mismo", "@end", y=60, size=70, gold=(1,))])
shot("c5_trap", "Cap 5 - scenario C sustained 2v1", "Escenario C-0.2", "F", [[0, 0.0], ["defensa agresiva", 0.6], ["sobre el balón.>", 1.9, "inOut"], ["El uno debe soltar", 1.9],
      ["a tiempo", 2.25], ["continuación corta.>", 2.8], ["El cinco recibe", 2.8], ["un cuatro contra tres", 3.35], ["rotar al lado débil.>", 4.3, "inOut"], ["@end", 5.7]],
     cam((0, 'B'), ("El cinco recibe", orb([-2.0, 5.6, 0.6], 13.0, 34, -12, 38), "inOut"), ("@end", orb([-3.4, 4.0, 0.8], 11.0, 44, -25, 40), "linear")),
     ov3=[ring("X1", "dos contra uno", "El uno debe soltar"), ring("X5", "dos contra uno", "El uno debe soltar"), ring("O5", "continuación corta", "@end", True),
          {"type": "passLane", "src": "O1", "dst": "O5", "from": "a tiempo", "to": "continuación corta.>"}, ring("X4", "obliga a rotar", "@end"),
          {"type": "passLane", "src": "O5", "dst": "O4", "from": "rotar al lado débil-0.2", "to": "rotar al lado débil.>+0.6"}, ring("O4", "rotar al lado débil.>", "@end", True)],
     screen=[chip("ESCENARIO C · 2c1 SOSTENIDO", 0.1, "@end", y=70), pin("X5", "2c1", "dos contra uno", "El uno debe soltar", tone="red", size=30),
             pin("O5", "CONTINUACIÓN CORTA", "continuación corta", "un cuatro contra tres", size=30), pin("X4", "ROTA", "obliga a rotar", "rotar al lado débil.>", tone="red", size=30),
             chip("4c3", "un cuatro contra tres", "@end", align='right', y=70)])
shot("c5_sum", "Cap 5 - what the answer depends on", "En todos-0.15", "A", [[0, 1.7], ["@end", 1.7]],
     cam((0, 'A'), ("@end", orb([-0.4, 5.4, 0], 16.0, 14, 0, 40), "linear")),
     screen=[{"type": "scrim", "opacity": 0.5, "from": 0, "to": "@end"}, title(["POSICIÓN"], "posición", "@end", y=300, size=80),
             title(["TIEMPO DE RECUPERACIÓN"], "tiempo de recuperación", "@end", y=420, size=80), title(["COORDINACIÓN"], "la coordinación de", "@end", y=540, size=80, gold=())])

# ---------------- CAP 6 common mistakes: side-by-side ERROR | CORRECCION
def err(id, n, label, at, bad, good, rm_bad, rm_good, cam_bad=None, cam_good=None):
    cb = cam_bad or orb([-0.8, 6.4, 0.4], 12.5, 40, 0, 44)
    cg = cam_good or cb
    shot(id, f"Cap 6 - mistake {n}", at, bad, rm_bad, cam((0, cb)),
         screen=[title([f"{n} · {label}"], 0.1, "@end", y=40, size=56),
                 chip("ERROR", 0.2, "@end", tone='red', align='left', y=140, size=44), chip("CORRECCIÓN", 0.2, "@end", align='right', y=140, size=44)],
         split={"play": good, "remap": rm_good, "camera": cam((0, cg)), "dir": "h", "ratio": 0.5})
err("c6_angle", 1, "MAL ÁNGULO DEL BLOQUEO DIRECTO", "Uno: mal ángulo-0.2", "G", "A", [[0, 0.3], ["@end", 4.2]], [[0, 0.3], ["@end", 2.3]])
shots[-1]["screen"].insert(0, card(6, "ERRORES FRECUENTES", 0.1, 2.0)); shots[-1]["screen"][1]["from"] = 2.0
err("c6_early", 2, "BLOQUEO CIEGO ADELANTADO", "Dos: bloqueo ciego adelantado-0.2", "H", "A", [[0, 0.0], ["@end", 4.4]], [[0, 0.3], ["@end", 3.0]])
err("c6_late", 3, "APERTURA TARDÍA", "Tres: apertura tardía-0.2", "I", "B", [[0, 0.8], ["@end", 4.4]], [[0, 0.8], ["@end", 4.65]])

# ---------------- CAP 7 training progression (same play, players hidden)
ALLX = ["X1", "X2", "X3", "X4", "X5"]
shot("c7_3c0", "Cap 7 - 3c0", "Empezamos-0.2", "A", [[0, 0.0], ["@end", 3.65]], cam((0, orb([-0.8, 6.2, 0.3], 13.5, 38, 0, 38))), hide=ALLX + ["O3", "O4"],
     screen=[card(7, "METODOLOGÍA DE ENTRENAMIENTO", 0.1, "orientación-0.1"), chip("3c0 · SIN DEFENSA", "orientación", "@end", y=70),
             chip("ÁNGULO · SINCRONIZACIÓN · PASE", "orientación", "@end", align='right', y=70, size=38)])
shot("c7_guided", "Cap 7 - 3c3 guided", "Después, tres contra tres guiado-0.2", "B", [[0, 0.0], ["@end", 4.65]], cam((0, orb([-0.8, 6.2, 0.3], 13.5, 38, 0, 38))), hide=["O3", "O4", "X3", "X4", "X1"],
     screen=[chip("3c3 GUIADO", 0.1, "@end", y=70), chip("EL ENTRENADOR INDICA LA REACCIÓN DEFENSIVA", "el entrenador", "@end", align='right', y=70, size=36)])
shot("c7_live", "Cap 7 - 3c3 live", "Luego-0.2", "A", [[0, 0.0], ["@end", 3.65]], cam((0, orb([-0.8, 6.2, 0.3], 13.5, 38, 0, 38))), hide=["O3", "O4", "X3", "X4", "X1"],
     screen=[chip("3c3 LIBRE", 0.1, "@end", y=70), chip("LA DEFENSA ELIGE · EL ATAQUE DECIDE", "la defensa elige", "@end", align='right', y=70, size=36)])
shot("c7_5c5", "Cap 7 - 5c5", "Y finalmente-0.2", "F", [[0, 0.0], ["@end", 5.7]], cam((0, 'B'), ("@end", orb([-1.6, 5.6, 0.3], 14.5, 40, -10, 38), "linear")),
     screen=[chip("5c5 · AYUDAS, ROTACIONES, LADO DÉBIL", 0.1, "El objetivo-0.1", y=70),
             title(["DECIDIR,", "NO MEMORIZAR."], "El objetivo", "@end", y=60, size=80, gold=(1,))])

# ---------------- CAP 8 knowledge check + close
shot("c8_check", "Cap 8 - check your read", "una secuencia.>+1.9", "B", [[0, 0.6], ["Qué ventaja está", 1.6], ["concediendo la defensa?>", 2.3, "out"], ["X2 ha saltado", 2.3],
      ["el pase correcto", 2.6], ["apertura exterior del dos.>", 4.65, "inOut"], ["@end", 5.0]],
     cam((0, 'B'), ("X2 ha saltado", orb([-0.4, 6.6, 0.8], 11.5, 46, -8, 38), "inOut"), ("@end", orb([0.2, 8.2, 1.2], 8.5, 56, -5, 40), "linear")),
     ov3=[ring("X2", "X2 ha saltado", "el pase correcto"), {"type": "passLane", "src": "O1", "dst": "O2", "from": "el pase correcto", "to": "apertura exterior del dos"}, ring("O2", "el pase correcto", "@end", True)],
     screen=[card(8, "COMPRUEBA TU LECTURA", 0.1, "concediendo la defensa?>"),
             {"type": "freeze", "label": "PIENSA", "from": "concediendo la defensa?>", "to": "X2 ha saltado-0.05"},
             title(["¿QUÉ VENTAJA ESTÁ", "CONCEDIENDO LA DEFENSA?"], "Qué ventaja está", "X2 ha saltado-0.05", y=60, size=70, gold=(1,)),
             {"type": "countdown", "label": "3 S", "from": "concediendo la defensa?>+0.15", "to": "X2 ha saltado-0.1", "y": 860},
             chip("RESPUESTA: APERTURA EXTERIOR DEL 2", "X2 ha saltado", "@end", y=70),
             pin("X2", "SALTA A LA CONTINUACIÓN", "X2 ha saltado", "el pase correcto", tone="red", size=30),
             {"type": "stamp", "text": "TIRO LIBERADO", "badge": "+3", "from": "apertura exterior del dos.>", "to": "@end", "y": 760}])
shot("c8_close", "Cap 8 - conclusion", "No se trata de memorizar-0.15", "A", [[0, 1.7], ["@end", 1.95]],
     cam((0, 'A'), ("@end", orb([-0.4, 5.4, 0], 15.5, 16, 0, 40), "linear")),
     screen=[{"type": "scrim", "opacity": 0.55, "from": 0, "to": "@end"},
             title(["GENERAR Y RECONOCER", "VENTAJAS."], 0.1, "Ángulo, sincronización-0.1", y=330, size=96, gold=(1,)),
             title(["ÁNGULO"], "Ángulo, sincronización", "@end", y=250, size=100), title(["SINCRONIZACIÓN"], "sincronización y lectura", "@end", y=380, size=100),
             title(["LECTURA"], "y lectura", "@end", y=510, size=100, gold=()),
             {"type": "logo", "big": True, "width": 150, "y": 820, "from": "y lectura.>+0.5", "to": "@end"}])

gaps = [("cómo entrenarlo.", 2.4), ("utiliza el bloqueo.", 0.6), ("continúa hacia canasta.", 0.6), ("se abre al perímetro.", 0.9),
        ("y la apertura exterior.", 2.4), ("es la sincronización.", 1.6), ("pegado al bloqueo.", 0.6), ("atacando el aro.", 0.8),
        ("de distancia.", 0.8), ("la defensa se anticipa.", 0.6), ("ya ha recuperado.", 2.4), ("tres lecturas.", 1.2),
        ("penetrar o lanzar.", 2.0), ("pase hacia el aro.", 2.0), ("recibe para lanzar.", 2.0), ("concede la defensa.", 2.4),
        ("ayuda dentro.", 1.4), ("lo comunican.", 0.5), ("cerca del aro.", 1.2), ("cambiarlo todo.", 1.4), ("rotar al lado débil.", 2.0),
        ("de los defensores", 2.4), ("gana la ventaja.", 1.6), ("X5 queda retrasado.", 1.6), ("ya no llega.", 2.4),
        ("técnica de pase.", 1.0), ("predeterminado.", 0.8), ("el ataque decide.", 0.8), ("espaciado del lado débil.", 1.0),
        ("una secuencia.", 2.4), ("concediendo la defensa?", 3.6), ("exterior del dos.", 1.4)]
ep = {
    "id": "fbcv-spain-b-formacion-es",
    "title": "FBCV x E2A pilot: Spain Pick & Roll, ejecución, lecturas y respuestas defensivas (formación 16:9, private demo)",
    "brand": "fbcv", "fps": 30,
    "narrator_override": True,
    "override_owner_message": "Owner MASTER PROMPT E2A BASKETBALL x FBCV (2026-12-03): Spanish narration with a voice from Spain; owner approved the voice spend on the decision card (Alfonso ojQay683Djgv4wTV7JZW, eleven_v4, one take per chapter, 3,959 cr). Exception to the Nathaniel standard for this FBCV pilot only.",
    "voiceRaw": "tactical/fbcv-spain-b/voice-raw.flac", "wordsRaw": "fbcv-spain-b-formacion-es.words-raw.json",
    "voice": "tactical/fbcv-spain-b/voice.wav", "voiceMix": "tactical/fbcv-spain-b/voice.mix.wav",
    "preroll": 0.12, "tail": 2.5,
    "gaps": [{"after": a, "sec": s, "why": "visual room"} for a, s in gaps],
    "plays": {"A": "spain-a-roll-fbcv", "B": "spain-b-pop-fbcv", "C": "spain-c-drive", "D": "spain-d-drop", "E": "spain-e-switch",
              "F": "spain-f-trap", "G": "spain-g-badangle", "H": "spain-h-early", "I": "spain-i-latepop"},
    "shots": shots,
    "keywords": ["spain pick and roll", "bloqueo directo", "bloqueo ciego", "continuación", "apertura exterior", "sincronización", "drop", "cambios",
                 "dos contra uno", "lado débil", "ángulo", "lectura", "ventaja"],
    "subtitleY": 935, "subtitleSize": 44, "subtitleCase": "sentence",
    "subtitleHide": [],
    "music": {"src": "tactical/fbcv-spain-b/music.mp3", "volume": 1},
}
json.dump(ep, open(os.path.join(D, 'fbcv-spain-b-formacion-es.json'), 'w'), ensure_ascii=False, indent=1)
print('shots', len(shots))
