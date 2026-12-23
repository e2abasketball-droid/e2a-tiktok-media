# Cola de trabajo del Graphics Engine V2

Actualizada: 23 de diciembre de 2026. El estado de cada módulo y los defectos con su número (D01...) están en `GRAPHICS_ENGINE_V2_STATUS.md`; las decisiones del propietario, en `NEXT_ACTIONS.md`.

**Cómo se usa.** Se trabaja de arriba abajo. Una tarea se cierra cuando se cumple "terminado cuando", no cuando el código compila. Quien cierra una tarea añade una fila a `EXPERIMENT_LOG.md`
si probó algo que otra persona podría volver a probar.
**Prioridades.** P0: sin esto no se puede enseñar ni usar. P1: se nota en cada vídeo. P2: mejora clara. P3: investigación.

## En marcha: ola 3 (esta noche, hasta las 06:15 UTC)
| Equipo | Entrega | Estado |
|---|---|---|
| sig | pieza SIGNATURE (`gev2-spain`), receta para cualquier jugada, encuadre más bajo | <!-- OLA3 --> |
| cine | pieza CINEMATIC (`gev2-iso`), luces de la casa por foco | <!-- OLA3 --> |
| tac | pieza TACTICAL (`gev2-rotation`), arreglo de tres efectos | <!-- OLA3 --> |
| show | `E2A_GRAPHICS_ENGINE_V2_SHOWCASE_V001` | <!-- OLA3 --> |
| bodies | `gev2-lineup`, mate `gev2-spain-dunk`, finalizaciones, contactos | <!-- OLA3 --> |
| fix | zapatilla propia, primeros planos, grada, pruebas de look que faltaban | <!-- OLA3 --> |
| compare | `COMPARISON.md`, vídeo antes / ahora | <!-- OLA3 --> |
| bench | punto de partida, registro de pruebas, guía, kit, estado, cola | hecho |

## P0. Antes de enseñarlo a nadie de fuera o de usarlo
| # | Tarea | Por qué | Terminado cuando |
|---|---|---|---|
| Q01 | Unir las ramas de la ola 3 y repetir pruebas, compilación y hojas. Dos módulos se llaman igual en dos carpetas (`common`, `states`): se importan con nombre completo (`gev2.ball.common`), lo vigila `test_gev2_imports.py`. Después de unir: `bodies.py --all`, `lineup.py --formation both` y empaquetar otra vez <!-- OLA3: `/tmp/gev2/out/bench/merge_wave3.sh` une y resuelve los tres choques conocidos; después, `/tmp/gev2/out/bench/after_merge.py` corrige los nombres cortos. Probado con las ocho ramas a las 05:43 --> | ocho ramas tocan el mismo motor | `pytest -k gev2` y `tsc` en verde en la rama unida; una hoja nueva de cada pieza mirada |
| Q02 | Jurado a ciegas con la escala de `BENCHMARK_RESULTS.md`. Antes: una hoja sin nombres y en orden al azar, con la clave en un archivo aparte (`compare.py` siempre pone lo viejo encima) | hoy la única nota es la del motor antiguo | dos personas que no construyeron nada han puntuado los 16 criterios; la media está escrita |
| Q03 | Quitar las tres rayas de todas las imágenes que se ven (D01; la zapatilla nueva ya está en `gev2/w3-fix`) | parece la marca de otro | ninguna imagen de la guía, de las piezas ni de las hojas de `COMPARISON.md` las lleva (las hojas de las 05:13 todavía sí; en `edit/world_type.jpg` están difuminadas: `edit_sheets.py world` la dibuja otra vez) |
| Q04 | Cuerpos que se atraviesan: D02 a D05 están arreglados en `gev2/w3-bodies`; queda el muslo o el brazo del defensor bloqueado cuando gira (D06) | se ve en un plano corto | `tools/gev2/qc/run.py` sin FAIL de cuerpos en cada pieza |
| Q05 | Una exportación completa a 1080x1920 | nunca se ha hecho; el tiempo real es una estimación | vídeo final con `out.mp4.report.json`, minutos apuntados en la guía, `flash.py` y `qc/run.py --video` en PASS |
| Q06 | Parpadeo con la cámara en movimiento | es lo que más barato parece. Con la cámara quieta los tres estilos definitivos ya pasan (0,27 a 0,35 %, `gev2/w3-fix`); en movimiento solo se ha mirado la grada, en un barrido de 12 fotogramas | un clip de cada estilo, con cámara que se mueve, mirado a tamaño final |
| Q07 | Un entrenador responde a las seis preguntas de baloncesto | el motor mide metros, no criterio | respuestas escritas en `TACTICS_V2.md` §8 y jugadas corregidas |

## P1. Se nota en cada vídeo
| # | Tarea | Por qué | Terminado cuando |
|---|---|---|---|
| Q08 | Unir el motor a la cadena de producción: voz continua, subtítulos blancos sincronizados, diseño de sonido, versión modificada de prueba, portada, control final | hoy el motor da imagen; un reel de E2A es bastante más | un reel piloto pasa los controles de `CLAUDE.md` §5 de principio a fin |
| Q09 | Encuadre táctico: menos madera vacía (D07) y pases de lado a lado | en el móvil cada centímetro cuenta; `gev2/w3-sig` la baja de 34 a 42 % a 29 a 36 % | `$CAM balance --style signature`: por debajo del 30 % en las cinco jugadas, sin avisos nuevos |
| Q10 | Manos: dedos que siguen el balón, mano de la bandeja elegida según el defensor (D09, D12) | es lo que se mira en un plano corto | tira de ocho momentos mirada; juez del balón sin errores nuevos |
| Q11 | Contactos en los bloqueos: el defensor bloqueado nota el golpe | el cuerpo rodea, pero no hay fuerza | se ve en `screenDetail` y los jueces siguen en verde |
| Q12 | Público que aguante un plano cercano (D08): ya va en grupos y con nueve posturas en `gev2/w3-fix` | de cerca siguen siendo muñecos | plano a nivel de pista mirado por alguien de fuera sin que lo señale |
| Q13 | Efectos flojos (D10): `spacingGrid`; `breakdownChain` y la decisión lejana ya tienen otra solución en `gev2/w3-tac` | son los que más enseñan | sin palabras encimadas ni opciones fuera de pantalla en las cinco jugadas |
| Q14 | Biblioteca de escenarios: cambio (con desajuste), salida dura y continuación corta, bloqueo indirecto con sus lecturas | solo hay cinco jugadas más el ejemplo | cada una: 13/13, `expect` en PASS, cuerpos sin error, hoja mirada |
| Q27 | Camisetas y balón que destaquen en planos cercanos (D18) | es peor que en el motor actual, medido | `python3 tools/gev2/compare_numbers.py pictures light-close dribble crossover screen closeout shot finish` iguala 49 / 55 / 62, o el jurado no nota diferencia |
| Q28 | Muñecas y cadera menos bruscas (D19) | en los números es peor que antes | un clip a velocidad real mirado por alguien de fuera; si se nota, bajan `wrist_jerk` y `pelvis_acc_max` en las cinco jugadas sin perder la mano arriba al puntear |

## P2. Mejora clara
| # | Tarea | Terminado cuando |
|---|---|---|
| Q15 | Primeros planos de los materiales (madera, pintura, cristal, cuero, tela, piel): nunca se han dibujado. Las cifras de luces, color, maderas y estilos ya están (`gev2/w3-fix`) | `sheets.py materials` dibujado y mirado; filas MAT del registro con lo que se vio |
| Q16 | Mate a una mano, tapón, palmeo y robo como estados del balón (el mate a dos manos está en `gev2/w3-bodies`) | cada uno con una prueba sintética y una jugada mirada |
| Q17 | Tiros y bandejas de captura real (clips 124_05, 124_06, 06_14, 06_15) | hoja antes / después; jueces iguales o mejores |
| Q18 | Fotografía (Cycles) como fondo del congelado dentro de la edición, con los gráficos encima | un congelado de 2 s en una pieza |
| Q19 | Coste por fotograma de la capa de efectos y de la grada | cifra en `VFX.md` y `LOOK.md`, máquina tranquila |
| Q20 | Comprobar en pruebas que `kit/*.json` sigue funcionando cuando cambie el motor | ya hay siete pruebas; añadir una imagen de referencia por estilo |
| Q21 | Avisar cuando un montaje junta dos equipaciones que se confunden | regla en el revisor, con prueba |

## P3. Investigación
| # | Tarea | Qué se quiere saber |
|---|---|---|
| Q22 | Cycles con tarjeta gráfica | si un clip de 2 s baja de 20 s por fotograma (hoy 44 a 720x1280) |
| Q23 | Simulación de tela por jugada | si se nota en un móvil lo que cuesta |
| Q24 | Cuerpos de mujer y de jóvenes | hoy solo hay hombres adultos |
| Q25 | Unreal Engine, un jugador, un clip, un archivo | solo si Q22 no basta; ver `NEXT_ACTIONS.md` §4 |
| Q26 | Luz del suelo y la grada calculada una vez con Cycles y usada en tiempo real | más realismo sin coste por fotograma |

## No hacer (ya decidido o ya probado)
- No fusionar con `main` ni cambiar valores por defecto sin el propietario.
- No volver a probar lo descartado en `EXPERIMENT_LOG.md` (58 filas) sin una idea nueva escrita.
- No usar Alembic para pasar animaciones a otro programa (2.181 MB por clip) ni Cycles para clips largos.
- No buscar un número mejor cambiando el límite de un juez.
