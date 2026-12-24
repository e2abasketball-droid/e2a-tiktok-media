# Cola de trabajo del Graphics Engine V2

> La cola de la **V2.1** está en `NEXT_ACTIONS.md` §6. Lo de abajo es la cola tal como quedó al cerrar la V2.

Actualizada: 23 de diciembre de 2026, al cerrar la sesión de diez horas. El estado de cada módulo y los defectos con su número (D07...) están en `GRAPHICS_ENGINE_V2_STATUS.md`; las decisiones del propietario, en `NEXT_ACTIONS.md`.

**Cómo se usa.** Se trabaja de arriba abajo. Una tarea se cierra cuando se cumple "terminado cuando", no cuando el código compila. Quien cierra una tarea añade una fila a `EXPERIMENT_LOG.md`
si probó algo que otra persona podría volver a probar.
**Prioridades.** P0: sin esto no se puede enseñar fuera ni usar. P1: se nota en cada vídeo. P2: mejora clara. P3: investigación.

## Hecho en esta sesión
| # | Tarea | Resultado |
|---|---|---|
| Q01 | Unir las ramas y repetir pruebas, compilación y hojas | cuatro rondas unidas; 434 pruebas de Python en verde, `tsc` 0 errores, hojas de las seis piezas miradas |
| Q02 | Jurado a ciegas | hecho con tres agentes de IA que no construyeron nada (`BENCHMARK_RESULTS.md` §2b). **Falta el jurado de personas**: Q29 |
| Q03 | Zapatilla sin rayas de otra marca | en todas las piezas y en las hojas nuevas |
| Q04 | Cuerpos que se atraviesan | 0 fotogramas en las jugadas del motor |
| Q05 | Exportación completa a 1080x1920 | seis películas; tiempos en `BENCHMARK_RESULTS.md` §4 |
| Q06 | Parpadeo con la cámara en movimiento | `flash.py` y `qc/run.py --video` sobre las películas terminadas, más fotogramas seguidos mirados |
| Q11 | Contacto en los bloqueos | el defensor choca, se dobla y rodea; troncos a menos de 1,5 cm |
| Q12 | Público en grupos | nueve posturas; de cerca sigue siendo simple (D08) |
| Q15 | Primeros planos de los materiales | hoja `04_materiales` |
| Q31 | Repetir solo los fotogramas de una jugada cuyos cuerpos han cambiado | `redraw.py` compara los cuerpos viejos y los nuevos en cada plano y borra solo los fotogramas que cambian más de 3 píxeles; hay que llamarlo a mano (guía §7) |
| Q35 | Errores del jurado que contradecían el texto o el baloncesto | siete corregidos en las V002, con pruebas automáticas (`EXPERIMENT_LOG.md`, filas CAM-31, MOV-48 a MOV-50, TRN-17 y TRN-18, más el marcador de posesión de Signature V2) |

## P0. Antes de enseñarlo fuera o de usarlo
| # | Tarea | Por qué | Terminado cuando |
|---|---|---|---|
| Q29 | El propietario mira las seis películas en un móvil, con sonido | nadie las ha visto en movimiento ni las ha oído | respuestas a `NEXT_ACTIONS.md` §1 |
| Q07 | Un entrenador responde a las seis preguntas de baloncesto | el motor mide metros, no criterio | respuestas escritas en `TACTICS_V2.md` §8 y jugadas corregidas |
| Q08 | Reel piloto (`PILOT_SPAIN.md`): unir el motor a la cadena de producción (voz continua, subtítulos blancos sincronizados, diseño de sonido, versión modificada de prueba, portada, control final) | hoy el motor da imagen; un reel de E2A es bastante más | un piloto pasa los controles de `CLAUDE.md` §5 de principio a fin, sin publicar |

## P1. Se nota en cada vídeo
| # | Tarea | Por qué | Terminado cuando |
|---|---|---|---|
| Q32 | Defensa más natural (D31, D26): manos arriba cuando el pase va al lado, ajustes pequeños de los que están lejos, menos poses repetidas | es lo único en lo que el jurado prefiere el motor antiguo frente a los tres | un jurado nuevo con `jury.py` da a los tres al menos 6,7, y un entrenador ha mirado las cinco jugadas |
| Q33 | Arranques y zancadas de defensa (D27) | se ve en el primer segundo, donde se decide si alguien se queda | tira de doce momentos mirada; ninguna zancada de más de 1,2 m con los dos pies en el suelo |
| Q34 | Plano corto del bloqueo con balón o continuación a la vista (D28) | sin ellos no se sabe por qué importa el choque | el revisor de cámara da balón o jugador que continúa en pantalla el 100 % del plano |
| Q09 | Encuadre táctico: menos madera vacía (D07) y pases de lado a lado | en el móvil cada centímetro cuenta; hoy 32 a 33 % | `$CAM balance --style signature`: por debajo del 25 % en las cinco jugadas, sin avisos nuevos |
| Q27 | Camisetas y balón que destaquen en planos cercanos (D18) | es peor que en el motor actual, medido | `compare_numbers.py pictures` en planos cercanos iguala 49 / 55 / 62 |
| Q28 | Muñecas menos bruscas (D19) | en los números es peor que antes | baja `wrist_jerk` en las cinco jugadas sin perder la mano arriba al puntear |
| Q10 | Manos: mano de la bandeja elegida según el defensor (D09) | es lo que se mira en un plano corto | tira de ocho momentos mirada; juez del balón sin errores nuevos |
| Q14 | Biblioteca de escenarios: cambio (con desajuste), salida dura y continuación corta, bloqueo indirecto con sus lecturas | solo hay cinco jugadas más el ejemplo | cada una: 13/13, `expect` en PASS, cuerpos sin error, hoja mirada |
| Q30 | Después de la jugada: que nadie se quede quieto (D22) | el cierre es donde se congela la imagen | 0 s de jugador quieto en el último segundo de cada pieza |

## P2. Mejora clara
| # | Tarea | Terminado cuando |
|---|---|---|
| Q13 | `spacingGrid` legible (D10) | una hoja a 360 px en la que se cuentan los metros sin ayuda |
| Q16 | Mate a una mano, tapón, palmeo y robo como estados del balón | cada uno con una prueba sintética y una jugada mirada |
| Q17 | Tiros y bandejas de captura real (clips 124_05, 124_06, 06_14, 06_15) | hoja antes / después; jueces iguales o mejores |
| Q18 | Fotografía (Cycles) como fondo del congelado dentro de la edición, con los gráficos encima | un congelado de 2 s en una pieza |
| Q19 | Coste por fotograma de la capa de efectos, de la grada y de la ropa nueva | cifra en `VFX.md` y `LOOK.md`, máquina tranquila |
| Q20 | Comprobar en pruebas que `kit/*.json` sigue funcionando cuando cambie el motor | ya hay siete pruebas; añadir una imagen de referencia por estilo |
| Q21 | Avisar cuando un montaje junta dos equipaciones que se confunden | regla en el revisor, con prueba |
| Q36 | Showcase, antes / ahora y estilos con los cuerpos corregidos | `redraw.py` y exportación de los tres; ninguna punta de zapatilla doblada en el aire |

## P3. Investigación
| # | Tarea | Qué se quiere saber |
|---|---|---|
| Q22 | Este motor y Cycles con tarjeta gráfica | si un fotograma de reel baja de 1,41 s a menos de 0,4 con la misma imagen, y si un clip de Cycles de 2 s baja de 20 s por fotograma (hoy 44 a 720x1280) |
| Q23 | Simulación de tela por jugada | si se nota en un móvil lo que cuesta |
| Q24 | Cuerpos de mujer y de jóvenes | hoy solo hay hombres adultos |
| Q25 | Unreal Engine, un jugador, un clip, un archivo | solo si Q22 no basta; ver `NEXT_ACTIONS.md` §4 |
| Q26 | Luz del suelo y la grada calculada una vez con Cycles y usada en tiempo real | más realismo sin coste por fotograma |

## No hacer (ya decidido o ya probado)
- No fusionar con `main` ni cambiar valores por defecto sin el propietario.
- No volver a probar lo descartado en `EXPERIMENT_LOG.md` (82 filas) sin una idea nueva escrita.
- No usar Alembic para pasar animaciones a otro programa (2.181 MB por clip) ni Cycles para clips largos.
- No buscar un número mejor cambiando el límite de un juez.
