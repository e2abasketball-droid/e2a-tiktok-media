# E2A_OFF_BALL_CURL_V001 — QC (honesto)

**Estado:** entregado, **NO publicado** (orden del propietario). Escucha humana y revisión del propietario pendientes.
Máster: 41,9 s · 1080×1920 · 30 fps · H.264 CRF 17 · AAC 192 k · 48,4 MB · −14,0 LUFS integrado · pico −1,1 dBFS (social: −14,1 LUFS, 25,1 MB).
Motor gev2 V3 (look v3), imagen 3D ULTRA (87 min), títulos en segunda pasada. Código: rama `claude/project-thread-ipzwiq`.

## 1. Auditoría táctica (jugada `gev2-obc`, motor de escenarios)
| Comprobación | Resultado |
|---|---|
| Lo que pide el brief: base con balón, ala-pívot en el codo izquierdo, pívot en el poste bajo, alero en el lado contrario junto a la línea de fondo, escolta abierto | PASS (posiciones iniciales del escenario) |
| Pase base → ala-pívot; corte del alero por la línea de fondo hacia el pívot; bloqueo indirecto del pívot; curl alrededor del bloqueo; pase del ala-pívot; recepción cerca del aro y bandeja | PASS (`expects` del escenario en orden: bloqueo puesto 0,58 s → pase 0,69 → recepción 1,14 → pase 3,70 → recepción 4,17 → tiro 4,72) |
| Bloqueo legal (bloqueador parado con los dos pies antes del contacto) | PASS (`screen O5 legal`) |
| Un balón, pases desde las manos, recepciones sincronizadas, sin balón dentro de manos | PASS (0 errores de balón) |
| Cuerpos sin atravesarse | PASS (0 fotogramas solapados en la animación; juez: una mano de X3 9 cm en el muslo de X5 durante 0,10 s, aviso) |
| Ventaja realista, sin defensor artificialmente malo ni 2c1 falso | Separación medida: 0,91 m en el contacto, 1,19 m al pase, 1,26 m en la recepción; el pívot de ayuda X5 está a 1,26 m y llega a tapar (brazos arriba en la bandeja). El pase real libra a todos por 0,26 m |
| Avisos conocidos | X3 persigue sin "paso de frenada" (lint `CLOSEOUT_NO_CHOP`: está persiguiendo, no cerrando); roce de 0,08 m entre O3 y X5 en la bandeja; espacio: solo un atacante detrás del arco (la jugada original es así) |

## 2. Auditoría gráfica
| Comprobación | Resultado |
|---|---|
| Máximo 2 gráficos a la vez | PASS (juez de gráficos del motor 0 FAIL) |
| Títulos nunca sobre jugadores, balón, aro, rutas ni defensas | PASS (`placement.py`, 6/6 títulos con ventana completa; "GREAT MOVEMENT" reducido a 70 px y movido a la derecha) |
| Títulos sin placa, tipografía Anton + Inter, navy/blanco/dorado; rojo solo para el error defensivo (camino de X3, anillo de X3) | PASS |
| Ventana de pase solo cuando existe (de "the passing window" a la recepción), anchura = holgura medida | PASS |
| Distancia de separación = coordenadas 3D reales | PASS |
| Zonas seguras IG/TikTok y subtítulos blancos mínimos (21 frases, ≤ 2 líneas) | PASS |
| Juez de cámara del motor | FAIL aceptados por el brief: en el planteamiento se ven los 10 jugadores (≈ 9 % de la altura, el juez pide 14 %); planos de detalle por debajo del 40 % que pide el juez; el plano de la ventana empieza durante el contacto O5–X3 (corte de continuidad) |

## 3. Auditoría de edición y sonido
| Comprobación | Resultado |
|---|---|
| Gancho exacto y guion exacto | PASS: STT real (Scribe) del máster completo = guion palabra por palabra; "center's" se oye "center" (posesivo débil en la toma) |
| Últimos 10 s por STT real | PASS ("…great movement. Follow E2A to understand the game on another level.", termina 39,92 s; película 41,9 s con cola musical) |
| Voz continua, una toma, sin cortes ni silencios añadidos | PASS (sha de la voz sin cambios, G1). La pausa tras "And here's the key." es la de la toma (≈ 0,4 s); el peso lo da el congelado de imagen |
| Silencios > 2,9 s | ninguno |
| Música 14–20 dB bajo la voz | 17 dB; subidas en el congelado, en "key", en la canasta y en el final |
| SFX discretos y con sentido | 8 de la librería E2A (congelado, rebobinado, pase, bloqueo, "key", ventana, red, cierre). **Sin botes ni zapatillas**: la librería no tiene y la regla permanente del propietario los prohíbe por defecto |
| Puerta de audio E2A | PASS (G1–G16); escucha humana pendiente |
| Sonoridad | −14,0 LUFS, LRA 2,4, pico de muestra −1,1 dBFS (true peak de la mezcla −2,2 dBTP) |

## 4. Test de comprensión (autoevaluación de Claude mirando el máster sin sonido y con sonido; no es un test con personas)
1. ¿Quién es el jugador importante? El alero sin balón: anillo dorado desde el segundo 0, título WITHOUT THE BALL. ✔
2. ¿Qué hace el pívot? Bloquea al defensor del alero en el poste bajo: plano cerrado, impacto del bloqueo, título SCREEN ON THE BLOCK. ✔
3. ¿Por qué pierde el defensor su posición? Choca con el bloqueo y su camino (rojo discontinuo) queda cortado; la distancia crece en pantalla. ✔
4. ¿Qué es el curl? Imagen congelada: recto hacia la esquina (blanco) frente a la vuelta hacia el aro (dorado), título CURL TO THE BASKET. ✔
5. ¿Cuándo llega el pase? Cuando la ventana dorada se abre, con "delivers"; se cierra en la recepción. ✔
6. ¿Qué se aprende? Resumen aéreo SCREEN → SEPARATION → FINISH y "Great offense starts with great movement". ✔
Riesgo: en el plano general los jugadores son pequeños en móvil; la explicación se apoya en los planos cerrados que siguen.

## 5. Lo que no hice o queda pendiente
- No publicado ni programado. Sin versión trial (no se pidió; si se pide, será muy distinta y reutilizará la misma toma).
- Escucha humana del máster pendiente (Claude solo analiza la señal).
- La referencia (WhatsApp) no se ha subido al repositorio público.
