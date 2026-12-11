# BSTS V3 · 05 · Mejoras permanentes (qué está implementado, modificado, probado, y qué límites quedan)

| mejora | estado | dónde |
|---|---|---|
| E2A Ball Control Validator (un estado de balón por fotograma, continuidad, no travel, contacto de bote) | IMPLEMENTADO + PROBADO (V2 y V3) | `tools/e2a_ball_control.py` |
| Pass Orientation Validator por estilo (pecho 35°, pique 40°, por encima 50°, mano a mano 110°) + preparación 0,2 s antes | IMPLEMENTADO + PROBADO | idem |
| PASS_LOWER_BODY: caderas/pies hacia el objetivo (la causa real del "pase hacia atrás") | IMPLEMENTADO + PROBADO: detecta la V2 (58–63°), pasa la V3 | idem |
| Stationary Handoff Validator: contrato explícito o **automático** para cualquier dador de mano a mano que recibió un pase | IMPLEMENTADO + PROBADO: V2 FAIL (2,0 m, 3,15 m/s), V3 PASS | idem |
| Suite de regresión permanente TEST_PASS_001/002, CATCH_001, HANDOFF_001-003, DRIBBLE_001/002, STOP_001, DEFENCE_001, SCREEN_001, FINISH_001, SUBTITLE_001 | IMPLEMENTADA: V2 11/13 (falla PASS_001 y HANDOFF_001), V3 13/13 | `tools/e2a_regression_suite.py` |
| E2A Minimal White Subtitle Standard por defecto | IMPLEMENTADO en el componente compartido (`PremiumSubtitles look='white'`), preset, docs, CLAUDE.md regla 13; opción `subtitleStyle:'legacy'` | `src/t3d/screen3d.tsx`, `produccion/E2A_SUBTITLE_STANDARD.md` |
| Gate X1 (ventana de recuperación hasta el pickup) | MODIFICADO | `tools/bsts_v2_gates.py` |
| Tests aislados sin gráficos ni subtítulos (cenital + lateral + repetición a media velocidad) | IMPLEMENTADO | `episodes/bsts/v3/_gen-bsts-v3-tests.py`, `_render-tests-v3.sh` |

## Basketball Action Contracts
Ver `produccion/E2A_BASKETBALL_ACTION_CONTRACTS.md` (precondiciones / ejecución / postcondiciones / validación de pase, recepción,
bote, pivote, mano a mano, bloqueo, corte, recuperación defensiva, tiro, bandeja, parada) y qué check automático cubre cada uno.

## Límites que quedan (honesto)
- Los validadores leen el volcado del motor (posiciones, rumbo, balón), **no los píxeles**: un PASS no sustituye mirar el vídeo.
- No hay detección automática de dedos/manos dentro del balón salvo `qc-handoff` (punta de dedo a 0,123 m) y `qc-realism`.
- La suite mapea filas de los validadores de esta jugada por palabras clave: en otra jugada sin gates propios, SCREEN/FINISH
  saldrán NOT_COVERED (a propósito, nunca un PASS silencioso).
- Los ajustes de motor (pase, poseedor estático) están en la jugada (datos), no en el código del motor: otras jugadas deben
  seguir el mismo patrón; el validador automático los vigila.
- La escucha humana del audio queda pendiente (Claude analiza la señal, no escucha).
