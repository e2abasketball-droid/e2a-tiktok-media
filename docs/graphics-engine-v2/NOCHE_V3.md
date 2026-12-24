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
GEV2_ANIM=$A python3 tools/gev2/pieces/reads_audio.py $S --plays $P/v3 --voice voice-A.flac --out /tmp/audio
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
Misma voz, mismos textos, tiempos y montaje. Cambian los cuerpos, dos jugadas (`template/tactical/plays/v3/`, bandejas en carrera), la cámara del primer plano (el balón se ve desde la primera imagen), el aspecto (`--look v3`) y la calidad del
dibujo. La historia es una variante de cinco líneas: `tools/gev2/pieces/stories/zone-212-two-screens-v2.json`; con ella sale el mismo montaje (comprobado: las cámaras difieren como mucho en 1 cm). Tres diferencias con
la película entregada: el arranque, el segundo plano, el plano táctico largo y la tarjeta final no llevan los banquillos nuevos (`"people": 1`); y los planos bajos (la promesa, los tres finales, el
resumen y la tarjeta) se dibujaron con el reflejo de los focos también sobre la pintura. El aspecto `v3` de ahora lo deja solo en la madera y solo con la cámara baja (`banks.paint` y `banks.high` a 0, `EXPERIMENT_LOG_V3_COURT.md`, C27 a C30);
y la tela oscura mate (`body.matte`, `EXPERIMENT_LOG_V3_CLOSE.md`, CB-13) solo está desde el segundo 16,1, el primer final. Lo mismo con una sola orden, que sigue donde estaba si se corta:
`python3 tools/gev2/pieces/make_reel.py tools/gev2/pieces/stories/zone-212-two-screens-v2.json --voice voice-A.flac --plays template/tactical/plays/v3 --out /tmp/reel --profile ULTRA`. Por pasos:
```bash
A=/tmp/gev2/anim3; P=template/tactical/plays; S=tools/gev2/pieces/stories/zone-212-two-screens-v2.json; mkdir -p $A
GEV2_ARMSWING=1 python3 tools/gev2/bodies.py $P/v3/gev2-z212-cut.json $P/v3/gev2-z212-inside.json $P/gev2-z212-three.json --out $A --jobs 3        # unos 2 min y medio
GEV2_ANIM=$A python3 tools/gev2/pieces/reads_audio.py $S --plays $P/v3 --voice voice-A.flac --out /tmp/audio
GEV2_ANIM=$A python3 tools/gev2/pieces/reads.py $S --plays $P/v3 --mix /tmp/audio/mix.wav --out /tmp/story.json --srt /tmp/v002.srt
python3 tools/gev2/pieces/upgrade.py /tmp/story.json /tmp/v002.json --look v3
cd template && GEV2_ATHLETES=/none GEV2_ANIM=$A GEV2_SEQ=/none scripts/gev2-bundle.sh /tmp/bundle3
node scripts/gev2-export.mjs /tmp/v002.json /tmp/v002.mp4 --profile ULTRA --serve /tmp/bundle3        # unos 95 min sin tarjeta gráfica; repetir hasta que termine
cd .. && GEV2_ANIM=$A python3 tools/gev2/qc/run.py --final --spec /tmp/v002.json --video /tmp/v002.mp4 --out /tmp/v002_qc
```
Con `--profile PRODUCTION` tarda unos 35 minutos y con `--profile PREVIEW` unos 10. Los planos nombrados en `tiers` se dibujan siempre con más imágenes intermedias (bandejas, tiro y manos rápidas), también con otro perfil: para una
prueba rápida, quitar esa línea de la historia.

## 4. Versión trial (sin publicar)
Misma toma de voz (gancho B, grabado con ella el 4 de diciembre), jugadas en espejo, equipaciones cambiadas, otro arranque, otras cámaras y otra música (`cine-09`). Historia: `tools/gev2/pieces/stories/zone-212-two-screens-trial.json`;
órdenes exactas en `kit/LECTURAS.md`, "La versión trial". Voz: `voice-B.flac`, en la misma carpeta privada que `voice-A.flac`.

## 5. Estado a las 02:55 UTC del 24 de diciembre
- V001 publicada por orden del propietario a las 01:06 UTC (Instagram y TikTok). La V002 y la trial **no** se publican sin una orden nueva.
- V002: dibujándose con el perfil ULTRA; termina hacia las 03:40 UTC. Tras la revisión a ciegas se repitieron los planos vistos desde arriba (niebla sobre la pintura azul) y, desde las 02:49, los finales con la tela oscura mate.
  Montaje `/tmp/gev2/v3/reel/v002d.json`, paquete `/tmp/gev2/bundle/v002e`, fotogramas en `/tmp/gev2/v3/out/`; si se corta, la misma orden (con `--keep`) sigue donde estaba. Entrega: `E2A_OVERNIGHT_GRAPHICS_DEVELOPMENT/05 FINAL RE-RENDER/`.
- Trial: montada y con el sonido hecho; se dibuja después de la V002 con el perfil ULTRA (unos 75 minutos; con PRODUCTION, 35). Montaje `/tmp/gev2/v3/trial/trial_d.json`, paquete `/tmp/gev2/bundle/trm`.
- Comparación a ciegas (tres revisores automáticos, diez parejas de fotogramas): 27 de 30 respuestas para la V3.
- Comparación V2.1 y V3, muestra y láminas: el otro hilo (carpetas `02`, `03` y `04`).
- Banquillos y primeras filas nuevos (`Arena.tsx`, `"arena": {"people": 1}`, `EXPERIMENT_LOG_V3_PEOPLE.md`), incluidos en el aspecto `v3`.

## 6. Después
1. Pasar `qc/run.py --final` a la V002 y a la trial, abrir fotogramas de las películas terminadas y entregarlas con su `LEEME`.
2. Puntuar V2.1 y V3 con la rúbrica de 100 puntos del encargo (V2.1 = 65), informe en `06 REPORT` y mensaje final con las once respuestas.
