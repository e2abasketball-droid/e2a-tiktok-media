# TRIPLE IMPACT V2 — Comparación visual V1 vs V2

Medido con `v2_lib.mcam` (proyección real de la cámara 3D sobre la reproducción de la jugada). C1 = cámara V1 (diagonal yaw −40, pitch 40, fov 44, encuadra a los diez jugadores y las esquinas).
«Altura jugador» = altura media en píxeles de los defensores en 1080×1920. «Escala de pista» = píxeles por metro en el suelo.

| Versión | Plano | Cámara elegida (yaw, pitch, fov) | Altura jugador V1 → V2 | Ganancia | Escala pista V1 → V2 | Ganancia |
|---|---|---|---|---|---|---|
| A | A master (formations + morph) | C2 (0, 40, 38) | 84.2 → 107.3 px | +27 % | 50.4 → 82.2 | +63 % |
| A | A hook (2-3 -> 3-2) | C2 (0, 40, 38) | 84.1 → 139.1 px | +65 % | 50.4 → 105.5 | +109 % |
| A | A rim attack vs 2-3 | C2 (0, 40, 38) | 86.0 → 164.3 px | +91 % | 50.8 → 122.6 | +141 % |
| A | A wing threat vs 2-3 | C2 (0, 40, 38) | 84.0 → 152.5 px | +82 % | 50.4 → 114.8 | +128 % |
| A | A wing pressure + corner vs 3-2 | C2 (0, 40, 38) | 83.7 → 151.6 px | +81 % | 50.4 → 114.2 | +127 % |
| A | A close split TOP panel (1080x960) | C2 (0, 40, 38) | 139.4 → 208.7 px | +50 % | 81.5 → 169.0 | +107 % |
| A | A close split BOTTOM panel (1080x960) | C2 (0, 40, 38) | 138.3 → 187.0 px | +35 % | 81.5 → 140.6 | +72 % |
| B | B formations (basket-up) | C2 (0, 40, 38) | 84.1 → 110.4 px | +31 % | 50.4 → 84.6 | +68 % |
| B | B formation under decision cards | C2 (0, 42, 38) | 84.2 → 116.5 px | +38 % | 50.4 → 92.7 | +84 % |
| B | B hook layup | C2 (14, 48, 40) | 100.0 → 170.5 px | +70 % | 58.1 → 115.8 | +99 % |
| B | B stop the drive | C2 (20, 44, 38) | 85.9 → 126.3 px | +47 % | 50.8 → 82.1 | +62 % |
| B | B wing shooter vs 2-3 | C2 (-18, 44, 38) | 84.0 → 171.9 px | +105 % | 50.4 → 115.5 | +129 % |
| B | B wing pressure + corner vs 3-2 | C2 (-18, 44, 38) | 83.8 → 127.5 px | +52 % | 50.4 → 85.5 | +70 % |
| C | C formations | C3 (0, 30, 40) | 84.2 → 85.1 px | +1 % | 50.4 → 82.7 | +64 % |
| C | C TEST 01 inside (same camera for 2-3 and 3-2) | C3 (0, 30, 40) | 85.9 → 126.8 px | +48 % | 50.8 → 118.5 | +133 % |
| C | C hook first frame (inside) | C3 (0, 30, 40) | 86.0 → 122.3 px | +42 % | 50.8 → 122.2 | +141 % |
| C | C hook end (kick-out to the corner) | C3 (0, 30, 40) | 100.7 → 107.1 px | +6 % | 58.0 → 110.6 | +91 % |
| C | C TEST 02 wing (same camera for 2-3 and 3-2) + corner | C3 (0, 30, 40) | 83.9 → 117.1 px | +40 % | 50.4 → 111.2 | +121 % |
| C | C final split TOP (1080x960) | C3 (0, 30, 40) | 139.4 → 156.2 px | +12 % | 81.5 → 171.0 | +110 % |
| C | C final split BOTTOM (1080x960) | C3 (0, 30, 40) | 138.3 → 141.0 px | +2 % | 81.5 → 137.0 | +68 % |

## Lectura honesta
- A y B: todos los planos superan el objetivo del brief (+15–25 %): de +27 % (formaciones con los diez a la vista) a +105 % (acciones).
- C mantiene la identidad cenital pedida. La vista desde arriba acorta la altura del cuerpo, así que en las formaciones de C el jugador apenas crece (+1 %), aunque la pista se ve un 64 % más grande. En los TEST y el gancho de C la ganancia es de +40 a +48 %. Primero se probó un cenital más puro (pitch 20) y se descartó porque los jugadores quedaban por debajo del 4 % de la altura del cuadro (−28 %).
- En las formaciones de A y B, los dos atacantes de las esquinas pueden quedar fuera del cuadro o cortados: se priorizó el tamaño de los cinco defensores, que son el tema del plano. Cuando la acción va a la esquina (WATCH THE CORNERS, TEST 02, el kick-out del gancho de C), la cámara la incluye.
- Orientación: la canasta queda arriba en todas las formaciones y comparaciones de las tres versiones.
- Chequeo de encuadre `tactical_framing.check` (jugadores requeridos dentro, sin tapar subtítulos, tamaño mínimo): 0 avisos en A, B y C.

Las imágenes lado a lado V1 | V2 están en `previews/V1_vs_V2_*.jpg` de la entrega.
