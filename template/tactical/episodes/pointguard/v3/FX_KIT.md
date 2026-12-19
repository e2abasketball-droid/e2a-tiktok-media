# E2A Point Guard Vision Kit (V003) — guía corta

Kit reutilizable de efectos tácticos para cualquier reel 3D de E2A. Código: `pg3_fx.py` (envoltorios finos sobre los overlays
del motor, `template/src/t3d/overlays3d.tsx`). Todo se calcula **por fotograma desde la jugada real** (pistas de los jugadores,
balón, marcas de la jugada): nada se dibuja a mano, así que los gráficos siguen pegados al suelo y a los jugadores en cortes,
congelados y movimientos de cámara.

## Contrato
- `fr` / `to` = segundos **del plano** (cuándo se ve el gráfico).
- `t0` / `t1` / `pt` / `dstT` = segundos **de la jugada** (qué parte del movimiento real describe).
- Cada función devuelve un dict `ov3` para la lista `ov3` de un plano de `Tactical3D`.

## Código de color
- **Oro `#C9A24D`**: el que tiene el balón, la ventaja, la lectura que enseñamos.
- **Azul suave `#8DB2F0`**: el defensor cuya decisión crea la ventaja (nunca rojo: nadie ha fallado).
- **Blanco**: contexto.

## Reglas de uso (brief V003)
1. 1–2 efectos por beat; quitar cada uno en cuanto se ha entendido.
2. El efecto demuestra la narración; no sustituye a la imagen con texto.
3. Mano y balón localizables en el móvil en menos de 1 s: `focus_ring` (con borde navy) bajo el jugador con balón.
4. Variante **A limpio** (por defecto) vs **B impacto** (`--fx B` añade `glow` bajo los anillos oro, `advantage` con área).

## Efectos
| nombre | overlay del motor | qué enseña |
|---|---|---|
| focus_ring | ring + edge (nuevo, opt-in) | foco en un jugador; borde navy para leerse sobre la madera |
| lock | lockRing | retícula que fija al jugador libre / al receptor |
| def_mark | ring | marca suave en el defensor que importa |
| vision | focusArc | arcos cortos del base a los jugadores que lee (no son datos de ojos) |
| help_arrow | arrow3d | ruta REAL del ayudador |
| space | spaceReveal | espacio libre, tamaño = distancia real al defensor más cercano |
| advantage | numAdvantage | 3 v 2 local (atacantes / defensores) |
| pass_lane | corridor | línea de pase pasador → punto de recepción, desaparece al soltar |
| trail | ballTrail | estela corta del balón real en vuelo |
| hoop | glow (aro) | acento oro en el aro cuando entra |
| screen | screen | marca del bloqueo plantado |
| depth | separation | profundidad del drop: línea viva base ↔ pívot |
| roll_lane | arrow3d consume | carril del continuación, consumido desde sus pies |
| route | route | trazo fino de la ruta real |
| motion | motionTrail | cambio de ritmo: cinta corta en el suelo |
| contain | focusArc | arco de contención del defensor hacia su hombre |
| glow | glow | brillo suave en el suelo (solo B) |

Reloj, ventaja numérica en texto (`pin`), tipografía en movimiento y transiciones (cortinillas oro de 0,2 s) viven en la capa
cinemática (`_gen-pg3-cinematic.py`, composición `E2ACinematic`).

## Ejemplo
```python
import pg3_fx as FX
ov3 = [FX.focus_ring('O1', 0.0, 2.4),
       FX.pass_lane('O1', 'O5', play['pocket_c'], play['pocket'], ['X5', 'X1'], 1.1, 1.7),
       FX.trail(1.65, 3.0)]
```
