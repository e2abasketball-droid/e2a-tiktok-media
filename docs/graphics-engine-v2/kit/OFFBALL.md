# Reel "acción sin balón": corte por línea de fondo + bloqueo indirecto + curl

Formato hecho para **E2A_OFF_BALL_CURL_V001** (brief del propietario 25 dic 2026, referencia WhatsApp Miami vs Washington,
primeros 6 s). Sirve para cualquier jugada en la que el protagonista es el jugador **sin** balón: un corte, un bloqueo
que le libera y un pase que llega en el momento justo. Motor: gev2 V3 (ver `../ESTANDAR_GRAFICO_VIGENTE.md`).

## Piezas
| Qué | Dónde |
|---|---|
| Escenario (5 c 5, defensa individual, bloqueo `down` legal sobre X3, curl por el hombro del bloqueador) | `tools/gev2/tactics/scenarios/obc/gev2-obc.json` |
| Jugada generada + inteligencia | `template/tactical/plays/gev2-obc.json`, `.intel.json` |
| Montaje de 9 escenas | `tools/gev2/pieces/offball.py` |
| Sonido (toma continua + música licenciada + SFX E2A) | `tools/gev2/pieces/offball_audio.py` |
| Historia (cortes, cámaras, títulos, etiquetas, subtítulos) | `tools/gev2/pieces/stories/off-ball-curl.json` (+ `.words.json`) |
| Guion de voz | `template/tactical/episodes/offballcurl/script.json` |

Reparto (`CAST`, se puede cambiar en la historia con `cast`): `ball` O1 (base), `passer` O4 (ala-pívot), `screener` O5
(pívot), `cutter` O3 (alero), `chaser` X3 (su defensor), `big` X5, `on_passer` X4.

## Escenas
1 hook (cámara héroe que sigue al cortador, cámara lenta y congelado en el hombro del bloqueo; distancia real X3–O3 en el suelo) ·
2 rebobinado elegante · 3 planteamiento desde arriba (etiquetas de rol encadenadas con la voz, pase de entrada, ruta prevista
en discontinua) · 4 bloqueo de cerca (impacto, camino que quería X3 en rojo discontinuo, separación medida) · 5 "And here's the key"
(congelado; recto vs. curl) · 6 ventana de pase (`passWindow` medida, solo mientras existe) · 7 finalización · 8 resumen aéreo
SCREEN → SEPARATION → FINISH escritos en el suelo · 9 cierre limpio con logo.

Reglas que el generador comprueba (`--check`): la canasta entra dentro de su plano, el pase sale con "delivers", ningún
silencio > 2,9 s, líneas de subtítulo ≤ 32 caracteres, tiempos de jugada dentro de la jugada. El lint del exportador
añade: máximo dos gráficos a la vez, repeticiones de jugada con motivo (`again`).

## Comandos
```bash
# la toma única (no regenerar nunca): template/public/offballcurl/take-nathaniel.mp3 -> wav 48 kHz mono
ffmpeg -i template/public/offballcurl/take-nathaniel.mp3 -ac 1 -ar 48000 /tmp/obc/take_raw.wav
python3 tools/gev2/tactics/scenario.py tools/gev2/tactics/scenarios/obc/gev2-obc.json
python3 tools/gev2/tactics/intel.py template/tactical/plays/gev2-obc.json
python3 tools/gev2/bodies.py gev2-obc --out /tmp/obc/anim
python3 tools/gev2/pieces/offball_audio.py tools/gev2/pieces/stories/off-ball-curl.json --voice /tmp/obc/take_raw.wav --anim /tmp/obc/anim --out /tmp/obc/audio
python3 tools/audio/e2a_audio_gate.py --events /tmp/obc/audio/sfx/events.resolved.json --music /tmp/obc/audio/bed.wav --mix /tmp/obc/audio/mix.wav
python3 tools/gev2/pieces/offball.py tools/gev2/pieces/stories/off-ball-curl.json --anim /tmp/obc/anim --out /tmp/obc/edit0.json --srt /tmp/obc/subs.srt
python3 tools/gev2/pieces/upgrade.py /tmp/obc/edit0.json /tmp/obc/edit.json --look v3
GEV2_ANIM=/tmp/obc/anim python3 tools/gev2/pieces/placement.py /tmp/obc/edit.json /tmp/obc/placed.json --report /tmp/obc/placed.report.json
cd template && GEV2_ATHLETES=/none GEV2_ANIM=/tmp/obc/anim GEV2_SEQ=/none bash scripts/gev2-bundle.sh /tmp/obc/bundle
# prueba
node scripts/gev2-export.mjs /tmp/obc/placed.json prev.mp4 --preset reel --profile PREVIEW --serve /tmp/obc/bundle --frames /tmp/obc/prev/fr
# final: plancha sin capas + títulos encima con la mezcla
python3 -c "import json;e=json.load(open('/tmp/obc/placed.json'));e['layers']=[];json.dump(e,open('/tmp/obc/plate.json','w'))"
node scripts/gev2-export.mjs /tmp/obc/plate.json plate.mp4 --preset reel --profile ULTRA --serve /tmp/obc/bundle --frames /tmp/obc/fr_plate --budget 420 --segment 180
bash ../tools/gev2/pieces/overlay.sh /tmp/obc/placed.json /tmp/obc/bundle /tmp/obc/fr_plate MASTER.mp4 /tmp/obc/audio/mix.wav
```

## Lecciones de este reel
- Cámara principal a yaw ≈ 26° (no 0°): la anchura de la pista pasa a profundidad y los diez jugadores salen más grandes.
- Las palabras del suelo del resumen van en el suelo vacío entre la acción y el aro; el encuadre las incluye enteras.
- `offball.py --check` sale sin escribir el montaje: para escribirlo, ejecutar sin `--check`.
- Voz continua: la pausa tras "key." de la toma dura ~0,13 s y no se alarga (regla 8); el peso lo da el congelado de imagen.
