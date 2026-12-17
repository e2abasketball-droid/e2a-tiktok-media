# BSTS V3 · 01 · Causas verificadas de los errores de la V2

Fuente: la jugada `plays/bsts-v2.json`, el volcado del motor de lo que dibuja el renderer (`scripts/dump-play-frames.mts`, 60 Hz),
`qc-realism-v33`, fotogramas cenitales de la V2 y los validadores nuevos. Nada de esto es suposición: cada causa tiene su número.

## Error crítico 1 · Primer pase (reel V2 9,0–9,75 s): parece que O1 pasa hacia atrás
| causa | evidencia |
|---|---|
| La orden `face O4` de O1 tenía un **hueco de 0,4 s justo en el pase** (de pass1−0,3 a pass1+0,1). Sin orden, la cadera y los pies (`facing` de viaje de play.ts) siguen la dirección de la carrera, no al receptor. | `facing` de viaje a −0,2 / −0,1 / 0 s del pase: **58° / 32° / 63°** fuera de O4 (límite 45°). El tronco (rig) estaba a 21–25°: tronco hacia O4, piernas hacia otro lado = lectura de "pase hacia atrás". |
| El balón venía de un **bote alto recogido a la altura de la cabeza** y pasaba por el bolsillo atravesando el brazo. | qc-realism V2: muñeca a 2.109–2.120 °/s a 3,83 s y balón **6,5 cm dentro del brazo** a 3,833 s; cenitales: balón a la altura de la cabeza y salida desde el hombro derecho ~35° fuera del pecho. |
| O1 casi no tenía distancia al receptor y pasaba mientras derivaba lateralmente (drift). | Distancia de pase 1,9 m en el primer intento V3 (test-play FAIL) con la misma geometría. |

## Error crítico 2 · O4 camina con el balón antes del mano a mano
| causa | evidencia |
|---|---|
| La jugada V2 hacía que O4 recibiera en un punto y **llevara el balón botando 2,0 m hasta el punto del mano a mano**, corriendo. Los botes eran bajos y rápidos: en el vídeo se lee como "andar con el balón". | Validador Stationary Handoff sobre V2: desplazamiento máx. **2,008 m**, velocidad máx. **3,15 m/s**, O4 sigue moviéndose a 5,35 s, antes de la entrega (5,94 s). |
| Ningún validador lo miraba: los gates V2 comprobaban el contacto de manos y la entrega, no lo que hace el poseedor mientras espera. | `bsts_v2_gates` V2 23/23 PASS y `bsts_validate` 72/72 PASS con el error presente. |

## Otros hallazgos verificados
- X1 rozaba a O1 al rodearle por el lado del aro (separación estabilizada mínima 0,63–0,65 m).
- STS y el corte se mostraban a 0,36–0,39× en la V2 (el texto dura más que la acción).
- Pantallas 1 y 2 con cámara demasiado abierta (todos los jugadores en plano) en 4–8,75 s.
