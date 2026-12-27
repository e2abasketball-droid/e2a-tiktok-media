# Reel "el bloqueador se convierte en la amenaza": Horns, bloqueo indirecto, doble corte

Formato hecho para **E2A_LITHUANIA_HORNS_DOUBLE_CUT_V001** (brief del propietario 26 dic 2026, "The art of creating an
advantage"; referencia WhatsApp Lituania vs EE. UU., 9 s, imagen real + diagrama). Sirve para cualquier jugada en la que
**el primer corte es el señuelo y el segundo, el del bloqueador, es el que puntúa**: bloqueo indirecto (back screen, down
screen, flex) seguido de un corte o una continuación del bloqueador hacia el aro y un pase del jugador que tiene el balón.
Motor: gev2 V3 (ver `../ESTANDAR_GRAFICO_VIGENTE.md`, regla 14 de `CLAUDE.md`).

## Piezas
| Qué | Dónde |
|---|---|
| Escenario (Horns: O1 arriba, O4 codo derecho, O5 codo izquierdo, tiradores abiertos; individual; back screen legal de O4 sobre X1; O1 corta al aro y despeja; O4 corta; pase por encima de O5) | `tools/gev2/tactics/scenarios/ltu/gev2-ltu.json` |
| Jugada generada + inteligencia | `template/tactical/plays/gev2-ltu.json`, `.intel.json` |
| Defensa: opción nueva `coverage.show` (el defensor del bloqueador da un paso al primer cortador y luego vuelve) | `tools/gev2/tactics/defense.py` (`show_cut`), solo si el escenario la pide |
| Montaje de 14 bloques / 13 planos | `tools/gev2/pieces/screenthreat.py` (subclase de `offball.Reel`) |
| Sonido (toma continua recortada + música + 9 SFX E2A) | `tools/gev2/pieces/screenthreat_audio.py` |
| Historia (cortes, relojes de jugada, cámaras, títulos, etiquetas, subtítulos, palabras de suelo) | `tools/gev2/pieces/stories/ltu-double-cut.json` (+ `.words.json`) |
| Guion de voz (incluye hooks alternativos A y B dentro de la misma toma) | `template/tactical/episodes/ltudoublecut/script.json` |
| Toma única de Nathaniel (no regenerar nunca) | `template/public/ltudoublecut/take-nathaniel.mp3` |

Reparto (`CAST`): `ball`/`cutter` O1, `passer` O5, `screener` O4, `chaser` X1, `helper` X4, `on_passer` X5.

## Escenas (bloques de `ORDER`)
hook (cámara de cine: primer corte, congelado, "SECOND THREAT" al revelar el segundo) · rewind · setup (Horns desde arriba,
etiquetas POINT GUARD → BIG MAN → SCREENER encadenadas con la voz) · pass · screen (de cerca, impacto del bloqueo) ·
react (cámara lenta: X1 se queda en el bloqueo, X4 da el paso al cortador) · freeze · reveal (EFECTO 05: el bloqueador
aparece como amenaza) · replay (táctica desde arriba, 1–2 s) · window (ventana de pase medida, solo mientras existe) ·
payoff (finalización; se corta en la salida del balón porque la canasta no está confirmada en la referencia) · recap
(SCREEN / CUT / FINISH en el suelo) · end · last (logo).

La historia mide cada plano con la tabla `clock` (segundo de montaje → segundo de jugada; `"end"` = fin del plano; se
admiten marcas como `"feed.catch"`). Los títulos van por palabra de la voz (`title_at`).

## Reglas que comprueba el generador
- La finalización se corta antes de `make - 0.05` y contiene la salida del balón.
- El balón sale del pasador en "window." (sincronía voz–imagen).
- Ningún silencio > 2,9 s; líneas de subtítulo ≤ 32 caracteres.
- Lint del exportador: máximo dos gráficos a la vez; toda repetición de jugada lleva motivo (`again`); rampas de calma 0,5 s.
- Datos en pantalla solo medidos (`facts()`): separación cortador–X1 en el contacto, X4–O4 en el pase y en la recepción,
  distancia de la recepción al aro. No hay porcentajes ni "superioridad numérica": la ventaja es espacial y temporal.

## Comandos
```bash
ffmpeg -i template/public/ltudoublecut/take-nathaniel.mp3 -ac 1 -ar 48000 /tmp/ltu/voice/take_raw.wav
python3 tools/gev2/tactics/scenario.py tools/gev2/tactics/scenarios/ltu/gev2-ltu.json
python3 tools/gev2/tactics/intel.py template/tactical/plays/gev2-ltu.json
python3 tools/gev2/bodies.py gev2-ltu --out /tmp/ltu/anim            # necesita scipy
python3 tools/gev2/pieces/screenthreat_audio.py tools/gev2/pieces/stories/ltu-double-cut.json --voice /tmp/ltu/voice/take_raw.wav --anim /tmp/ltu/anim --out /tmp/ltu/audio17 --under 17
python3 tools/audio/e2a_audio_gate.py --events /tmp/ltu/audio17/sfx/events.resolved.json --music /tmp/ltu/audio17/bed.wav --mix /tmp/ltu/audio17/mix.wav
python3 tools/gev2/pieces/screenthreat.py tools/gev2/pieces/stories/ltu-double-cut.json --anim /tmp/ltu/anim --out /tmp/ltu/edit0.json --srt /tmp/ltu/subs.srt --mix /tmp/ltu/audio17/mix.wav
python3 tools/gev2/pieces/upgrade.py /tmp/ltu/edit0.json /tmp/ltu/edit.json --look v3
GEV2_ANIM=/tmp/ltu/anim python3 tools/gev2/pieces/placement.py /tmp/ltu/edit.json /tmp/ltu/placed.json --report /tmp/ltu/placed.report.json
cd template && GEV2_ATHLETES=/none GEV2_ANIM=/tmp/ltu/anim GEV2_SEQ=/none bash scripts/gev2-bundle.sh /tmp/ltu/bundle
node scripts/gev2-export.mjs /tmp/ltu/placed.json /tmp/ltu/lint.mp4 --preset reel --lint
# prueba
node scripts/gev2-export.mjs /tmp/ltu/placed.json prev.mp4 --preset reel --profile PREVIEW --serve /tmp/ltu/bundle --frames /tmp/ltu/prev --step 30
# final: plancha sin capas (ULTRA, en tramos de primer plano: retoma los fotogramas hechos) + títulos encima con la mezcla
python3 -c "import json;e=json.load(open('/tmp/ltu/placed.json'));e['layers']=[];json.dump(e,open('/tmp/ltu/plate.json','w'))"
node scripts/gev2-export.mjs /tmp/ltu/plate.json plate.mp4 --preset master --profile ULTRA --serve /tmp/ltu/bundle --frames /tmp/ltu/fr_plate --budget 500 --segment 40
bash ../tools/gev2/pieces/overlay.sh /tmp/ltu/placed.json /tmp/ltu/bundle /tmp/ltu/fr_plate MASTER.mp4 /tmp/ltu/audio17/mix.wav
```

## Equipaciones
La historia admite un kit completo o un kit base con claves cambiadas (`kitOf` en `template/src/gev2/kits.ts`). Aquí:
ataque verde/amarillo inspirado en Lituania (genérico, sin escudos ni marcas de federación) contra blanco (defensa), como
pedía el brief. A tamaño de móvil el verde separa mejor que el blanco/azul marino de los reels anteriores.

## Lecciones de este reel
- Un back screen legal necesita un `spot` fijo: si el punto del bloqueo sigue al defensor, el bloqueo llega tarde (ilegal).
- El defensor del bloqueador no reaccionaba al primer corte: hacía falta la opción `show` (sin ella la defensa no cambia).
- Un pase picado atravesaba el antebrazo de X5: pase por encima (`overhead`, arco 2,5) = 0 errores de balón.
- Si la referencia no confirma la canasta, el plano final se corta en la salida del balón (no se inventa el resultado).
- Hooks: se comparan solo los primeros 5 s (misma imagen, segmentos de la misma toma) antes de renderizar nada completo.
- La plancha final va con `--preset reel --profile ULTRA` (JPEG 1620x2880 que `overlay.sh` reduce a 1080x1920). Con `--preset master`
  salen PNG de 7 MB, mucho más lentos, y `overlay.sh` no los lee.
- El juez final (`tools/gev2/qc/run.py --final`) cuenta los títulos como gráfico: con anillo + ventana de pase + estela + título salían 4.
  Se quitó el anillo donde la ruta o la ventana ya nombran al jugador y los títulos terminan en la palabra clave. La palabra de suelo
  FINISH va en la recepción (`feed.catch`) y el reloj del resumen se frena al final para que se lea (0,9 s mínimo).

## V002 (26 Dec 2026): continuous timeline
`tools/gev2/pieces/screenthreat2.py` (+ `screenthreat2_audio.py`, story `stories/ltu-double-cut-v002.json`): hook, marked rewind, then the play runs once without going back
(setup, pass, screen, help, freeze, dive, window, payoff with the make), marked rewind, recap SCREEN / HELP / CUT. Opt-in floor painters: `helpPath` (help defender's way,
dashed soft red = reaction, not error), `spaceReveal` (gold zone at the spot the helper left; radius = his distance minus r0, never over another defender), `ghostSpot`
(footprint where a player stood). Measure a screen action before and after with `tools/gev2/tactics/screen_measure.py PLAY [PLAY2]`.
Gotcha: `Branch.at` returns coach metres; floor painters take engine metres (x = -x).

## V003 (26-27 Dec 2026): tactical accuracy, defensive reactions, two reads animated
Plays `gev2-ltu3-a` (help stays -> pass to the screener) and `gev2-ltu3-b` (help switches -> pass to the first cutter), from `scenarios/base/gev2-ltu3.json` +
`scenarios/ltu3/`. Identical up to the decision (3.39 s, 0.000 m difference). New opt-in coverage `chase` in `tactics/defense.py` (a defender follows a named
attacker `behind` metres on the rim side or the far side, optional `lead`, `side`, `floor`, `vmax`, `brake`; a list of legs switches by `from`; a chaser that is
behind never backs away from the rim). Defaults unchanged. Two-read check: `python3 tools/gev2/tactics/tworead_check.py A B --decision T --json out` (12 points
+ point 0 "same play until the decision"; V003 13/13 OK: screen still 0.60 s, X1 always behind the screener, smallest lead 0.58 m, cutters 2.6-3.0 m apart).
Edit `pieces/screenthreat3.py` (+ `screenthreat3_audio.py`, story `stories/ltu-double-cut-v003.json`): one camera (DEC) for the decision and both reads, so the
reads are compared in the same frame; marked rewind to the decision instant between A and B. Lessons: a path point behind the screener's shoulder makes the cutter
go back and forth; waypoint speeds are caps only; a "had to wait" note turns a scenario into CHECK.
