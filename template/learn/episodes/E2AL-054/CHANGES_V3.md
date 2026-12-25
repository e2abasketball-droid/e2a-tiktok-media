# E2AL-054 V3 — cambios (owner, 20 dic 2026)

Base: V2 (rama zefx9f, master 13bdd2d2, PR masters #103). Misma toma Nathaniel, 0 créditos.

| Punto | Cambio | Verificación |
|---|---|---|
| 1. D3 protege el medio | manpress `gap_help` (opt-in, default sin cambios): cuando D3 ayuda, se coloca en el gap desplazado hacia el balón (0.4 × distancia lateral, máx 1.8 m) pero SIEMPRE un paso hacia la canasta respecto a su atacante (1.1 m; 0.6 m con el balón lejos, p. ej. antes del saque). Además D3 arranca ya en ese punto (antes salía 2.5 m por delante de O3 → pase por encima). Afecta a las 21 jugadas. | c2/c4/g1: D3 a 0.8–2.2 m de O3 y entre O3 y la canasta en todo momento con balón vivo (antes: por delante, en la línea de pase) |
| 2. Spacing tras el bloqueo | c6-over, c6-switch, m7-silent, g2-screen: el bloqueador abre al lado CONTRARIO de la penetración (POP (4.6,20.9)→(5.6,21.4), el espacio que deja el balón), nunca hacia donde ataca el balón. m7: pase atrás al bloqueador abierto, que ataca por su lado; O1 sigue hacia el medio. g2: show de D3 un poco más bajo (solape D1–D3). Flecha blanca de la apertura en 06-over y posesión 2. | separación O1–O3 tras el bloqueo 3–9 m (antes ~1–3 m, mismo espacio) |
| 3. Outro 5:53 | `_outro_v3.py`: la frase "E2A Learn. More than a game." es la del vídeo 1 (toma 001, línea 44, 250.62–253.45 s), nivel igualado (+0.4 dB), empieza 0.175 s después de aparecer la pantalla final (mismo desfase que en el máster de 001, medido por correlación). Pantalla final y duración iguales (359.984 s). | mezcla idéntica a V2 hasta 352.7 s (r 0.995), −14.9 LUFS, TP −1.5 |

Validadores: validate 210/210, validate_pb 0 fallos, three_sec 0, ballhandling 2 SHORT (m4/m6, como V2), spacing 2 (iguales a V2).
Narración sin cambios (sigue describiendo lo que se ve: "D3 takes away the middle", "sits in the gap").
