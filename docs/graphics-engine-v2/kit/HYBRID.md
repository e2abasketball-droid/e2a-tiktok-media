# Reel HÍBRIDO: jugada real explicada + desglose 3D (gev2 V3)

Formato nuevo (dueño, 25 dic 2026, hilo «Recrear dos jugadas de Instagram en 3D»): primero la jugada **real** explicada como en la
referencia, después la misma jugada con **nuestros gráficos 3D**. Primer uso: dos reels Milan (ref. IG DhYKYC7xBO4), A = «Spain falso»
vs Efes, B = sello + esquina vs Bayern. Una toma de Nathaniel por vídeo; todo se cuelga de ella.

## Piezas
| Pieza | Herramienta | Qué hace |
|---|---|---|
| Jugada 3D | `tools/gev2/tactics/scenarios/milan/gev2-milan-{a,b}.json` → `scenario.py` → `intel.py` → `bodies.py` | motor de escenarios (TACTICS_V2), validador PASS |
| Mitad 3D | `tools/gev2/pieces/hybrid.py` + `stories/milan-{a,b}.json` | historia genérica: escenas ancladas a palabras de la toma (`t0` = segundo de la toma donde empieza el 3D), títulos, etiquetas, subtítulos, `--check` |
| Mitad real | `tools/gev2/pieces/hybrid_real.py spec.json --src ref.mp4` | banda de vídeo real sobre azul marino, títulos Anton, chip del partido, subtítulos blancos mínimos, aros/flechas/etiquetas **solo en congelados** (sin tracking) |
| Sonido | `tools/gev2/pieces/hybrid_audio.py sound.json` | toma continua (solo se quita la cola = hook alternativo), pista con licencia, SFX de la librería E2A, −14 LUFS, luego `e2a_audio_gate.py` |
| Trial | `tools/gev2/pieces/hybrid_trial.py` | otro montaje: payoff 3D primero con el hook alternativo, parte real con otro layout, 3D reencuadrado, música distinta |

## Reglas aprendidas
- **El clip de referencia es de terceros: nunca entra en git** (repo público). Se lee desde fuera (`/tmp/...`) y solo se entrega en Project files.
- No usar el audio de la referencia (público, botes de balón: regla del dueño).
- Elegir tramos **limpios** de la referencia: los creadores suelen quemar etiquetas/aros propios. Escanear con una hoja de contactos cada 0,3 s
  y evitar esos tramos; nuestros gráficos van en congelados de fotogramas limpios.
- Coordenadas de los aros = píxeles del fotograma fuente (pies del jugador). Comprobar con un fotograma ampliado con rejilla antes de renderizar:
  una primera estimación desde una hoja pequeña falló ~100 px.
- Cada segmento puede tener su propio `crop` (zoom); un recorte de otra proporción mantiene el centro de la banda.
- Cámara lenta = fotograma más cercano (mezclar dos fotogramas en movimiento deja fantasmas).
- La alineación TTS alarga los finales de palabra dentro de las pausas (~0,25 s): el corte del hook alternativo se coloca por energía (< −55 dB).
- Pistas `music/cinematic`: solo cine-09/10 duran 45 s; las demás (30 s) no cubren un reel de 40 s.

## Comandos (reel A)
```bash
python3 tools/gev2/tactics/scenario.py tools/gev2/tactics/scenarios/milan/gev2-milan-a.json
python3 tools/gev2/tactics/intel.py template/tactical/plays/gev2-milan-a.json
python3 tools/gev2/bodies.py gev2-milan-a --out /tmp/mil/anim
python3 tools/gev2/pieces/hybrid.py tools/gev2/pieces/stories/milan-a.json --anim /tmp/mil/anim --out /tmp/mil/a/edit0.json --srt /tmp/mil/a/subs3d.srt
python3 tools/gev2/pieces/upgrade.py /tmp/mil/a/edit0.json /tmp/mil/a/edit.json --look v3
GEV2_ANIM=/tmp/mil/anim python3 tools/gev2/pieces/placement.py /tmp/mil/a/edit.json /tmp/mil/a/placed.json --report /tmp/mil/a/placed.report.json
# plancha sin capas (ULTRA) + títulos encima sin audio
node scripts/gev2-export.mjs /tmp/mil/a/plate.json /tmp/mil/a/plate.mp4 --preset reel --profile ULTRA --serve /tmp/mil/bundle --frames /tmp/mil/a/fr_plate --budget 420 --segment 180
bash ../tools/gev2/pieces/overlay.sh /tmp/mil/a/placed.json /tmp/mil/bundle /tmp/mil/a/fr_plate /tmp/mil/a/3d.mp4
python3 tools/gev2/pieces/hybrid_real.py /tmp/mil/ra/spec.json --src /tmp/ref1/ref.mp4 --out /tmp/mil/ra/real.mp4 --srt /tmp/mil/ra/real.srt
python3 tools/gev2/pieces/hybrid_audio.py /tmp/mil/snd/a.json --out /tmp/mil/snd/a
# máster = real + 3D + mezcla (concat con ffmpeg); trial: hybrid_audio con "splice" + hybrid_real con el layout trial + hybrid_trial.py
```
Las especificaciones de la parte real y del sonido de los reels Milan están en `template/tactical/episodes/milanspain/` (sin metraje).

## V002 del reel B (26 dic): cambios de jugada en la parte 3D
- Jugada en espejo (bloqueo hacia el otro lado): negar x de `at`, `near`, `via`, `toward`, `path`, `want` en el escenario; en la historia negar `yaw` de las cámaras y la x de los pintores con coordenadas.
- Mano del bote: `"hands": {"O2": "L"}` en el escenario.
- Defensor que se pasa de largo en la finta: `coverage.flyby = {"X2": {"at": "fake.start", "dur": 0.6, "past": 2.2, "side": 0.8, "land": 1.0}}` (defense.py, opt-in).
- OJO: después de `bodies.py`, copiar `/tmp/mil/anim/<play>.*` a `<bundle>/public/gev2/anim/`: el render lee la animación del bundle y, si no, enseña la jugada vieja con las cámaras nuevas.
- Para que se vea que tira solo, la cámara del tiro va lateral (separación de lado, no en profundidad).

## V004 (27 dic): dos correcciones del dueño en el 3D
- A: «que el jugador que recibe en el triple reciba ya con los pies encarados hacia el aro». Nuevo opt-in `flags.shotReady` en el escenario:
  `scenario.py` (engine_actions) hace que un receptor que tira tras la recepción gire el cuerpo al **aro** (no al pasador) en los últimos 0,45 s
  antes de recibir, y `play.ts` (shotReady) abre el pecho solo un 20 % al pasador. Sin el flag, todo igual que antes.
- B: el bloqueo va a la izquierda y **Mathews sale a la esquina del mismo lado** (izquierda), no a la contraria. En el escenario: negar x de
  O2, O4, `seal.near/want`, `cut/fake/one.path`; el tirador de la esquina del lado débil (O3) pasa al otro lado. Las cámaras tácticas
  mantienen el yaw negativo (la orientación de la pantalla no cambia entre escenas); las de seguimiento del tiro cambian de signo.
