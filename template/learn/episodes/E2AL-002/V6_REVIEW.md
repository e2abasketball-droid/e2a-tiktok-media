# E2AL-002 · The 2-3 Zone Defense · V6 (auditoría de palabras cortadas, 16-12-2026)

Base: V5 (máster sha `62137df6…`, e2a-learn-masters `claude/project-thread-gd0mz7` 3afa7dd). Misma toma de voz, **0 créditos**.
La imagen no cambia: el flujo de vídeo del V6 es idéntico byte a byte al del V5 (md5 `b3d57384…`), solo se rehace el audio.

## Qué se arregla

La auditoría del 16 dic (`E2A_LEARN/AUDITORIA_AUDIO_PALABRAS_CORTADAS/`) encontró 2 inicios de palabra recortados en 002.
`learn/tools/splice_edge_audit.py` (el mismo control del 004 V6) encontró un tercero con la misma causa.

| Tiempo | Frase | Qué pasaba | Arreglo |
|---|---|---|---|
| 3:54,3 | "Chapter six. Defensive rebounding." | la "Ch" empezaba recortada | se recuperan 85 ms del arranque desde la toma original |
| 5:02,2 | "Losing the baseline cutter." | la "L" empezaba recortada | se recuperan 185 ms |
| 5:18,9 | "A slow weak side." (nuevo, no estaba en el informe) | la "A" empezaba recortada | se recuperan 185 ms |

Causa: `v3_splice.py` (11 dic) cortó la toma original con los tiempos de alineación de ElevenLabs, que llegan 0,2–0,3 s tarde;
el trozo original que va después de una frase re-grabada empezaba ya dentro de la primera palabra.

Arreglo (`learn/tools/splice_edge_fix.py`, de la rama del 004 V6 `cwbw97`): el trozo que faltaba se copia de la toma original
(coincidencia exacta de muestras, error −120 dB) y se coloca justo antes, dentro del silencio que ya había. Cada arranque
recuperado empieza en silencio real de la toma (−88 dB en los 60 ms anteriores), así que no entra nada de la frase anterior.
El resto de la frase no se mueve: misma duración (403,2 s, 12.096 fotogramas), mismos tiempos de palabra y de plano.

## Comprobaciones

- `splice_edge_audit.py` sobre la voz final: **0 restos, 0 inicios recortados** (antes: 3 inicios recortados, 0 restos).
- `detect.py` del informe (restos en la mezcla): 0 en V5 y 0 en V6.
- `verify.py` del informe contra la toma: en 5:02,2 y 5:18,9 la toma está en silencio justo antes del nuevo arranque
  (−84 y −81 dB): la palabra ya empieza entera. Ninguna marca nueva respecto al V5.
- Diferencia entre la mezcla del V5 y la del V6: solo en esas 3 ventanas. Fuera de ellas, la diferencia está a −70 dB
  (ruido de codificación). Misma música (`music.mp3` del commit, sin regenerar).
- Mezcla: −14,7 LUFS integrados, true peak −1,1 dBTP. Audio del máster idéntico al `mix.final.m4a` del commit (md5 decodificado).

## Arreglo de raíz

`_audio.sh` del 002 ahora pasa siempre `splice_edge_fix` y la puerta `splice_edge_audit` (sale con error si queda un resto)
antes de mezclar, igual que el 004 V6. `v3_splice.py` trae `--measured-gaps` para empalmes nuevos.
`E2AL_KEEP_MUSIC=1` mantiene la música del commit: el generador ya no la reproduce idéntica bit a bit (deriva de ~−33 dB).

## Máster V6

- `E2AL-002_The-2-3-Zone-Defense_16x9_1080p_master_V6.mp4` (sustituye al V5, que sale en este PR).
- sha256 `849a679354b88e04e62bef1e128be68b9a9c1baf1ca2e8191ec1775ac64d7279`, 1920×1080, 30 fps, 12.096 fotogramas (403,2 s).
- Sin `-shortest`. Sin publicar.
