# TRIPLE IMPACT V2 — Informe de correcciones

## Audio (prioridad 1–2)
| Problema V1 | Corrección V2 | Dónde |
|---|---|---|
| Prompt frase a frase (11 párrafos + etiqueta por frase) | Prompt **continuo**: un solo párrafo, una etiqueta inicial, sin `[pause]`, sin puntos suspensivos, sin saltos de línea. Guardas: máx. 2 etiquetas, máx. 12 palabras por etiqueta | `tools/narrator.py` (modo `continuous` por defecto; `lines` = legado) |
| Silencio insertado para llegar a 40 s (A 5,35 s, B 8,9 s, C 6,2 s) | **Ninguna inserción**. La toma se usa tal cual; el montaje se corta sobre las palabras (audio-first) | `v2/_voice-tiv2.py` |
| Música que subía 8 dB en cada pausa ≥ 0,45 s | Ducking suave: 4 dB (graves 3 dB) y solo en pausas ≥ 1,0 s → sin bombeo en las pausas naturales | `template/audio-mix.json` (config central) |
| Sin verificación de cortes | **E2A Continuous Narration Validator**: clasifica cada pausa (NATURAL / LONG / INTERRUPT / DIGITAL_SILENCE), compara toma original, voz procesada y master (SNR residual por palabra) | `tools/e2a_narration_validator.py` |
| Sin imagen comparable | Onda antes/después con los silencios ≥ 0,35 s en rojo | `tools/e2a_waveform_compare.py` |

Tomas nuevas (Nathaniel 9rR45HW0vcBmpCbkc4m9, eleven_v4, una por versión, nunca regenerar): A 332 cr, B 362 cr, C 347 cr = **1.041 créditos**.
Incidencia: la toma B leyó en voz alta parte de la etiqueta de dirección larga (0,3–5,9 s). Se recortó la cabeza en 5,815 s (dentro de
un silencio digital), sin gastar créditos. De ahí la nueva guarda de 12 palabras por etiqueta.
Sincronía: el alineador de B se desviaba hasta ±0,3 s; `_voice-tiv2.py` reajusta el inicio de cada frase al ataque real medido en la señal.

### Resultado medido (voz procesada V2)
| Versión | Veredicto | Pausas > 0,18 s (total) | Pausa más larga | Duración |
|---|---|---|---|---|
| A | PASS | 0,58 s | 0,30 s (space. / With) | 32,9 s |
| B | 1 aviso | 1,32 s | 0,19 s dentro de frase: "defenders / higher" (hueco de silencio digital generado por ElevenLabs; la música lo cubre en la mezcla) | 40,27 s |
| C | PASS | 0,54 s | 0,30 s | 34,5 s |
V1 para comparar: 6,44 / 10,34 / 7,48 s de pausas.

Mezcla: A −14,1 LUFS / TP −2,1 dBTP · B −14,1 / −1,7 · C −14,1 / −2,0 (LRA 1,5–2,5). Música propia de cada versión (A cine_a, B trap_a, C drive_b).
Sin sonido de bote de balón ni de zapatillas.

### Duración: A y C por debajo de 38–42 s
Las tomas continuas leen el guion del propietario de forma natural en 32,9 s (A) y 34,5 s (C). Para llegar a 38 s habría que volver a
estirar con silencio, que es justo lo que causaba los cortes. Se ha preferido una narración continua y más corta. Si el propietario quiere
38–42 s, la opción limpia es alargar el guion unas 10–12 palabras o una toma nueva más pausada (créditos nuevos, solo con su aprobación).

## Visual (prioridades 3–9)
- **Cámara Mobile-First**: 3 encuadres medidos por situación (C1 = V1 diagonal, C2 = elevada y cercana, C3 = casi cenital). Canasta arriba
  en todas las formaciones y comparaciones. Ganancia de tamaño de jugador frente a V1 en `VISUAL_V1_VS_V2.md`.
- **Formation Counting V2**: se ilumina y se une con una cadena dorada exactamente el grupo de 2 y luego el de 3; números grandes colocados
  con un algoritmo que evita jugadores, aro y otras etiquetas; los números de V1 se quitaron.
- **Individual Responsibility Map V2** (`respCells`): una superficie por defensor, recortada por las bisectrices con sus compañeros, que se adapta
  al movimiento en cada fotograma. Ilustrativa, no son porcentajes.
- **Defensive Coverage Merge V2**: fusión de las superficies del grupo → PROTECT THE BASKET (2-3) / PRESSURE THE WINGS (3-2).
- **Dynamic Space Compression V2** (`driveWindow`): cuña verde desde el atacante hacia el aro; su longitud es la distancia libre real hasta el
  primer defensor en el cono. Se cierra cuando la ayuda llega. Nunca se presenta como probabilidad.
- Trazas de rotación defensiva, resaltado de la amenaza ofensiva, el mismo ataque contra las dos defensas, sin ventajas inventadas.
- A: primer fotograma = 2-3 contado con el defensor central bajo en dorado; EVERYTHING CHANGES = transformación en vivo; DANGER OUTSIDE? con ventana de recepción,
  defensor que recupera y su camino; Live Zone Morphing V2; cierre con las dos prioridades (pantalla dividida con cámaras propias por panel y match cuts).
- B: decisión en ≈ 4 s (congelado con la voz continua debajo); tarjetas compactas con mini-pista de la formación, sin tapar jugadores; STOP THE DRIVE V2;
  amenaza del alero con información táctica en vez del flash rojo; cierre STRONG INSIDE TEAM? 2-3 / DANGEROUS WING SHOOTERS? 3-2.
- C: identidad cenital con la canasta arriba, **sin tablas de datos**; gancho interior → exterior → EVERY DEFENCE HAS A TRADE-OFF; TEST 01 INSIDE →
  MORE PRESENCE INSIDE — 2-3; TEST 02 WING SHOOTER → MORE PRESENCE ON THE WINGS — 3-2 (match cut sobre la misma cámara); comparación final simple.
