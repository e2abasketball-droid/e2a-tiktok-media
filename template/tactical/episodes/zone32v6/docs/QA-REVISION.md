# QA de V6: revisión con marcas de tiempo, gates y límites

Revisado sobre el export final `e2a-beat-32-zone-v6-master.mp4`: 1080×1920, 30 fps, 630 fotogramas, 21,00 s. `qc-video.py`: PASS sin avisos. Audio: −14,7 LUFS, true peak −1,5 dBTP, LRA 6,0 LU.

## Revisión plano a plano (primer render completo)
| Tiempo | Plano | Observado | Acción |
|---|---|---|---|
| 0,0-2,4 | Gancho A | Congelado a 0,85 s con anillo rojo sobre X5; «WATCH THIS / DEFENDER.» visible desde el fotograma 0. La línea pequeña «HOW TO BEAT A 3-2 ZONE» toca el tablero. | Menor, sin cambio |
| 2,4-3,7 | Formación | Cenital limpio, zonas 3-2, título «3-2 ZONE». | — |
| 3,7-6,4 | Circulación y flash | Pases visibles, ruta dorada de O5, pin «HIGH POST» en la palabra «high». | — |
| 6,4-7,8 | Decisión, cámara E estable | O5 recibe, pivota y finta; se ven O5, X5, O4, aro y carril. | — |
| 7,8-9,7 | Ralentí en la salida de X5 | «help» (7,82 s) cae en el inicio medido de la salida. Fantasma rojo y hueco dorado en «space» (9,67 s). **El ralentí dura ~1,9 s a ~0,08x**: es la parte más lenta del vídeo. Ocurre porque la frase dura más que la acción real (0,15 s de juego). | Se mantiene; anotado como límite |
| 9,7-11,05 | Corte | El corte empezó a 8,95 s (antes de decir «cut»). Chip «CUT BEHIND». | — |
| 11,05-12,85 | Ataque | Pase picado soltado a 11,83 s; «pass» a 12,45 s. Recepción a 12,85 s. | — |
| 12,85-14,45 | Finalización G | Bandeja; el balón pasa por el aro a 13,95 s. Sin gráficos. | — |
| 14,45-17,1 | Instant Breakdown | Rebobinado, HE HELPS / SPACE OPENS / CUT BEHIND, cenital más cerrado y centrado (corregido antes del render). Sin voz: lo cuentan los chips. | — |
| 17,1-21,0 | Cierre | «PUNISH / THE ROTATION.» y tarjeta E2A de 1,4 s, ya sin tapar el tablero (corregido antes del render). | — |

Correcciones hechas antes del render final, tras revisar fotogramas clave: títulos del cierre sobre el tablero (cámara reencuadrada), repaso cenital demasiado abierto (objetivo desplazado) y chips del repaso sobre el poste (subidos). No hizo falta volver a renderizar tramos después del export.

## A/B de apertura
`hookB-open.mp4` (los primeros 4,4 s con el gancho B «How to beat a three-two zone.») frente al gancho A del master. Elijo **A**: encaja con el concepto «WATCH THE DEFENDER», no enseña el corte antes de explicarlo y engancha con una pregunta visual. B enseña el pase y el corte desde el segundo 0 y gasta la recompensa. Es un juicio editorial: **no hay datos de audiencia** de ninguna de las dos.

## Gates
| Gate | Estado | Cómo se comprobó |
|---|---|---|
| 1 Táctica | PASS | Validador 43/1/0; la ayuda de X5 la elige la simulación; nadie congelado (ver VALIDEZ-TACTICA.md) |
| 2 Movimiento | PASS con avisos | motion_validate: 15 avisos (casi todos de 1-2 fotogramas), ningún jugador en el suelo; cabeza de O5 sin tirón |
| 3 Claridad visual | PASS | Revisión plano a plano; gráficos ligados a eventos medidos; subtítulos abajo y gráficos arriba |
| 4 Sincronía de voz | PASS | «help» = inicio de la salida; «cut» después de que empiece el corte; «finish» con la batida en marcha |
| 5 Entrega | PASS | 1080×1920, 630 fotogramas, audio AAC 48 kHz, −14,7 LUFS / −1,5 dBTP, export reproducido y revisado |

## Límites
- Duración de **21,0 s**, por debajo de los 24-27 s pedidos. No he rellenado para llegar: el brief pide no sacrificar claridad por la duración, y todo lo necesario cabe. La primera canasta llega a los 13,95 s, antes del objetivo de 17-18 s.
- El ralentí de la decisión (7,8-9,7 s) es largo.
- El tramo 13,7-17,4 s no tiene voz (canasta y repaso); lo llevan la música y los chips.
- La velocidad del corte de O4 está limitada por la geometría ya validada de V5. Es más explosivo en el arranque, pero la distancia hasta la recepción es la misma.
- Quedan giros de cabeza rápidos en X3 (1,08 s) y X5 (3,5 s) al seguir el balón tras el pase.
- No hay proyecto Blender: el motor es Remotion + three.js.
- La música cambia a cine-06.
- Las valoraciones son juicio editorial, no métricas.
