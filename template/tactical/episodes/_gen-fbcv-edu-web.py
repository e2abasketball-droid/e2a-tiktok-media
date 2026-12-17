#!/usr/bin/env python3
"""FBCV x E2A Spain Pick & Roll: VIDEO DE FORMACION WEB ES v1 (16:9, composition Tactical3DLandscape).
Owner brief 3 Dec 21:18Z ("V4 animation rebuild + professional educational edition"). Private demo, never publish.
  * calm, linear, stable cameras, one explanation = one visual; NO music, NO sfx, no hook, no CTA;
  * no FBCV logo / institutional branding: no episode.brand (E2A palette for the few graphics), noCourtLogo;
  * subtitles NOT burned in (noSubtitles): separate SRT;
  * plays: A = fbcv-v4-a-roll (the validated roller finish, E2A_SpainPnR_RollerCatchFinish_Validated), B = fbcv-v4-b-pop;
  * only the two validated reads are demonstrated (continuation, perimeter pop). No third read.
Voice: Alfonso (Spain), one take (2,162 cr, flow Av63Bp3GvncYPf8HURFr), script internal/v4/edu/guion_formacion_web_v1.md.
  python3 tactical/episodes/_gen-fbcv-edu-web.py && python3 scripts/tactical-voice.py tactical/episodes/fbcv-edu-web-es-v1.json
"""
import json, os
D = os.path.dirname(os.path.abspath(__file__))


def orb(target, dist, pitch, yaw, fov=36):
    return {"type": "orbit", "target": target, "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}


CAM = {
    'over': orb([-0.4, 5.4, 0], 16.5, 12, 0, 40),        # tactical, near top-down
    'high': orb([-0.6, 5.8, 0], 15.0, 38, 0, 38),        # high 3/4 from half court
    'side': orb([-0.6, 5.6, 0.6], 13.5, 52, 70, 38),     # high side view
    'fin': orb([-0.4, 4.4, 1.0], 12.5, 50, 8, 38),       # high 3/4 with the rim and the glass in frame
}


def cam(*keys):
    out = []
    for k in keys:
        rig = CAM[k[1]] if isinstance(k[1], str) else k[1]
        d = {"at": k[0], "rig": rig}
        if len(k) > 2:
            d["ease"] = k[2]
        out.append(d)
    return out


def drift(name, dd=-0.8, dyaw=3):
    """same preset, slowly pushed in (stable, no cut)"""
    r = dict(CAM[name])
    r = {**r, "dist": r["dist"] + dd, "yaw": r["yaw"] + dyaw}
    return r


ring = lambda p, f, t, pulse=False: {"type": "ring", "player": p, "from": f, "to": t, **({"pulse": True} if pulse else {})}
pin = lambda p, text, f, t, tone=None, size=30: {"type": "pin", "player": p, "text": text, "from": f, "to": t, "dy": -90, "size": size, **({"tone": tone} if tone else {})}
route = lambda p, t0, t1, f, t: {"type": "route", "player": p, "t0": t0, "t1": t1, "from": f, "to": t, "trail": True}
chip = lambda text, f, t: {"type": "chip", "text": text, "from": f, "to": t, "align": "left", "y": 60, "size": 36}
freeze = lambda f, t: {"type": "freeze", "label": "PAUSA", "from": f, "to": t}

shots = []


def shot(id, name, at, play, remap, camera, ov3=(), screen=()):
    shots.append({"id": id, "name": name, "at": at, "play": play, "remap": remap, "camera": camera,
                  "ov3": list(ov3), "screen": list(screen), "sfx": []})


# 1 Introduccion: the whole action once at real speed under the title
shot("s1_intro", "1 Introduccion", 0, "A", [[0, 0.0], [2.0, 0.0], [7.6, 5.6], ["@end", 5.6]],
     cam((0, 'high'), ("@end", drift('high', -1.2, 4), "linear")),
     screen=[{"type": "title", "lines": ["SPAIN PICK AND ROLL"], "gold": [0], "from": 0.3, "to": "Partimos-0.4", "y": 70, "size": 84,
              "sub": "Concepto, ejecución y lecturas defensivas"}])

# 2 Colocacion inicial: set-up, labels one by one
shot("s2_set", "2 Colocacion inicial", "Partimos-0.3", "A", [[0, 0.0], ["@end", 0.0]],
     cam((0, 'over'), ("@end", drift('over', -1.0, 0), "linear")),
     screen=[pin("O1", "BASE (1)", "El base tiene", "@end"), pin("O5", "BLOQUEO DIRECTO (5)", "El pívot", "@end"),
             pin("O2", "BLOQUEO CIEGO (2)", "Un tercer jugador", "@end"),
             pin("O3", "ESQUINA (3)", "Los otros dos atacantes", "@end", tone="white"), pin("O4", "ESQUINA (4)", "Los otros dos atacantes", "@end", tone="white")])

# 3 Primer bloqueo: real speed, short pause on the contact
shot("s3_pick", "3 Primer bloqueo", "Primera acción-0.3", "A",
     [[0, 0.0], ["El pívot sube", 0.0], ["El pívot sube+1.22", 1.22], ["El base lo utiliza", 1.22], ["El base lo utiliza+0.33", 1.55], ["@end", 1.55]],
     cam((0, 'high'), ("@end", drift('high', -0.8, 3), "linear")),
     ov3=[{"type": "screen", "player": "O5", "n": 1, "facing": 0.0, "from": "El pívot sube+1.1", "to": "El defensor del pívot se hunde"},
          ring("X5", "El defensor del pívot se hunde", "@end")],
     screen=[freeze("El pívot sube+1.22", "El base lo utiliza")])

# 4 Segundo bloqueo: blind screen at half speed, pause on the contact, then the roll at real speed
shot("s4_blind", "4 Segundo bloqueo", "Segunda acción-0.3", "A",
     [[0, 1.55], ["bloquea por la espalda-0.54", 1.55], ["bloquea por la espalda", 1.82], ["El pívot queda", 1.82], ["El pívot queda+0.65", 2.47], ["@end", 2.47]],
     cam((0, 'side'), ("@end", drift('side', -0.8, -3), "linear")),
     ov3=[{"type": "screen", "at": [-0.98, 5.3], "n": 2, "facing": 2.214, "from": "bloquea por la espalda-0.1", "to": "El pívot queda"},
          ring("X5", "bloquea por la espalda", "El pívot queda"),
          route("O5", 1.82, 3.05, "El pívot queda", "@end")],
     screen=[freeze("bloquea por la espalda", "El pívot queda")])

# 5 Primera lectura: the continuation, whole action at real speed (validated finish)
shot("s5_read1", "5 Primera lectura: continuacion", "Primera lectura.-0.3", "A",
     [[0, 2.47], ["recibe en carrera-0.58", 2.47], ["recibe en carrera+1.55", 4.6], ["@end", 4.6]],
     cam((0, 'fin'), ("@end", drift('fin', -0.6, 2), "linear")),
     ov3=[ring("X2", "se queda con su jugador", "Nadie tiene"), ring("O5", "Nadie tiene asignada", "recibe en carrera-0.6", True),
          {"type": "passLane", "src": "O1", "dst": "O5", "from": "recibe en carrera-0.6", "to": "recibe en carrera"}],
     screen=[chip("LECTURA 1 · LA CONTINUACIÓN", 0.2, "se queda con su jugador")])

# 5b Repeticion: 0.6x, pause on the pass with the pass lane, then the catch and the finish
shot("s5b_replay", "5b Repeticion", "Volvemos a verlo-0.3", "A",
     [[0, 1.6], ["El pase sale-0.4", 1.6], ["El pase sale+1.18", 2.55], ["Esa es la responsabilidad", 2.55],
      ["Esa es la responsabilidad+3.42", 4.6], ["@end", 4.6]],
     cam((0, 'high'), ("Esa es la responsabilidad", 'fin', "inOut"), ("@end", drift('fin', -0.6, 2), "linear")),
     ov3=[{"type": "passLane", "src": "O1", "dst": "O5", "from": "El pase sale+1.0", "to": "Esa es la responsabilidad"},
          ring("X5", "ha quedado detrás", "el defensor que podría"), ring("X2", "el defensor que podría", "Esa es la responsabilidad")],
     screen=[{"type": "rewind", "label": "REPETICIÓN · 0.6×", "from": 0, "to": "El pase sale-0.4"},
             freeze("El pase sale+1.18", "Esa es la responsabilidad")])

# 6 Segunda lectura: perimeter pop, same camera as segment 3 (direct comparison)
shot("s6_read2", "6 Segunda lectura: apertura exterior", "Segunda lectura,-0.3", "B",
     [[0, 1.5], ["salta a la continuación-0.45", 1.5], ["salta a la continuación+0.1", 2.05], ["Se abre", 2.05], ["Se abre+4.05", 6.1], ["@end", 6.1]],
     cam((0, 'high'), ("@end", drift('high', -0.8, 3), "linear")),
     ov3=[ring("X2", "deja a su jugador", "Se abre"), route("O2", 2.05, 3.25, "Se abre", "@end"),
          {"type": "passLane", "src": "O1", "dst": "O2", "from": "Se abre+0.95", "to": "Se abre+1.55"}],
     screen=[chip("LECTURA 2 · LA APERTURA EXTERIOR", 0.2, "Ahora el defensor")])

# 6b La disyuntiva: pause on the pass, two rings
shot("s6b_dilemma", "6b La disyuntiva", "La defensa tiene que elegir-0.3", "B", [[0, 3.05], ["@end", 3.05]],
     cam((0, 'over'), ("@end", drift('over', -0.8, 0), "linear")),
     ov3=[ring("O5", "proteger el aro o", "@end", True), ring("O2", "defender el tiro", "@end", True)],
     screen=[freeze(0, "@end"), pin("O5", "PROTEGER EL ARO", "proteger el aro o", "@end"), pin("O2", "DEFENDER EL TIRO", "defender el tiro", "@end")])

# 7 Resumen: overview, three numbered steps, clean end
shot("s7_recap", "7 Resumen", "En resumen-0.3", "A", [[0, 0.0], ["@end", 0.0]],
     cam((0, 'over'), ("@end", drift('over', -1.2, 0), "linear")),
     screen=[{"type": "scrim", "opacity": 0.45, "from": 0, "to": "@end"},
             {"type": "step", "n": 1, "text": "BLOQUEO DIRECTO", "from": "resumen bloqueo directo+0.4", "to": "@end", "y": 330},
             {"type": "step", "n": 2, "text": "BLOQUEO CIEGO", "from": "bloqueo ciego y lectura", "to": "@end", "y": 450},
             {"type": "step", "n": 3, "text": "LECTURA DE LA DEFENSA", "from": "lectura de la defensa", "to": "@end", "y": 570}])

gaps = [("opciones de finalización.", 1.2), ("defensores de la zona.", 1.0), ("a la espera de la continuación.", 0.8),
        ("camino libre hacia el aro.", 1.0), ("supera el bloqueo.", 0.6), ("con la mano derecha.", 1.5),
        ("nadie protege el aro.", 1.0), ("lanza sin oposición.", 1.5), ("ambas cosas a la vez.", 1.0)]
ep = {
    "id": "fbcv-edu-web-es-v1",
    "title": "FBCV x E2A pilot: Spain Pick and Roll, vídeo de formación web ES v1 (16:9, private demo, not for publication)",
    "fps": 30,
    "narrator_override": True,
    "override_owner_message": "Owner MASTER PROMPT E2A BASKETBALL x FBCV (2026-12-03): Spanish narration with a voice from Spain (Alfonso). Owner V4 brief 3 Dec 21:18Z asked for the educational edition; one take, 2,162 cr. Exception to the Nathaniel standard for this FBCV pilot only.",
    "voiceRaw": "tactical/fbcv-edu-v1/voice-raw.mp3", "wordsRaw": "fbcv-edu-web-es-v1.words-raw.json",
    "voice": "tactical/fbcv-edu-v1/voice.wav",
    "preroll": 0.4, "tail": 2.5,
    "gaps": [{"after": a, "sec": s, "why": "calm educational pacing"} for a, s in gaps],
    "plays": {"A": "fbcv-v4-a-roll", "B": "fbcv-v4-b-pop"},
    "shots": shots,
    "keywords": [],
    "noSubtitles": True, "noCourtLogo": True,
    "athleteRenderer": "v33", "pinV2": True,
}
json.dump(ep, open(os.path.join(D, 'fbcv-edu-web-es-v1.json'), 'w'), ensure_ascii=False, indent=1)
print('shots', len(shots))
