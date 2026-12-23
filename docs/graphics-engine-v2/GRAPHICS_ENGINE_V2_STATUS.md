# Estado del Graphics Engine V2

Fecha: 23 de diciembre de 2026, 06:00 UTC. Base: commit `5c0d912` más la rama `gev2/w3-bench`; lo que viene de otra rama de la ola 3 la nombra (`gev2/w3-...`) y vale cuando se fusione. Las marcas `OLA3` esperan los resultados de los equipos
que todavía trabajan; las rellena quien dirige la noche.

## 1. En cinco frases
1. Hay un motor gráfico nuevo que funciona de principio a fin: de una jugada escrita en 23 líneas a un vídeo con cuerpos, balón, cámaras, efectos y rótulos.
2. **Nadie fuera de este trabajo lo ha visto todavía.** No hay jurado, no hay aprobación del propietario y no se ha hecho ningún reel completo a tamaño final. <!-- OLA3: actualizar si se exporta el showcase a tamaño final -->
3. Nada está fusionado con `main` y nada es opción por defecto: los reels de siempre siguen saliendo con el motor de siempre, sin cambios.
4. Las mejoras con número más claras son los pies (0 patinazos donde había de 6 a 14), el balón (0 errores del juez donde había de 11 a 14) y la defensa que reacciona
   (`BENCHMARK_RESULTS.md` §3b).
5. No es más rápido, los primeros planos no son fotografía y hay una lista abierta de defectos (apartado 4).

## 2. Qué significa cada palabra
- **Construido**: el código está guardado y sus pruebas automáticas pasan.
- **Medido**: hay una cifra con el comando que la repite.
- **Mirado**: alguien ha abierto imágenes reales del motor y ha escrito lo que vio. Quien miró es quien lo construyó, salvo donde se dice otra cosa.
- **Aprobado**: lo ha dicho el propietario. Hoy no hay nada en este estado.

## 3. Módulo por módulo
| Módulo | Qué hay | Construido | Medido | Mirado | Lo más importante que falta | Guía |
|---|---|---|---|---|---|---|
| Núcleo de render | escena, sombras, reflejo, enfoque, color; vista previa, producción y cine | sí | 1,08 s por fotograma con la máquina tranquila, 2,38 ocupada; vista previa 0,37; parpadeo PASS en los tres estilos definitivos con cámara quieta (`gev2/w3-fix`) | sí | medir el parpadeo con la cámara en movimiento; tarjeta gráfica | `RENDER_CORE.md` |
| Look | 11 estilos (3 definitivos), 14 luces, 10 maderas, 10 tratamientos de color | sí | todos: estilos, luces, maderas y color (`gev2/w3-fix`) | sí, las 14 luces y los 3 estilos (también para el kit) | primeros planos de los materiales, nunca dibujados; `cinematic` y `goldenHour` no separan a la defensa del suelo | `LOOK.md` |
| Jugadores | 5 cuerpos, 12 personajes, 10 equipaciones, 3 acabados | sí | triángulos, coste, piel fuera de la tela (mediana 0,2 a 0,3 %), pares de camisetas | sí | solo hombres adultos; ropa sin simular; dedos (D12). La zapatilla propia y la grada en grupos están en `gev2/w3-fix` | `ATHLETES_V2.md` |
| Movimiento | captura de movimiento real adaptada a cada jugada, pies fijos, manos, defensa que puntea | sí | 10 jugadas y 21 más que no se usaron para construir | sí | mate solo a dos manos (`gev2/w3-bodies`); en 5 de 12 jugadas nuevas algo sale peor que antes; muñecas y cadera (D19) | `MOTION_V2.md` |
| Balón | bote, pase, tiro, aro y red con física; juez | sí | 1 error en las 10 jugadas de referencia | sí | mate a una mano, tapón y robo; pases a través de un cuerpo se avisan; `gev2/w3-bodies` aparta al defensor | `BALL_V2.md` |
| Táctica | escenarios cortos, defensa que reacciona, bloqueos legales, lista de hechos por jugada | sí | 82 de 82 comprobaciones, 0 hechos rechazados | solo desde arriba y en el motor | seis preguntas para el entrenador; reglamento FIBA sin contrastar en directo | `TACTICS_V2.md` |
| Cámara | 12 encuadres que buscan solos el sitio, director automático, revisor | sí | balón y cuerpos en pantalla 100 % en el plano táctico | sí | un tercio de la imagen sigue siendo madera vacía bajo los pies (menos con `gev2/w3-sig`); pases de lado a lado, jugadores al 9 a 14 % de la altura | `CAMERA.md` |
| Efectos | 24 efectos (26 con `gev2/w3-tac`) y un director que elige | sí | error de metros y segundos dibujados: 0,006 m y 0,005 s | sí | `spacingGrid` y la decisión de esquina a esquina (D10); coste por fotograma y prueba con espectadores sin medir | `VFX.md` |
| Edición | montaje en un archivo de datos, 14 transiciones, letras dentro de la sala, exportador | sí | 0,8 s por fotograma de plano, 2,7 en transición (tamaño final con píxel a la mitad) | sí | ninguna pieza larga exportada a tamaño final | `EDIT.md` |
| Cycles | fotografía de la misma escena (portadas, congelados) | sí | 118 a 120 s por imagen de 1080x1920; clip 44 s por fotograma a 720x1280 | sí | demasiado lento para clips sin tarjeta gráfica | `CYCLES.md` |
| Control de calidad | seis jueces en un comando | sí | unos 3 s sin vídeo | sí | no juzga si algo parece natural; no aprueba nada | `CAMERA.md` |
| Kit y guía | 3 estilos, 14 luces, 14 cámaras, 4 equipaciones (una de un club inventado), 7 formatos, un montaje completo | sí | receta sin hallazgos en los controles; solo un aviso de cuerpos (D06) | sí: hojas, las dos portadas y la receta entera en borrador (9 s) | probado con dos jugadas; falta que lo use quien no lo ha construido | `GUIA_DE_USO.md` |
| Comparación con el motor antiguo | mismas jugadas, segundos y cámaras en los dos motores: ocho hojas y un vídeo antes / ahora | sí | sí; cuerpos, balón, encuadre y contraste repetidos por otra persona, iguales | <!-- OLA3: compare --> en marcha | que la mire alguien de fuera | `COMPARISON.md` |
| Piezas de muestra | SIGNATURE (17 s), CINEMATIC (17 s), TACTICAL (19 s), SHOWCASE (55 s) y ANTES / AHORA (24 s) | sí: cada una sale de una orden, en las ramas de sus equipos | normas de montaje (`--lint`) en la copia unida, 05:57 UTC: 0 hallazgos en las cuatro primeras; ANTES / AHORA, 4 avisos por transiciones demasiado seguidas | <!-- OLA3: sig, cine, tac, show, compare --> pendiente | exportarlas a tamaño final y que las mire alguien de fuera | `GUIA_DE_USO.md` §8 |

**Pruebas automáticas** de esta rama (05:29 UTC): Python 284 pasan, 1 se salta (`python3 -m pytest tools/tests -q -k gev2`, 95 s con la máquina ocupada); JavaScript 49 pasan (cámara 17, edición 15,
efectos 11, jugadores 6; comandos en `GUIA_DE_USO.md` §5). `npx tsc --noEmit -p .` en `template/`: 0 errores. La colección completa del repositorio tiene un fallo **anterior** a este trabajo:
`test_narrator.py::test_params_one_take_and_tags_only_on_change` (archivos sin tocar desde el 11 de diciembre).
Con **las ocho ramas de la ola 3 unidas** en una copia de prueba y todos los cuerpos calculados de nuevo (05:58 UTC): `tsc` 0 errores; Python **358 pasan, 2 se saltan, ninguna falla** (146 s). Hicieron falta
los arreglos de nombres de la tarea Q01; sin ellos la colección de pruebas ni arranca. <!-- OLA3: repetir en la rama unida definitiva. Commits probados: bench f64e4fe, fix ca471c6, cine b3ec480, sig 30f2596, tac 447a682, show 4d1b6f4, bodies 94323fc, compare 8127d25 -->

## 4. Defectos abiertos, con nombre
Gravedad: **A** no se puede publicar así · **B** lo nota quien entiende · **C** se puede vivir con ello. La columna "quién" dice qué equipo de la ola 3 lo tenía asignado.

| # | Dónde | Defecto | Grav. | Quién |
|---|---|---|---|---|
| D01 | todas las zapatillas | tres líneas paralelas en el lateral: parecen una marca real | A | arreglado en `gev2/w3-fix`: zapatilla propia y hojas de la guía rehechas <!-- OLA3: borrar la fila al fusionar --> |
| D02 | `gev2-spain` 2,37 s | mano de X1 dentro del tronco de O1 | A | bodies: arreglado en `gev2/w3-bodies` (`d9df7ed`) <!-- OLA3: probado a las 05:32 unido a esta rama, sin FAIL en las cinco jugadas; borrar la fila al fusionar --> |
| D03 | `gev2-spain` 5,98 s | mano de X3 dentro de O5 en la finalización | A | bodies: arreglado en `gev2/w3-bodies` (`d9df7ed`) <!-- OLA3: probado a las 05:32 unido a esta rama, sin FAIL en las cinco jugadas; borrar la fila al fusionar --> |
| D04 | `gev2-spain` 1,95 s | dos zapatillas se tocan | C | arreglado en `gev2/w3-bodies` (`608bd39`) <!-- OLA3: borrar la fila al fusionar --> |
| D05 | `gev2-zone23` 5,38 s | mano de X3 dentro de O1 durante 0,28 s | A | bodies: arreglado en `gev2/w3-bodies` (`d9df7ed`) <!-- OLA3: probado a las 05:32 unido a esta rama, sin FAIL en las cinco jugadas; borrar la fila al fusionar --> |
| D06 | defensor que choca con un bloqueo | al girar, su mano o su antebrazo cruza el tronco del bloqueador unos 0,1 s (hasta 17 cm). En el ejemplo del kit se evitó moviendo el sitio del bloqueo; queda un aviso: 10 cm, 0,05 s, a los 2,47 s | B | bodies: su rama ya aparta manos y pies, no los muslos <!-- OLA3: la primera versión del ejemplo pasa de 3 FAIL a 1 (muslo, 11 cm, 0,08 s); la del kit sigue sin FAIL --> |
| D07 | plano táctico | madera vacía bajo el último pie: 34 a 42 % de la imagen | B | sig: mejor, no resuelto, 29 a 36 % en `gev2/w3-sig`; el centro de la acción baja del 46 al 51 % <!-- OLA3: quitar las cifras viejas al fusionar --> |
| D08 | grada | filas de muñecos iguales en cuanto no están desenfocadas | B | fix: en `gev2/w3-fix` van en grupos, con nueve posturas; muy de cerca siguen siendo muñecos <!-- OLA3: bajar a C al fusionar --> |
| D09 | finalizaciones | la bandeja usa la mano del motor antiguo, no la mano lejos del defensor; no hay mate | B | bodies: en `gev2/w3-bodies`, mano de fuera según el lado del campo (no según el defensor) y mate a dos manos; a una mano sigue sin haber <!-- OLA3 --> |
| D10 | `breakdownChain`, árbol de decisión de esquina a esquina, `spacingGrid` | palabras que chocan, opciones fuera de la pantalla, cuadrícula que no lee | B | tac: en `gev2/w3-tac` las palabras buscan sitio y la decisión lejana se cuenta viajando con el tiempo parado; `spacingGrid` sigue igual <!-- OLA3 --> |
| D11 | `tri3-help`, `v4-horns-twist` | mano en la cabeza del que puntea; balón 10 cm dentro del propio muslo | B | nadie |
| D12 | dedos | al botar, la mano parece una garra de cerca; uñas pintadas | C | nadie |
| D13 | balón sobre madera | contraste flojo sin color (9,5 y 6,1; hace falta 12,5) y para daltónicos en `signatureV2` y `cinematic3d` | C | nadie |
| D14 | `cinematic3d` | no sirve para explicar: parte del contorno de la defensa se pierde en el suelo oscuro | C | por diseño: usar `tacticalPro` |
| D15 | cancha `rules: "nba"` | cambia solo las líneas, no el tamaño | C | nadie |
| D16 | exportador | `--plan` deja una carpeta `.frames`; la siguiente exportación con ese nombre se para con el código 4 | C | show; en la guía está el remedio <!-- OLA3: arreglado en la rama `gev2/w3-show` (al cambiar el montaje solo repite los fotogramas afectados); al fusionarla, borrar D16 y la primera fila de `GUIA_DE_USO.md` §7, y contar allí `--step 14` (hoja) y `--step 2` (medio borrador) --> |
| D17 | `gev2-vfx.mts direct` | no lee `GEV2_ANIM`; hay que pasar `--anims` | C | tac; en la guía está el remedio |
| D18 | planos cercanos en `signatureV2` | camisetas y balón destacan menos que en el motor antiguo (28 / 40 / 51 frente a 49 / 55 / 62; bandeja delante de la valla: ataque 8). El azul del ataque se acerca al azul de la zona, la valla y la grada | B | nadie; remedio de hoy: ataque de blanco (guía §3) |
| D19 | muñecas y cadera | más bruscas que en el motor antiguo: muñecas 1,4 a 3,3 veces según la jugada; el golpe más fuerte de la cadera sube en cuatro de cinco (`motion/slide.py`: `wrist_jerk`, `pelvis_acc_max`). Parte es normal, antes los brazos colgaban quietos; falta mirarlo a velocidad real | B | nadie |
| D20 | empaquetador | si existe `/tmp/gev2/athletes`, sustituye sin avisar a los jugadores del repositorio | C | nadie; en la guía está el remedio |
| D21 | Cycles, zapatilla nueva | el adorno sale siempre dorado; en el motor toma el color de la equipación (`shoeAccent`) | C | nadie; solo se nota en equipaciones de club |

Arreglado durante este trabajo: las imágenes de Cycles se paraban con los 12 personajes actuales, y después salían sin pelo y con gafas negras; las pruebas del motor nuevo y las del
laboratorio no podían correr juntas; dos jugadas antiguas salían distintas al rehacer los cuerpos desde cero; la jugada de ejemplo tenía tres cuerpos que se atravesaban.

## 5. Lo que no se ha hecho nunca (para no suponerlo)
- Exportar un reel entero a 1080x1920 con el motor nuevo y contar el tiempo real. <!-- OLA3 -->
- Unirlo a la voz, a los subtítulos sincronizados, al diseño de sonido y a la versión modificada de prueba. El formato admite pistas de audio; la cadena actual no se ha conectado.
- Una prueba con espectadores, ni siquiera de una sola imagen.
- Un entrenador mirando las cinco jugadas.
- Probar otra máquina, una tarjeta gráfica o Unreal Engine.
- Montar una jugada larga. Los cuerpos se han calculado y medido hasta 25 s (`z23-main`); los montajes de esta noche usan jugadas de 6 a 10 s.

## 6. Dónde está cada cosa
| Qué | Dónde |
|---|---|
| Motor (código) | `template/src/gev2/` |
| Herramientas | `tools/gev2/`, `template/scripts/gev2-*` |
| Jugadas y sus hechos | `template/tactical/plays/gev2-*.json` y `.intel.json` |
| Archivos listos para usar | `docs/graphics-engine-v2/kit/` |
| Cómo se hace un reel | `GUIA_DE_USO.md` |
| De dónde venimos | `BENCHMARK_RESULTS.md` |
| Qué se probó y qué falló | `EXPERIMENT_LOG.md` (237 pruebas) |
| Qué toca ahora | `ACTIVE_TASK_QUEUE.md` y `NEXT_ACTIONS.md` |
| Cuerpos calculados | **fuera del repositorio**, `$GEV2_ANIM/<jugada>.anim.json`; se rehacen con `tools/gev2/bodies.py` en unos 8 s por jugada; con el mismo código salen idénticas byte a byte (comprobado en las diez de referencia, 71 s) |
