# E2AL-002 · The 2-3 Zone Defense · V5 (revisión del propietario 14-12-2026)

Base: V4 (máster sha `0e056d1c…`, fusionado en e2a-learn-masters PR #66). Misma toma de voz, 0 créditos. La imagen no cambia:
el flujo de vídeo del V5 es idéntico byte a byte al del V4 (md5 `b3d57384…`), solo se re-mezcla y re-muxea el audio.

| Tiempo | Nota del propietario | Causa | Corrección |
|---|---|---|---|
| 03:35,3 | inicio de "See" antes de "See the ball" | `v3_splice.py` cortó la línea original 25 en el hueco medido hasta la línea 26 original, y ese hueco ya contenía la "S" de la línea 26 de la toma original (que se sustituyó por la toma de parche) | 0,19 s de la toma silenciados (fundido de 10 ms), longitud igual |
| 04:04,6 | (encontrada en el escaneo) "F" de "Find a body" | igual, antes de la línea 29 (parche) | igual |
| 04:36,4 | "Tw" de "Two defenders on the same player" | igual, antes de la línea 33 (parche) | igual |
| 05:08,3 | "F" de "Flying at a shooter" | igual, antes de la línea 36 (parche) | igual |

Escaneo de todo el audio (`voice.wav`, islas de voz < 0,4 s rodeadas de silencio, con silencio digital de empalme detrás):
4 encontradas antes del arreglo, 0 después. La única isla restante (00:40,9, "is an") es habla real.

Como la toma conserva su longitud, las pausas del ajuste de voz no cambian: los inicios de las 840 palabras son idénticos y solo
se acorta el final de las 4 palabras anteriores a cada resto. Props: rótulos, planos y jugadas idénticos (solo `words`, que
E2ALearn no dibuja).

Mezcla nueva: misma música, mismos parámetros (`voice-dynamics --preserve`, −14 LUFS, limitador −2 dB): −14,8 LUFS, TP −1,1 dBTP.
Diferencia con la mezcla del V4: solo en esas 4 ventanas (el resto, al nivel del ruido de codificación AAC).

Pendiente para el futuro: `v3_splice.py` debería cortar las líneas originales que van antes de una línea de parche en el
primer silencio tras su última palabra, no en el centro del hueco. No se tocó: los otros vídeos del lote ya están hechos.
