# Estado del Graphics Engine V2.1

Fecha: 23 de diciembre de 2026. Rama `claude/project-thread-ea4muq` (borrador PR #24). Punto de restauración de la V2: etiqueta `gev2-v2.0`.
Encargo del propietario: "Operation Graphics Engine V2.1", realismo, biomecánica y gráficos de cine sobre lo que ya funcionaba. Nada está en `main`, nada se ha publicado y **nada está aprobado**.

La V2.1 no sustituye a la V2: cambia cuerpos, manos, telas, piel, luz, cámaras y gráficos dentro del mismo motor. Los estilos de la V2 siguen existiendo con su nombre. Las películas de la V2 no se han tocado.

## 1. Qué hay de nuevo, en una tabla

| Parte | V2 | V2.1 | Dónde se lee |
|---|---|---|---|
| Fallos de movimiento que encuentra el juez (tres jugadas de la comparación) | 35 | 7 | `tools/gev2/motion/behaviour.py` |
| Muñeca al botar (mediana) | 66° | 15° | `EXPERIMENT_LOG_V21.md`, grupo Bote |
| Hueco entre palma y balón antes del pase (peor caso) | 8,0 cm | 0,2 cm | igual |
| El balón toca el suelo al botar | quedaba 1,8 a 4,7 cm por encima | 0,0 cm | `BALL_V2.md` |
| Giro del balón al botar (95 %) | 1.615 a 2.057 °/s | 263 a 376 °/s | `BALL_V2.md` |
| Red | tubos que no se abrían | cuello de 20,8 cm que se abre a 24,9 con el paso del balón | `BALL_V2.md` |
| Tiro | a dos manos, codos en rombo | una mano y una guía, tres estilos | `MOTION_V2.md` |
| Mate: lo que sube el cuerpo | 0,91 m | 0,78 m (el objetivo era 0,65 a 0,75) | grupo Tiro y mate |
| Jugadores que se mueven a la vez como un coro (1 = todos iguales), jugadas de las películas | 0,85 | 0,44 | `compare_numbers.py` |
| Trozos de movimiento copiados | 8,9 % | 4,2 % | igual |
| Defensor del tirador de la esquina, al soltar | 1,86 m | 2,83 m (triple abierto de verdad) | `gev2-rotation-b` |
| Bajo del pantalón y de la camiseta | rígido | simulado: se queda atrás en la zancada, sube 3,9 a 4,8 cm en la caída del mate y vuelve a 1,4 cm en 0,13 s | `ATHLETES_V2.md` |
| Cámaras | 14 encuadres | 24, con revisor de continuidad (eje, saltos, balón, hombre libre) | `CAMERA.md` |
| Luz | 15 | 17: doce esquemas comparados en la misma escena y dos elegidos, `socialV21` y `tacticalV21` | `LOOK.md` |
| Una jugada nueva | varias órdenes y un montaje a mano | un archivo y una orden: `tools/gev2/play21.py` | `kit/JUGADA.md` |

Los dos perfiles que pedía el encargo:
- **A, Cinematic Social** = estilo `socialV21`: caras legibles, público en calma, reflejo contenido, luz que sigue la jugada.
- **B, Tactical Professional** = estilo `tacticalV21`: la misma física y los mismos cuerpos, sala visible y tranquila, cámara desde el lado fuerte.

## 2. Donde la V2 sigue siendo mejor
Medido con las mismas herramientas; no se ha escondido nada.

| Qué | V2 | V2.1 |
|---|---|---|
| Pie apoyado que resbala, peor caso | 1,1 cm | 2,5 cm (2,0 en las jugadas de las películas) |
| Palma que se desliza sobre el balón después de recibir (95 %) | 3,0 m/s | 3,5 m/s (3,0 en las jugadas de las películas) |
| Salto de la mano en un fotograma al recibir, peor caso | 3,1 | 5,6 |
| Muñeca antes de tirar (mediana) | 39° | 45° |
| `gev2-spain` y `gev2-spain-dunk` (jugadas antiguas rehechas): un muslo del bloqueador dentro del muslo del defensor | no pasaba | 13 y 14 cm durante 0,08 s |
| Coro de movimientos en dos jugadas antiguas rehechas (`gev2-iso`, `gev2-rotation`) | 0,32 y 0,46 | 0,53 y 0,54 |

Regla del propietario: si la V2 gana en algo, se conserva la solución anterior. Aquí no se ha podido conservar porque el cambio que empeora la cifra es el mismo que arregla otra mayor (por ejemplo, los pasos reales del pívot al ir
a por el globo); queda como trabajo pendiente, no como mejora.

## 3. Defectos abiertos, con nombre
Gravedad: **A** no se puede publicar así · **B** lo nota quien entiende · **C** se puede vivir con ello.

| # | Dónde | Defecto | Grav. |
|---|---|---|---|
| E01 | cuerpos | quedan saltitos de 0,08 a 0,20 s sin ningún pie en el suelo: 5 en `gev2-rotation-b`, 2 en `gev2-iso`, 3 en `gev2-rotation` | B |
| E02 | mate | O5 llega con el cuerpo encogido y las muñecas dobladas (54 a 57°) antes de machacar | B |
| E03 | bloqueo | el antebrazo del bloqueador entra 8 cm en el brazo del defensor dos veces, 0,07 s cada una (`gev2-spain-dunk-b` 2,60 y 2,82 s). No se aprecia en el plano de la película | C |
| E04 | defensor superado | al que ganan en el uno contra uno le falta clavar el pie de fuera y un primer paso explosivo | B |
| E05 | jugadas antiguas | `gev2-spain`, `gev2-spain-dunk`, `gev2-hammer`, `gev2-zone23` se han rehecho con el motor nuevo y conservan fallos (globo cogido 3 cm bajo, saltitos, un muslo que atraviesa otro 0,08 s en las dos de Spain, un error de balón en zone23). Para películas nuevas, usar las versiones `-b` | B |
| E06 | caras | nariz y labios de tres personajes se parecen; no hay dientes; las barbas cerradas son una masa oscura en sombra | C |
| E07 | público | de cerca y nítido siguen siendo muñecos: hay que dejarlo desenfocado | C |
| E08 | plano táctico | entre el 27 y el 35 % de la imagen es suelo vacío bajo los pies | B |
| E09 | biblioteca de movimiento | no hay ni un cierre al tirador capturado: las piernas de ayudas y cierres son calculadas. Es lo que más limita la naturalidad de la defensa | B |
| E10 | piel clara | dorsales 7 y 11 quedan algo pálidos | C |
| E11 | `play21.py` | con una jugada de 12 s el montaje automático pasa rótulos cerca de un jugador; revisar siempre la hoja antes de dibujar | C |

Trece pruebas en rojo que se dejan en rojo a propósito (son defectos reales de jugadas antiguas, no errores de la prueba): `screens::test_the_lob_goes_over_the_defender_and_is_caught_high` (`gev2-spain`, `gev2-spain-dunk`),
`closeup::test_no_arm_goes_through_a_body_in_the_plays` (las mismas dos),
`guard::test_the_defence_of_the_plays` (`gev2-rotation`, `gev2-hammer`, `gev2-iso`) y `test_the_judge_sees_a_tired_defence`, `bodies::test_no_body_through_a_body` (`gev2-spain`, dos casos), `bodies::test_the_handler_probes_low` (`gev2-rotation`),
`contact21::test_a_screen_has_weight[O2-X5-3.08]` y `tactical::test_no_line_of_the_floor_runs_through_the_words` (la receta antigua de Tactical Pro, no la nueva: con los cuerpos rehechos, una línea
del suelo pasa por detrás de un subtítulo el 16 % del tiempo y el límite es 12). No se ha saltado, desactivado ni ampliado el margen de ninguna para conseguir un verde.

## 4. Cómo se usa
```bash
# una jugada nueva, de principio a fin
python3 tools/gev2/play21.py docs/graphics-engine-v2/kit/jugada.json --out /tmp/mi-jugada --until play     # segundos: la jugada y los jueces
python3 tools/gev2/play21.py docs/graphics-engine-v2/kit/jugada.json --out /tmp/mi-jugada --draft          # borrador pequeño
python3 tools/gev2/play21.py docs/graphics-engine-v2/kit/jugada.json --out /tmp/mi-jugada --final          # 1080x1920
# comparar dos motores: misma jugada, misma cámara, mismo segundo
python3 tools/gev2/pieces/bench21.py --style before --out before.json      # V2
python3 tools/gev2/pieces/bench21.py --style after  --out after.json       # V2.1
python3 tools/gev2/compare_film.py spec.json comparacion.mp4               # las dos, lado a lado, con las cifras
```
- Cómo se describe una jugada: `kit/JUGADA.md`. Qué mira cada juez: `kit/JUECES.md`.
- Qué se probó y qué se descartó: `EXPERIMENT_LOG_V21.md` (390 pruebas). Leerlo antes de repetir una idea.
- Pilas de luces, cámaras y estilos: `kit/`.

## 5. Coste de una jugada nueva
Medido en esta máquina (4 procesadores, sin tarjeta gráfica).

| Paso | Tiempo |
|---|---|
| jugada y jueces (`--until play`) | 3 a 6 s |
| cuerpos (se calculan una vez) | 24 a 104 s |
| montaje y control del montaje | 17 a 75 s |
| dibujo a 1080x1920 | 1,0 a 1,5 s por fotograma, más unos 11 s de arranque por tramo. En igualdad de condiciones cuesta lo mismo que la V2: 3,92 s de procesador por fotograma frente a 4,11 (mediana) |

**Los tres perfiles**, el mismo momento con los diez jugadores (`compare_numbers.py tiers` con los estilos de la V2.1; memoria del navegador entero, tamaño con los ajustes `reel`):

| Perfil | Estilo y nivel | Tamaño | s por fotograma | Memoria | MB por segundo de vídeo |
|---|---|---|---|---|---|
| Preview | `socialV21`, `DEVELOPMENT` | 540x960 | 0,36 | 2,6 GB | 0,53 |
| Production, reels | `socialV21`, `PRODUCTION` | 1080x1920 | 1,33 | 3,2 GB | 1,75 |
| Production, táctico | `tacticalV21`, `PRODUCTION` | 1080x1920 | 1,30 | 3,2 GB | 1,58 |
| Cinematic | `socialV21`, `CINEMATIC_GL` | 1080x1920 | 14,11 | 3,3 GB | 1,58 |

Los tres últimos se midieron con otros programas en marcha (carga 5 a 6 en 4 procesadores): son cifras prudentes. Memoria de tarjeta gráfica: no medible, no hay.

**Esfuerzo alto o bajo, la misma orden de entrenador** ("dos contra uno sobre el balón, continuación corta, triple de esquina"), dos agentes sin contacto entre sí:

| | Esfuerzo máximo | Esfuerzo bajo |
|---|---|---|
| Comprobaciones superadas | 8 de 8 | 8 de 8 |
| Errores de balón, cuerpos atravesados | 0 y 0 | 0 y 0 |
| Distancia del defensor al tirador | 5,59 m | 3,62 m |
| Pase más justo: hueco hasta un defensor | 0,57 m | 0,30 m |
| Tiempo | 38,2 min | 37,3 min |
| Consumo que declara la herramienta | 174.762 tokens | 282.195 tokens |
| Versiones de la jugada probadas | unas 500 | unas 190 |
| Fotogramas reales mirados | 0 | 10 |

Los dos llegaron a una jugada válida y los dos se atascaron en el mismo fallo del kit, ya corregido. El esfuerzo bajo alcanza la misma nota, con un pase más justo y el tirador menos libre, pero **no consumió menos**: gastó un 61 % más de
tokens, en parte porque miró diez fotogramas reales. Conclusión: bajar el esfuerzo no ha demostrado ahorrar. Lo que ahorra es el archivo de jugada con sus jueces, que evita tocar el motor. Una sola prueba por lado: es un indicio, no una ley.

## 6. Lo que no se ha hecho nunca (para no suponerlo)
- Verla una persona en movimiento y escuchar el sonido. Una IA mira fotogramas, también seguidos.
- Que la revise un entrenador.
- Puntuarla un jurado que no la haya construido: tres agentes empezaron y el límite semanal del plan los cortó sin notas (`BENCHMARK_RESULTS.md` §6).
- Dibujar con tarjeta gráfica o en Unreal: el PC del propietario no estaba conectado durante la sesión.
- Voz, subtítulos sincronizados y versión modificada de prueba sobre este motor.

## 7. Las películas y lo que dicen sus jueces
`tools/gev2/qc/run.py` con el vídeo final, sonoridad con ffmpeg (EBU R128) y destellos con `flash.py`. Un aviso no se borra: se explica.

| Película | Duración | Fallos | Avisos | Sonido | Destellos |
|---|---|---|---|---|---|
| Signature Realism | 16,2 s | 1 | 10 | -14,1 LUFS, pico -1,3 dBTP | bien |
| Tactical Pro | 18,8 s | 0 | 10 | -14,1 LUFS, pico -2,0 dBTP | bien |
| Motion and Ball Test | 35,2 s | 0 | 15 | -14,0 LUFS, pico -1,5 dBTP | bien |
| Realism Showcase | 50,3 s | 2 | 49 | -14,1 LUFS, pico -1,4 dBTP | bien |
| Antes y después | 36,5 s | no se pasa: son dos películas ya juzgadas | | -14,1 LUFS, pico -2,0 dBTP | bien |

Los tres fallos son reales y se han mirado en la imagen:
- Signature, 6,0 s: el balón está fuera de la imagen el 39 % de la repetición del bloqueo. Es a propósito: el plano enseña el bloqueo ciego, no el balón.
- Showcase, 19,0 s: la mano que bota roza el borde izquierdo un instante.
- Showcase, 24,4 s: la suela de X2 baja 10 cm del suelo durante 0,07 s en la jugada antigua `gev2-hammer`. X2 está fuera de la imagen en ese momento.

Ninguno es de baloncesto (`basketball` da 0 y 0 en las cuatro). Las cuatro siguen siendo **candidatas sin aprobar**: falta que una persona las vea en movimiento.
