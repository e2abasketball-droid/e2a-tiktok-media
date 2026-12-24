# Noche del 23 al 24 de diciembre de 2026: dónde está cada cosa y cómo seguir

Encargo del propietario (PDF "Overnight Production & Development", 23 de diciembre, 20:59 hora de Madrid): **1.** rehacer el reel "Two Screens. Three Ways to Score" con los gráficos nuevos, listo para publicar; **2.** llevar el motor
a la V3.0. Sin publicar, sin gastos, sin preguntas durante la noche. Si el trabajo se corta, se sigue desde aquí.

## 1. Reel Zone Offense Remaster (rama `claude/project-thread-ea4muq`)
| Qué | Dónde |
|---|---|
| Jugada: una base y tres respuestas | `tools/gev2/tactics/scenarios/base/gev2-z212.json`, `gev2-z212-{cut,three,inside}.json` |
| Historia: textos, tiempos, cámaras de cada final, sonido | `tools/gev2/pieces/stories/zone-212-two-screens.json` y `.words.json` |
| Generador del montaje y del sonido | `tools/gev2/pieces/reads.py`, `reads_audio.py`; guía en `kit/LECTURAS.md` |
| Voz (toma del 4 de diciembre, no se regenera) | carpeta privada del proyecto, `tactical-studio/two-screens-three-ways-v3/audio/voice-A.flac` |
| Entrega | carpeta del proyecto, `E2A_OVERNIGHT_GRAPHICS_DEVELOPMENT/01 READY TO PUBLISH/` |

Rehacerlo desde cero en una máquina nueva (unos 5 minutos de cuerpos y 35 de dibujo):
```bash
A=/tmp/gev2/anim; mkdir -p $A; for k in cut three inside; do python3 tools/gev2/bodies.py template/tactical/plays/gev2-z212-$k.json --out $A & done; wait
S=tools/gev2/pieces/stories/zone-212-two-screens.json
GEV2_ANIM=$A python3 tools/gev2/pieces/reads_audio.py $S --voice voice-A.flac --out /tmp/audio
GEV2_ANIM=$A python3 tools/gev2/pieces/reads.py $S --mix /tmp/audio/mix.wav --out /tmp/master.json --srt /tmp/master.srt        # y otra vez con --end follow, y con --clean sin --mix
cd template && GEV2_ATHLETES=/none GEV2_ANIM=$A GEV2_SEQ=/none scripts/gev2-bundle.sh /tmp/bundle
node scripts/gev2-export.mjs /tmp/master.json /tmp/master.mp4 --preset reel --serve /tmp/bundle        # repetir hasta que termine
```

## 2. Motor V3.0
Lo hace un segundo hilo en otra máquina, en su propia rama (`claude/project-thread-b1vo7c`). Su encargo y su estado están en la carpeta del proyecto: `E2A_INNOVATION_LAB/GRAPHICS_ENGINE_V3_WORK/` (`BRIEF_V3.md`, `V3_STATE.md`).
Horario acordado (UTC): V3 congelada 01:15, comparación y muestra 04:30, cifras 05:00. La V2.1 estable no se toca: etiqueta local `gev2-v2.1`, commit `b48dbcb`.

De este hilo son: pista y canasta (`pieces/looks.json`, `EXPERIMENT_LOG_V3_COURT.md`), apoyos de los pies (`motion/plant.py`), y los finales (`EXPERIMENT_LOG_V3_FINISH.md`): bandeja en carrera (`"rise": {}` en la jugada),
caída con gravedad (`motion/flight.py`), brazos después del tiro (`GEV2_SETTLE`), pase interior con apoyo de verdad.

## 3. Reel V002 (la V001 con el motor V3)
Mismas voces, tiempos, cámaras y textos. Cambian los cuerpos de dos jugadas (`template/tactical/plays/v3/`), el aspecto (`--look v3`) y la calidad del dibujo.
```bash
A=/tmp/gev2/anim3; P=template/tactical/plays; mkdir -p $A
python3 tools/gev2/bodies.py $P/v3/gev2-z212-cut.json $P/v3/gev2-z212-inside.json $P/gev2-z212-three.json --out $A --jobs 3                     # unos 2 min y medio
python3 tools/gev2/pieces/upgrade.py master.json v002.json --look v3 --plays $P/v3                                                             # master.json = el montaje de la V001 (01 READY TO PUBLISH/PROYECTO_EDITABLE)
cd template && GEV2_ATHLETES=/none GEV2_ANIM=$A GEV2_SEQ=/none scripts/gev2-bundle.sh /tmp/bundle3
node scripts/gev2-export.mjs /tmp/v002.json /tmp/v002.mp4 --preset reel --px 1.5 --serve /tmp/bundle3                                           # repetir hasta que termine
```

## 4. Después
1. Unir la tercera ronda de la V3, dibujar los mismos fotogramas del reel con las dos versiones y compararlos.
2. `V002_ULTRA` solo si la V3 es claramente mejor: misma historia, mismo montaje.
3. Puntuar V2.1 y V3 con la rúbrica de 100 puntos del encargo (V2.1 = 65), informe en `06 REPORT` y mensaje final con las once respuestas.
