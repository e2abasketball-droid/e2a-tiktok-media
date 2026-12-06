# Box Elevator V3: informe breve de errores (V2 → V3)

Método: auditoría automática de encuadre de la V2 con `scripts/tactical_framing.py check` (proyección verificada contra fotogramas renderizados) + revisión visual de fotogramas. Cifras = fotogramas a 30 fps.

| Cat. | Error en la V2 | Medida en V2 | Corrección V3 | Resultado V3 |
|---|---|---|---|---|
| C composición | Hook: O2 fuera de plano | O2 OUT 51 fr | Tactical Master Camera (TMC) sobre O2, X2, O4, O5 | 0 OUT / 0 CUT (X2 cerca del borde 11 fr) |
| C | Box/stagger: O5 y O4 fuera | O5 OUT 57, O4 OUT 84 | Encaje de los 10 + TMC stagger (O3, X3, O4, O5, O2 + ala derecha) | 0 OUT / 0 CUT |
| C | Elevator: O2 y X2 fuera | O2/X2 OUT ~78 | Misma cámara (yaw 14, pitch 40) en OPEN→CUT→CLOSE→SEPARATION | 0 OUT / 0 CUT |
| C | Corte: X2 y O2 fuera | X2 OUT 11, O2 OUT 19 | Ídem | 0 OUT / 0 CUT |
| C | Opción 1: aro fuera todo el plano | RIM OUT 127/127 | Fase 2 del plano con aro + arco del tiro | Aro dentro en todo el tiro |
| C | Opción 2: O2 y X4 fuera | O2 OUT 89, X4 OUT 84 | TMC en dos fases (antes / después de la recepción) con aro | 0 OUT / 0 CUT |
| C | Comparación final: jugadores pequeños, aro cortado | SMALL en todo el plano | Cámara común más cerrada, pitch 36, aro bajo la etiqueta | Sin SMALL, aro visible |
| A táctica | Opción 1: X2 llegaba demasiado pronto | 2,27 m al tiro | Pase 0,45 s más tarde, X2 0,35 s más pegado a las puertas | 5,8 m al pase, 1,95 m al tiro (tarde pero creíble) |
| A | Opción 2: X2 atravesaba a X5 | 0,49 m | X2 cae recto al aro, X5 ayuda desde otro punto | mínimo 0,52 m entre cuerpos |
| B animación | O5 levantaba la pantalla en la opción 1 | — | Pantalla de O4/O5 sostenida hasta shut + 0,95 s (opción 1); en la opción 2 O5 suelta a shut + 0,5 | validadores 56/56 y 29/29 |
| B | X5 no miraba el balón | — | Teclas de mirada: balón en el pase, O4 en la recepción | — |
| D gráfico | Anillos gruesos, cajas negras, estelas permanentes | — | Anillos `lite`, etiquetas editoriales sin caja, estelas que se apagan, Puertas V3 (4 estados) | — |
| D | Separación sin dato | — | Separación defensiva dinámica con metros reales, desaparece al recibir | 4,3 → 5,8 m medidos |
| E edición | Hook 2 frases, título con fundido en el primer fotograma | — | "Two screens. One defender." completo en el fotograma 0 | — |
| E | +3 / +2 demasiado breves o antes del enceste | — | Aparecen 0,12 s después del enceste y duran ~0,7 s | — |
| E | Cierre largo | — | Logo 1,4 s; el CTA empieza sobre la comparación | — |
| F acabado | Reflejos del suelo | — | `courtLook.matte` (suelo más mate) | — |
| F | Música antes de la voz | — | Música silenciada hasta la primera palabra (fundido 0,35 s) | −14,8 LUFS, pico −1,7 dBTP |

## Límites que siguen (honestos)
- Cambio de plano "switch": O2 roza el borde 1 fotograma al entrar en el plano.
- Opción 1: O1 (pasador) pasa 0,5 s por la franja de subtítulos.
- Giros de cadera (QC twist): opción 1 34 fr, opción 2 37 fr de giro breve; máximo 88°, igual que la V2.
- No se cambiaron dorsales, equipaciones ni el color de la zona; el layup usa la misma animación (solo cambian tiempos y encuadre).
- El plano del stagger es amplio para que entren los cinco jugadores pedidos y el ala derecha; los jugadores se ven más pequeños que en el resto.
- La etiqueta "SWITCH OUT" queda cerca del tablero (no tapa el aro).
