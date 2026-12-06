# Componentes reutilizables V3 (Box Elevator)

Todo es opt-in: los valores por defecto del motor no cambian. Para volver atrás basta con no usar la bandera.

| Componente | Dónde | Cómo se activa | Estado |
|---|---|---|---|
| Tactical Master Camera V3 | `tactical/episodes/_gen-box-elevator-v3-reel.py` `tmc()` + `scripts/tactical_framing.py` (`fit_orbit`, `master_keys`) | Llamar `tmc(play, remap, t0, t1, ids_fn, yaw, pitch)` al generar las cámaras | Implementado; amortiguación de velocidad y zoom, sin "respiración" (solo abre dentro de un movimiento), anticipa el zoom para no cortar a nadie |
| Dynamic Tactical Framing | `scripts/tactical_framing.py fit_orbit` | Lista de puntos 3D (jugadores, balón, aro, zonas) + márgenes seguros (títulos arriba, subtítulos abajo) | Implementado |
| Player Visibility Validation | `python3 scripts/tactical_framing.py check props.json --req req.json` | req: `{plano: {ids, from, to, rim}}` o lista de fases | Implementado: OUT / CUT / EDGE / SUBS / SMALL por jugador |
| Screen Composition Validation | Mismo validador con fases y `rim: true` | Fases por plano (`opt1#1`, `opt1#2`…) | Implementado para visibilidad y aro; no evalúa estética |
| Dynamic Defensive Separation | `src/t3d/elevator3d.tsx` `DefSep3D` | ov3 `{type:'defSep', a, b, ref?, until?, label?}` | Implementado: distancia real en metros, se apaga en `until` (recepción) |
| Elevator Doors V3 | `src/t3d/elevator3d.tsx` `ElevatorDoorsV3` | `elevatorDoors` con `"v": 3` | Implementado: OPEN / CUT / CLOSE / desaparición |
| Progressive Trail Decay | `src/t3d/overlays3d.tsx` route | `decay: segundos` | Implementado |
| Selective Tactical Graphics | `lite` en anillos, chip `look:'editorial'` | `ring.lite: true`, `chip.look: 'editorial'` | Implementado; la regla "1 efecto principal + 1–2 secundarios" se aplica en la edición, no hay comprobación automática |
| Improved Screen Stance | `tactical/specs/_gen-box-elevator-v3.py` | Duración de `screen` hasta shut + 0,95 | Aplicado en esta jugada; sobre el Natural Pivot System (`play.turnSteps`) de la V2 |
| Natural Defensive Recovery | spec V3 | `BXE3_DLY_PASS`, `BXE3_DLY_X2` | Aplicado en esta jugada |
| Complete Shot Framing | reel V3, fase de tiro con `RIM3` + arco | `ids_fn` que devuelve el aro tras la recepción | Implementado |
| Interior Help Reactions | spec V3, X5 | teclas v33 `look` (balón / O4) | Aplicado en esta jugada |
| Visual Clarity Priority System | este documento | Gramática: amarillo continuo = ataque, rojo discontinuo = defensa, blanco discontinuo = pase, marcas de bloqueo cortas, zonas de ventaja de baja opacidad | Regla de edición, sin código propio |
| Suelo mate | `src/t3d/Court3D.tsx` | `courtLook.matte: 0..1` | Implementado |
| Umbral de pivote | `src/t3d/realism-v3-3/library33.ts` | `play.turnStepsThr` (0,42 por defecto) | Implementado; 0,34 y 0,28 probados sin mejora |

Cámara por defecto "algo más abierta": disponible como `tmc()`; no se cambió el valor por defecto del motor (regla del proyecto: todo opt-in).
