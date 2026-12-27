# Formato «Defensive Transition» (gev2 V3) — `tools/gev2/pieces/transition.py`

Primer reel: **E2A_DEFENSIVE_TRANSITION_V001** (26 dic 2026, brief del propietario «Defensive Transition & Full Court Press
Break», vídeo 1). Rama `claude/project-thread-v8sq17` (desde la línea V3 `wuofc6`). 111,1 s, 18 planos, 9:16.

## Qué enseña y cómo
Varias jugadas a toda pista en un solo montaje (`Reel` con varias `Play`), en este orden:
gancho (el 2 mira su tiro) → error cenital → **primera persona** → «get back first» → **rebobinado** a antes del tiro →
regla 1 PROTECT THE RIM (aro abierto contra aro protegido) → regla 2 STOP THE BALL → regla 3 RECOVER THROUGH THE MIDDLE →
**3 contra 2**: en línea (error) y en tándem arriba/abajo → falta disruptiva (FIBA 2026 art. 37) → repetición bien hecha →
resumen de las 3 reglas + CTA → cierre E2A.

## Jugadas (`template/tactical/episodes/deftransition/plays.py` → `template/tactical/plays/dt-*.json`)
Reutilizan el kit de transición validado de E2AL-038 (`template/learn/lib/transition.py` + `manpress.py`). El motor solo tira
al aro de y=0, así que el gancho y la repetición se escriben en espejo (x→−x, y→28−y) con el tiro delante.
| Jugada | Qué pasa |
|---|---|
| `dt-watch` | El 2 se queda mirando su tiro 1,8 s; nadie para el balón a tiempo, pase adelantado, aro abierto. |
| `dt-good` | La misma jugada, el 2 reacciona en 0,2 s; X3 para el balón, X5 protege el aro, el resto vuelve por dentro. |
| `dt-flat` | 3 contra 2 con los dos defensores en línea: el ataque los parte (se mide el hueco). |
| `dt-tandem` | 3 contra 2 en tándem: arriba al balón, abajo al aro; en el pase al ala, abajo sale y arriba cae dentro. |
| `dt-foul` | Defensor batido agarra al corredor sin jugar el balón (falta disruptiva). |

## Capas nuevas (`template/src/gev2/edit/transition.tsx`, registradas en `LAYERS`)
Todas leen las posiciones reales de la animación (no hay números escritos a mano). Caja de esquina de 460 px bajo la banda del
título; `placement.py` las protege (`fixed_boxes`) y `lint.ts` las cuenta como gráfico (zona `free`, `ruleCard` = `top`).
| Capa | Parámetros | Uso |
|---|---|---|
| `reactionClock` | `from`, `stop`, `label`, `tone` (`error` rojo / `good` verde) | Cronómetro de reacción: corre desde la pérdida y se congela en la reacción medida. |
| `backCount` | `team`, `dir`, `ref` (`runner`/`ball`), `margin`, `need`, `label` | Cuenta en vivo cuántos defensores están entre el atacante (o el balón) y el aro. Rojo si no llega a `need`. |
| `numbers` | `att`, `def`, `dir`, `behind`, `label` | Detector de superioridad: «3 v 2» con los jugadores que de verdad están por delante del balón. |
| `gap` | `a`, `b`, `label`, `tone` | Distancia medida entre dos jugadores, con línea en el suelo y metros en vivo. |
| `ruleCard` | `title`, `lines`, `source`, `tone` | Tarjeta de regla con fuente (p. ej. FIBA 2026 art. 37.1.1 / 37.2.2). |

Además: **cámara en primera persona** (`pov()` en la pieza: articulación de la cabeza suavizada, 0,16 m delante, fov 78, giro
final apuntando al atacante), **rebobinado** (plano repetido marcado con `again`), anillos `playerRing` con `color` verde para
lo correcto, `callout` BALL / RIM / ROTATE y `superiority` del motor.

## Datos medidos en V001 (`facts()` de la pieza; no se inventa ninguno)
Reacción del 2: 1,8 s (error) / 0,2 s (bien). Ventaja del atacante sobre el 2: 2,7 m al reaccionar, 3,61 m en la recepción.
Versión buena: el 2 llega 3,92 m por delante. Defensores entre corredor y aro en la recepción: 0 (error) / 1 (bien).
X3 delante del balón a 1,82 m. Hueco entre los dos defensores en línea (3v2): 2,55 m.

## Cómo se ejecuta (cadena completa)
```bash
pip install scipy                                          # bodies.py (se pierde al reiniciar el contenedor)
python3 template/tactical/episodes/deftransition/plays.py   # dt-*.json
python3 tools/gev2/bodies.py dt-watch --out /tmp/dt/anim    # una vez por jugada
ffmpeg -i template/public/deftransition/take-nathaniel.mp3 -ac 1 -ar 48000 /tmp/dt/voice/take_raw.wav
# música más larga que la pista (111 s): bucle de 16 compases de cine-06 con fundidos de 30 ms -> /tmp/dt/cine06_loop.wav
python3 tools/gev2/pieces/transition_audio.py tools/gev2/pieces/stories/defensive-transition.json --voice /tmp/dt/voice/take_raw.wav \
  --anim /tmp/dt/anim --out /tmp/dt/audio --under 17 --cut 109.15 --track /tmp/dt/cine06_loop.wav
python3 tools/audio/e2a_audio_gate.py --events /tmp/dt/audio/sfx/events.resolved.json --music /tmp/dt/audio/bed.wav --mix /tmp/dt/audio/mix.wav
python3 tools/gev2/pieces/transition.py tools/gev2/pieces/stories/defensive-transition.json --anim /tmp/dt/anim --out /tmp/dt/edit0.json --srt /tmp/dt/subs.srt
python3 tools/gev2/pieces/upgrade.py /tmp/dt/edit0.json /tmp/dt/edit.json --look v3
GEV2_ANIM=/tmp/dt/anim python3 tools/gev2/pieces/placement.py /tmp/dt/edit.json /tmp/dt/placed.json --report /tmp/dt/placed.report.json
cd template && GEV2_ATHLETES=/none GEV2_ANIM=/tmp/dt/anim GEV2_SEQ=/none bash scripts/gev2-bundle.sh /tmp/dt/bundle
node scripts/gev2-export.mjs /tmp/dt/placed.json /tmp/dt/lint.mp4 --preset reel --lint
python3 -c "import json;e=json.load(open('/tmp/dt/placed.json'));e['layers']=[];json.dump(e,open('/tmp/dt/plate.json','w'))"
node scripts/gev2-export.mjs /tmp/dt/plate.json /tmp/dt/plate.mp4 --preset reel --profile ULTRA --serve /tmp/dt/bundle --frames /tmp/dt/fr_plate --budget 500 --segment 40
bash ../tools/gev2/pieces/overlay.sh /tmp/dt/placed.json /tmp/dt/bundle /tmp/dt/fr_plate MASTER.mp4 /tmp/dt/audio/mix.wav
```
El máster limpio (sin subtítulos) usa el mismo `placed.json` sin la capa `subtitles` sobre la misma plancha.

## Lecciones
- `tactical-music-bed.py` falla («argmax of an empty sequence») si la pista es más corta que el vídeo: hacer antes un bucle por compases.
- `w0` (palabra de inicio de un plano) debe buscar desde el inicio del tiro, o encuentra la primera aparición en toda la toma.
- Pase adelantado: `fl=0.95` (13 m/s). Con 0,72 el pase va a 17 m/s y no pasa el control de velocidad.
- Cámara de la falta: fija (yaw 104, pitch 58, sin aros); con la cámara de seguimiento acababa en la grada.
- Contadores: etiquetas cortas (REACTION #2, DEFENDERS BACK, NUMBERS, YOU REACT) en cajas de 460 px; si no, se truncan.
- `numbers` solo en su plano: durante la penetración caía a «1 v 0».
- `guard.py closeout_path`: si la búsqueda queda vacía devuelve la posición actual (antes el motor se caía).
- Errores de balón aceptados del motor (1 fotograma, fuera de primer plano): recepción del pase de salida 10 cm dentro del tronco
  de O1; recepción del pase adelantado 6 cm dentro de O2; ápice de la bandeja 3,09 m (el montaje corta en el despegue).
- Plancha ULTRA ≈ 4,7 s por fotograma (3.334 fotogramas ≈ 4,3 h). El proceso hijo sigue tras el `timeout` del padre y retoma.
- Planos altos a toda pista: el marcador colgado del centro tapaba al 2 y, con la cámara detrás de una pancarta del techo, sus letras
  salían al revés. Opciones nuevas por plano (opt-in, `World.ts`/`Arena.tsx`): `cube: false`, `banners: false`; `transition.py`
  (`cube_off`) las pone por geometría. Revisar siempre la hoja PREVIEW buscando el cubo: en PREVIEW también se ve.
- Juez final: el anillo rojo necesita `why`; máximo 2 gráficos contando títulos (se apagó la ruta de O2 antes del título del gancho,
  el anillo de O2 en «open rim», el callout SAFETY y se alternan RIM/BALL); `chips` lleva placa (regla de la casa): el resumen va como
  título de 3 líneas. Falsos positivos conocidos a toda pista: «out of the court» (líneas de media pista) y «possession» tras el rebote.
- `overlay.sh` puede dar JOIN FAILED en el logo final (38 dB, misma imagen, decodificación del PNG al empezar un tramo): borrar ese
  `joinf*.png` y volver a ejecutar.
