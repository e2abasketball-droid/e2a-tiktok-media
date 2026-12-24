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
la película entregada, porque el aspecto `v3` siguió mejorando mientras se dibujaba: el arranque, el segundo plano y el plano táctico largo no llevan los banquillos nuevos (`"people": 1`; en esos planos no se ven); la promesa, los dos
primeros finales y el resumen conservan el reflejo de los focos también sobre la pintura (con la cámara tan baja no hace manchas; el aspecto de ahora lo deja solo en la madera, `banks.paint` y `banks.high` a 0, `EXPERIMENT_LOG_V3_COURT.md`,
C27 a C30); y el plano táctico largo no lleva la tela oscura mate (`body.matte`, `EXPERIMENT_LOG_V3_CLOSE.md`, CB-13). Lo mismo con una sola orden, que sigue donde estaba si se corta:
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

## 5. Estado al final de la noche
- V001 publicada por orden del propietario a las 01:06 UTC (Instagram y TikTok). La V002 y la trial **no** se publican sin una orden nueva.
- V002: terminada en ULTRA y comprobada a las 04:24 UTC (1.122 fotogramas, 37,4 s, −14,0 LUFS, pico −2,1 dB; control final sin fallos de imagen, parpadeo, sonido, balón ni baloncesto; dos defectos de cámara que ya tenía la V001). Entrega: `E2A_OVERNIGHT_GRAPHICS_DEVELOPMENT/05 FINAL RE-RENDER/`; el montaje exacto está en su `PROYECTO_EDITABLE/`.
- Trial: terminada en ULTRA con `make_reel.py` (72 minutos de dibujo) y comprobada a las 05:48 UTC (1.056 fotogramas, 35,2 s, −14,0 LUFS, pico −2,1 dB; sin fallos de imagen, parpadeo, sonido, balón ni baloncesto; tres avisos de cámara en su LEEME). Entrega: `05 FINAL RE-RENDER/VERSION_TRIAL/`. La primera versión duraba 36,2 s y acababa con 1,1 s sin sonido: se ha cortado la tarjeta, sin volver a comprimir la imagen.
- Comparación a ciegas (tres revisores automáticos, diez parejas de fotogramas): 27 de 30 respuestas para la V3. Sus dos quejas contra la V3 (niebla de los focos sobre la pintura y pantalón azul con brillo de látex) se corrigieron después.
- Rúbrica del encargo: V2.1 63,75 y V3.0 71,25 sobre 100 (media de dos valoraciones internas). La V3.0 queda como **candidata**; la estable sigue siendo la V2.1 (`gev2-v2.1`, `b48dbcb`) hasta que el propietario la vea en movimiento.
- Comparación V2.1 y V3, muestra y láminas: el otro hilo (carpetas `02`, `03` y `04`). Informe: carpeta `06 REPORT`.

## 6. Después
1. Que el propietario y un entrenador vean la V002, la trial y la muestra en el móvil: nadie ha juzgado todavía el movimiento.
2. Defensor superado: paso de recuperación, frenada y cierre al tirador. Es lo que más separa el resultado de un partido real.
3. Agarre del balón, hombro con el brazo arriba y rodilla muy flexionada.
4. Probar el motor en un ordenador con tarjeta gráfica (`NEXT_ACTIONS.md`, punto 6).

## 7. E2A Learn con el aspecto V3 (sin decidir: lo elige el propietario)
Los 30 vídeos "Rehacer Learn" se dibujan con el puente de `claude/project-thread-76rupw`, que lleva la V3 congelada a las 00:30 UTC: tienen los cuerpos V3 (pies, manos, caras), pero no el aspecto `v3`, que es opcional (parquet por
placas, canasta profesional, banquillos con chaqueta, pliegues y tela oscura mate). No es un fallo. Probado el 24 de diciembre a las 04:43 UTC con dos planos del Learn 001: funciona, el cambio es discreto en esas cámaras (se nota sobre todo
la madera) y los dos fotogramas de la prueba tardaron un 8 % más. Lámina: `E2A_OVERNIGHT_GRAPHICS_DEVELOPMENT/04 EXPERIMENTS/E2A_LEARN_ASPECTO_V3.jpg`. Si el propietario lo quiere, hay que volver a dibujar la serie entera, para no mezclar dos pistas.
En la rama de cada vídeo, sin volver a calcular los cuerpos ni tocar baloncesto, tiempos o sonido:
```bash
git fetch origin claude/project-thread-ea4muq && git merge 35b898a        # un conflicto en template/src/gev2/Arena.tsx: se dejan las dos claves, farBasket y people
python3 tools/gev2/pieces/upgrade.py <salida>/edit.json <salida>/edit.json --look v3
rm -rf <salida>/bundle && bash <salida>/run.sh        # borrar también los fotogramas ya dibujados, si los hay
```
No sirve el aspecto `v3` del commit del puente: es anterior y deja la niebla de los focos sobre la pintura azul vista desde arriba.
