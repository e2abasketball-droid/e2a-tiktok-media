# Estado del Graphics Engine V2

> **Hay una V2.1** (23 de diciembre, por la tarde): `STATUS_V21.md`. Lo de abajo describe la V2 tal como se entregó por la mañana (etiqueta `gev2-v2.0`) y no se ha reescrito.

Fecha: 23 de diciembre de 2026, 11:04 UTC. Rama `claude/project-thread-ea4muq`, con las cuatro rondas de trabajo unidas (las ramas de cada equipo, `gev2/w3-...` y `w4...`, ya están dentro). Nada está en `main`.

## 1. En cinco frases
1. Hay un motor gráfico nuevo que funciona de principio a fin: de una jugada escrita en 23 líneas a un vídeo de 1080x1920 con cuerpos, balón, cámaras, efectos, rótulos y música.
2. Hay seis películas exportadas: tres prototipos (ya en su versión V002, con los errores que encontró el jurado corregidos), el showcase, una de antes / ahora y una de estilos. El showcase lleva corregidos el mate, el cierre al tirador
   y el plano de pies; los demás saltos suyos, el antes / ahora y los estilos no tienen la última corrección de pies. **El propietario tiene los tres prototipos desde las 11:01 y el showcase desde las 11:26 (hora de Madrid); no ha aprobado nada todavía.**
3. Tres jurados a ciegas (agentes de IA que no construyeron nada y no sabían qué vídeo era de quién) puntuaron las V001: Signature V2 6,65, Tactical Pro 6,23, Cinematic 3D 6,07 y un reel del motor actual 4,88.
   No sustituye a personas ni a un entrenador: `BENCHMARK_RESULTS.md` §2b.
4. Nada está fusionado con `main` y nada es opción por defecto: los reels de siempre siguen saliendo con el motor de siempre, sin cambios.
5. No es más rápido, los primeros planos no son fotografía, la defensa parece menos natural que en el motor antiguo según el jurado y hay una lista abierta de defectos (apartado 4).

## 2. Qué significa cada palabra
- **Construido**: el código está guardado y sus pruebas automáticas pasan.
- **Medido**: hay una cifra con el comando que la repite.
- **Mirado**: alguien ha abierto imágenes reales del motor y ha escrito lo que vio. Hasta la entrega, nadie ha visto los vídeos *en movimiento* ni ha escuchado el sonido: una IA mira fotogramas, también seguidos.
- **Aprobado**: lo ha dicho el propietario. Hoy no hay nada en este estado.

## 3. Módulo por módulo
| Módulo | Qué hay | Medido | Lo más importante que falta | Guía |
|---|---|---|---|---|
| Núcleo de render | escena, sombras, reflejo, enfoque, color; vista previa, producción y cine | exportación real 1,0 a 1,4 s por fotograma a 1080x1920, sin tarjeta gráfica; memoria del navegador unos 3,5 GB; destellos PASS en las seis películas (como mucho 3 cambios grandes de brillo en un segundo; el límite es 3) | tarjeta gráfica | `RENDER_CORE.md` |
| Look | 11 estilos (3 definitivos), 15 luces, 10 maderas, 10 tratamientos de color; primeros planos de los materiales dibujados | todos los estilos y luces en claro, en gris, al 40 % de brillo y a 360 px | `cinematic3d` y `goldenHour` no separan a la defensa del suelo | `LOOK.md` |
| Jugadores | 5 cuerpos, 12 personajes, 10 equipaciones, 3 acabados, zapatilla propia | manos dentro de la propia ropa: de 28-32 % a 0-3,4 % de los fotogramas; final de la camiseta visible: de 241 a 0 de 720 vistas | solo hombres adultos; ropa sin simular; de cerca no es fotografía | `ATHLETES_V2.md` |
| Movimiento | captura de movimiento real adaptada a cada jugada, pies fijos, manos, contacto en los bloqueos, defensa que puntea, mate a dos manos | 0 patinazos de más de 2 cm (antes 46), 0 cuerpos atravesados (antes 52 fotogramas) en cinco jugadas; troncos a menos de 1 cm en los bloqueos (antes 11 a 34) | mate a una mano, tapón; muñecas más bruscas que antes (D19) | `MOTION_V2.md` |
| Balón | bote, pase, lob, tiro, aro y red con física; juez | 0 errores (antes 62) en cinco jugadas; lob de 1,03 s con el punto más alto a 3,54 m | palmeo y robo | `BALL_V2.md` |
| Táctica | escenarios cortos, defensa que reacciona, bloqueos legales, lista de hechos por jugada | 82 de 82 comprobaciones, 0 hechos rechazados | seis preguntas para el entrenador; reglamento FIBA sin contrastar en directo | `TACTICS_V2.md` |
| Cámara | 14 encuadres que buscan solos el sitio, director automático, revisor | el jugador que importa ocupa el 26,2 % de la altura (antes 11,0 %); balón en pantalla 90 % (antes 98 %) | un tercio de la imagen sigue siendo madera vacía bajo los pies en el plano táctico (D07) | `CAMERA.md` |
| Efectos | 26 efectos y un director que elige; nunca más de dos a la vez | error de metros y segundos dibujados: 0,006 m y 0,005 s | `spacingGrid` (D10); prueba con espectadores | `VFX.md` |
| Edición | montaje en un archivo de datos, 14 transiciones, letras dentro de la sala, exportador que se puede parar y seguir y que solo repite lo que cambia | normas de montaje: 0 hallazgos en prototipos y showcase; 6 avisos en antes / ahora (una transición dorada por capítulo, queridos) | voz y subtítulos de la cadena actual sin conectar | `EDIT.md` |
| Cycles | fotografía de la misma escena (portadas, congelados) | 118 a 120 s por imagen de 1080x1920 | demasiado lento para clips sin tarjeta gráfica | `CYCLES.md` |
| Control de calidad | seis jueces en un comando | unos 3 s sin vídeo, unos 10 s con vídeo | no juzga si algo parece natural; no aprueba nada | `CAMERA.md` |
| Kit y guía | 3 estilos, 14 luces, 14 cámaras, 4 equipaciones (una de un club inventado), 7 formatos, un montaje completo | receta sin hallazgos en los controles | que lo use quien no lo ha construido | `GUIA_DE_USO.md` |
| Comparación | 11 hojas antes / ahora, un vídeo de 8 capítulos y otro con los 11 estilos | cuerpos, balón, encuadre, contraste, legibilidad en móvil y coste, los dos motores con el mismo medidor | que la mire alguien de fuera | `COMPARISON.md` |

**Pruebas automáticas** (rama unida): Python **434 pasan** (`python3 -m pytest tools/tests -q -k gev2`). JavaScript, cinco grupos: jugadores, grada, montaje (16), efectos (12) y cámara, todos correctos
(`template/scripts/test-gev2-*`, `template/src/gev2/edit/edit.test.mts`, `template/src/gev2/vfx/vfx.test.ts`).
`npx tsc --noEmit -p .` en `template/`: 0 errores. La colección completa del repositorio tiene un fallo **anterior** a este trabajo: `test_narrator.py::test_params_one_take_and_tags_only_on_change`.

## 4. Defectos abiertos, con nombre
Gravedad: **A** no se puede publicar así · **B** lo nota quien entiende · **C** se puede vivir con ello. Los números que faltan (D01 a D06, D11, D12, D16) están cerrados: abajo, cómo.

| # | Dónde | Defecto | Grav. |
|---|---|---|---|
| D07 | plano táctico | madera vacía bajo el último pie: 32 a 33 % de la imagen en `signatureV2` (empezó en 34 a 42) | B |
| D08 | grada | va en grupos y con nueve posturas, pero nítida y de cerca siguen siendo muñecos | C |
| D09 | finalizaciones | la bandeja usa la mano de fuera según el lado del campo, no según el defensor; no hay mate a una mano | B |
| D10 | `spacingGrid` | la cuadrícula no se lee; el resto de efectos con palabras ya busca sitio | C |
| D13 | balón sobre madera | contraste flojo sin color (hace falta 12,5: `signatureV2` 9,3, `cinematic3d` 7,8); `tacticalPro` cumple | C |
| D14 | `cinematic3d` | no sirve para explicar: a 360 px la defensa se separa 15 del suelo y el mínimo es 18 | C |
| D15 | cancha `rules: "nba"` | cambia solo las líneas, no el tamaño | C |
| D17 | `gev2-vfx.mts direct` | no lee `GEV2_ANIM`; hay que pasar `--anims` | C |
| D18 | planos cercanos en `signatureV2` | camisetas y balón destacan menos que en el motor antiguo (27 / 38 / 57 frente a 49 / 55 / 62). Remedio de hoy: ataque de blanco (guía §3) | B |
| D19 | muñecas y cadera | muñecas más bruscas que en el motor antiguo (232 frente a 148 en el peor momento); la cadera, igual salvo un golpe (D32) | B |
| D20 | empaquetador | si existe `/tmp/gev2/athletes`, sustituye sin avisar a los jugadores del repositorio | C |
| D21 | Cycles, zapatilla nueva | el adorno sale siempre dorado; en el motor toma el color de la equipación | C |
| D22 | `SIGNATURE` | después del mate, X1 casi quieto entre 5,4 y 5,8 s de la jugada; X2 cortado por el borde en el plano del segundo bloqueo | B |
| D23 | `CINEMATIC` | a los 13,0 s las zapatillas del defensor que ayuda quedan detrás de la última palabra; O2 se pone de pie de golpe después de tirar | B |
| D24 | `TACTICAL` | la espalda del que penetra tapa el balón el 43 % de la penetración; en el resumen los jugadores miden el 7 % de la altura | B |
| D26 | `TACTICAL` (jurado) | el pase a la esquina pasa junto a la cabeza del que ayuda y él no levanta las manos (8,8 a 9,0 s) | B |
| D27 | `SIGNATURE` (jurado) | piernas rígidas en los dos primeros segundos; X5 da una zancada casi abierta y pisa cerca de otra zapatilla (3,1 a 3,8 s) | B |
| D28 | `SIGNATURE` (jurado) | en el plano corto del segundo bloqueo no se ven ni el balón ni el jugador que continúa (4,0 a 5,9 s) | B |
| D29 | `TACTICAL` (jurado) | el marcador de posesión marca 24 todo el vídeo. En Signature V002 ya corre y las dos recetas lo piden; falta volver a exportar Tactical Pro | C |
| D30 | `CINEMATIC` (jurado) | el ayudante llega con la cara a oscuras (11,2 a 12,9 s); el congelado final repite el tiro sin decir que es una repetición (14,4 a 15,2 s) | C |
| D31 | los tres (jurado) | la defensa parece menos natural que en el motor antiguo: 5,0 a 6,0 frente a 6,7 | B |
| D32 | `gev2-rotation` | un golpe de cadera de X5 a los 7,5 s de la jugada (65 m/s²); no sale en ninguna película | C |
| D33 | `SHOWCASE` | el control deja dos avisos a propósito: el estudio que empieza a oscuras (7,6 s) y O2 fuera de la imagen el 16 % de su tiempo en el plano que gira (50,1 s). Con el montaje guardado salen cuatro más, porque `gev2-rotation` cambió de tiempos después de montarlo; con la jugada de hoy desaparecen | C |

**Cerrados.** D01 zapatillas con tres rayas: zapatilla propia de E2A. D02 a D05 manos y pies dentro de otro cuerpo: 0 fotogramas. D06 el cuerpo del defensor cruzaba al bloqueador: ahora chocan y se quedan fuera (hueco entre
troncos de -0,9 a +1,5 cm). D11 mano en la cabeza y balón dentro del muslo en jugadas antiguas: no aparece en las cinco jugadas del motor; en las antiguas sigue pendiente de mirar. D12 garra al botar: dedos nuevos. D16 el exportador
se paraba al cambiar el montaje: ahora repite solo los fotogramas afectados. D25 (lo encontró el control en el vídeo final de Signature) la mano de X1 quedaba 14 cm dentro de la espalda del que bota:
`contacts.py` busca ahora la salida más corta y se han repetido los fotogramas.

## 5. Lo que no se ha hecho nunca (para no suponerlo)
- Verlo una persona en movimiento y escuchar el sonido (música a -14 LUFS medida, no oída), que sepamos.
- Volver a puntuar las V002: las notas son de las V001.
- Unirlo a la voz, a los subtítulos sincronizados, al diseño de sonido y a la versión modificada de prueba. El formato admite pistas de audio; la cadena actual no se ha conectado.
- Una prueba con espectadores. Un entrenador mirando las cinco jugadas.
- Probar otra máquina, una tarjeta gráfica o Unreal Engine (el PC del propietario no estaba conectado).
- Montar una jugada larga. Los cuerpos se han calculado y medido hasta 25 s (`z23-main`); los montajes usan jugadas de 6 a 10 s.

## 6. Dónde está cada cosa
| Qué | Dónde |
|---|---|
| Motor (código) | `template/src/gev2/` |
| Herramientas | `tools/gev2/`, `template/scripts/gev2-*` |
| Jugadas y sus hechos | `template/tactical/plays/gev2-*.json` y `.intel.json` |
| Piezas (un programa por película) | `tools/gev2/pieces/` |
| Archivos listos para usar | `docs/graphics-engine-v2/kit/` |
| Cómo se hace un reel | `GUIA_DE_USO.md` |
| De dónde venimos, notas del jurado, matriz | `BENCHMARK_RESULTS.md` |
| Antes / ahora con cifras | `COMPARISON.md` |
| Qué se probó y qué falló | `EXPERIMENT_LOG.md` (293 pruebas) |
| Qué toca ahora | `ACTIVE_TASK_QUEUE.md` y `NEXT_ACTIONS.md` |
| Revisión del código | borrador [PR #24](https://github.com/e2abasketball-droid/e2a-tiktok-media/pull/24) hacia la rama del Laboratorio (`claude/project-thread-r27ykq`). No fusionar sin orden del propietario |
| Vídeos y hojas | carpeta del proyecto, `E2A_INNOVATION_LAB/GRAPHICS_ENGINE_V2/` (no están en el repositorio) |
| Cuerpos calculados | **fuera del repositorio**, `/tmp/gev2/anim/<jugada>.anim.json`; se rehacen con `tools/gev2/bodies.py` en 39 s por jugada |
