# Reel "poste alto" contra zona 2-3: una recepción, tres lecturas

Formato hecho para el remaster de "How to destroy a 2-3 zone" (orden del propietario, 24 dic 2026). Sirve para cualquier
jugada que meta el balón en el poste alto contra una 2-3 y abra tres respuestas desde la misma recepción.

## Piezas
| Qué | Dónde |
|---|---|
| Jugada común (pases por fuera, flash al poste alto, pase de entrada) | `tools/gev2/tactics/scenarios/base/gev2-z23hp.json` |
| Lecturas (tiro / dump / kick) | `tools/gev2/tactics/scenarios/z23hp/gev2-z23hp-{shoot,dump,kick}.json` |
| Defensa: claves nuevas de `coverage` (solo `zone23`, opcionales) | `tools/gev2/tactics/defense.py` |
| Montaje de 9 escenas | `tools/gev2/pieces/highpost.py` |
| Sonido (voz original sin tocar + música + SFX E2A) | `tools/gev2/pieces/highpost_audio.py` |
| Historia (textos, cortes, cámaras, subtítulos) | `tools/gev2/pieces/stories/zone-23-high-post.json` |
| Capa nueva `mark` (logo pequeño sobre la imagen, sin pantalla oscura) | `template/src/gev2/edit/reel.tsx` |
| Tests | `tools/tests/test_gev2_highpost.py` |

Claves nuevas de `coverage` (si no se escriben, la zona se comporta como siempre):
- `highpost: {step: 'X5', shade: -0.6}`: con el balón (o el pase) en la línea de tiros libres solo sube `step`; los demás
  mantienen los puntos HIGH de la zona en vez de cerrarse al aro. `shade` = metros de lado del punto al que sube.
- `stay: ['X5']`: desde la recepción en la zona, ese defensor no sube y se queda en su sitio (lectura 1).
- `collapse: {'X3': 'O4'}`: desde la recepción, ese defensor deja su zona y se cierra sobre ese atacante (lectura 3).
- `late: {'X1': 0.3}`: segundos de retraso de ese defensor contados desde la recepción.
Antes de la recepción las tres lecturas son la misma jugada (test `test_one_play_until_the_catch`).

## Comandos
```bash
# 1 jugadas + inteligencia + cuerpos
for b in shoot dump kick; do python3 tools/gev2/tactics/scenario.py tools/gev2/tactics/scenarios/z23hp/gev2-z23hp-$b.json; done
python3 tools/gev2/tactics/intel.py template/tactical/plays/gev2-z23hp-{shoot,dump,kick}.json
python3 tools/gev2/bodies.py gev2-z23hp-shoot gev2-z23hp-dump gev2-z23hp-kick --out /tmp/hp/anim --jobs 3
# 2 sonido (la voz es la toma publicada; se regenera con template/tactical/episodes/zone23v6/_voice-zone23v6.py, 0 créditos)
python3 tools/gev2/pieces/highpost_audio.py tools/gev2/pieces/stories/zone-23-high-post.json --voice template/public/zone23v6/voice-A.wav --anim /tmp/hp/anim --out /tmp/hp/audio
python3 tools/audio/e2a_audio_gate.py --events /tmp/hp/audio/sfx/events.resolved.json --music /tmp/hp/audio/bed.wav --mix /tmp/hp/audio/mix.wav
# 3 montaje (añade --clean para la versión sin gráficos) + look V3
python3 tools/gev2/pieces/highpost.py tools/gev2/pieces/stories/zone-23-high-post.json --anim /tmp/hp/anim --mix /tmp/hp/audio/mix.wav --out /tmp/hp/edit0.json --srt /tmp/hp/subs.srt
python3 tools/gev2/pieces/upgrade.py /tmp/hp/edit0.json /tmp/hp/edit.json --look v3
# 4 bundle y película
cd template && GEV2_ATHLETES=/none GEV2_ANIM=/tmp/hp/anim GEV2_SEQ=/none bash scripts/gev2-bundle.sh /tmp/hp/bundle
node scripts/gev2-export.mjs /tmp/hp/edit.json out.mp4 --preset reel --profile ULTRA --serve /tmp/hp/bundle --frames /tmp/hp/fr --budget 420 --segment 180
```
Hoja rápida antes del render largo: el mismo export con `--profile PREVIEW --step 15` (1 min).

## Lo aprendido
- `Branch.feed` de reads.py toma el PRIMER pase; con pases por fuera antes de la lectura hay que usar el último (highpost.py lo hace).
- Los cuerpos dibujados se anticipan hasta 0,3 m antes de la recepción: la comprobación de "misma jugada" usa 0,45 m, como reads.py.
- Un remate cuyo balón entra después del final del plano no se ve: `--check` lo avisa.
