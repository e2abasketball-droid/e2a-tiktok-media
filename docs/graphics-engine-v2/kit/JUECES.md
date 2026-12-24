# Qué juez encuentra cada fallo del juego

Todos corren con `python3 tools/gev2/qc/run.py --spec <montaje.json> --out <carpeta>`; `play21.py` los llama solo. Una jugada suelta, sin película:
`python3 tools/gev2/qc/judge_basketball21.py gev2-rotation-b --anims <carpeta de cuerpos>`.

| Fallo | Juez | Nivel | Caso inválido probado |
|---|---|---|---|
| Balón duplicado (dos jugadores a la vez) | `basketball`: two balls | FAIL | el pasador retiene 0.4 s de más |
| Pérdida de posesión sin causa | `basketball`: possession, nobody has the ball; `ball`: STATE, EVENT | FAIL | otro jugador recibe; 0.3 s sin dueño |
| Pasos | `ball`: TRAVEL, DOUBLE_DRIBBLE, CARRY | FAIL / WARN | pie de pivote movido, tres pasos (`test_gev2_ball.py`) |
| Avanzar sin botar | `basketball`: ball carried; `ball`: RHYTHM | FAIL / WARN | entrada sin bote; balón pegado a la mano |
| Contacto equivocado, cuerpos atravesados | `bodies`: through each other | FAIL a partir de 9 cm | ayuda metida en el atacante |
| Pies que patinan | `bodies`: slide | WARN 2 cm, FAIL 4 cm | pie apoyado que se va 12 cm |
| Jugador fuera de la pista, balón fuera | `basketball`: out of the court, ball out of bounds | FAIL | jugador 0.9 m fuera; pie en la banda con el balón |
| Bloqueo ilegal (en movimiento, tarde, sin paso) | `tactics`: illegal screen | FAIL | bloqueador que llega 0.65 s tarde |
| Ayuda de pie | `basketball`: upright helper | WARN: cadera por encima del 95.5 % | ayuda con piernas rectas |
| Manos abajo al salir al tirador | `basketball`: hands down | WARN: 12 cm bajo el hombro | brazos bajados |
| Atacantes parados mientras se entra | `basketball`: stands still | WARN: dos o más fuera, sin contar esquinas | tres jugadores clavados |
| Pase imposible: a través de un cuerpo | `ball`: PENETRATION; control del motor (0.6 m) | FAIL | defensor puesto en la línea |
| Pase imposible: demasiado rápido | `basketball`: impossible pass | WARN 15 m/s, FAIL 18 | pase de 30 m/s |
| Jugador esencial fuera de cámara | `camera` (`gev2-cam.mts check`) | FAIL | cámara desplazada (`test_gev2_qc.py`) |
| Anillos que no están en los pies | `basketball`: unstable ring | WARN: 9 cm o 10 m/s² | pies 25 cm a un lado |
| Distancia equivocada | `basketball`: foot on the line; `tactics`: event not true | FAIL | triple pisando la línea; suceso con metros falsos |
| Tiro después de la posesión | `basketball`: shot clock | FAIL | reloj de 4 s |

`python3 tools/tests/test_gev2_basketball21.py` repite la medida: 19 fallos puestos en jugadas reales y las ocho jugadas limpias (`GEV2_ANIM=carpeta1:carpeta2`).
Los límites salen de las jugadas limpias: anillos a 3.6-6.1 cm de los pies y 6.8-7.4 m/s²; ayudas bien colocadas con la cadera al 69-81 %; pases de 4.4 m/s (un globo) a 12.4.

Lo que ningún juez ve: un balón pintado dos veces por un efecto, un número escrito a mano que no es verdad, un anillo que tiembla por culpa de quien lo dibuja (el recorrido se
suaviza: mover la cadera 10 cm no lo hace temblar) y si el gesto parece natural. Eso se mira.
