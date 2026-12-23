# Punto de partida y comparación: motor actual frente a motor nuevo

Fecha: 23 de diciembre de 2026. Empezado durante la noche de construcción (04:45 UTC) y cerrado a las 11:04 UTC, con las películas terminadas y las notas del jurado.

**Qué es esto.** Antes de decir que algo es mejor hay que apuntar de dónde se parte. Este documento puntúa el motor que hace los reels publicados
(versión V3.3) en los 16 criterios del propietario, hace lo mismo con el motor nuevo (Graphics Engine V2) y termina con la matriz de evaluación (apartado 2b).

**Tres reglas de lectura**
1. *A ojo* y *medido* van en columnas distintas. Un número medido lleva el comando o la guía de donde sale.
2. La nota a ojo del motor antiguo la ha puesto **una sola persona** (Claude, encargado de documentación, que no ha construido ninguno de los dos motores)
   mirando los vídeos publicados y las pruebas de abajo. No es la opinión del propietario.
3. Las notas a ojo del motor nuevo **no las ha puesto quien lo construyó**: son la media de tres jurados que recibieron los vídeos sin nombre y en distinto orden. Los jurados son agentes de IA, no personas.
   Miran fotogramas, no el vídeo en movimiento. Sirven para comparar sistemas entre sí y para encontrar errores; no son la opinión del público ni la de un entrenador.

La comparación con la misma jugada, el mismo instante y la misma cámara en los dos motores está en `COMPARISON.md` (otro equipo de esta noche, en inglés, con hojas de imágenes).
Sus cifras de cuerpos, balón, encuadre y contraste se han repetido para este documento (05:23 UTC) y salen iguales.
Las once hojas en español (`01_jugadores` a `11_movil`) están en la carpeta del proyecto, `E2A_INNOVATION_LAB/GRAPHICS_ENGINE_V2/`; cómo se rehacen, en `COMPARISON.md` §5.

## 1. La escala (escrita antes de puntuar)
Para todos: 0 = no existe o estorba. Los valores impares quedan entre dos descripciones.

| Criterio | 2 | 4 | 6 | 8 | 10 |
|---|---|---|---|---|---|
| 1 Anatomía del jugador | muñeco, manos como manoplas | cuerpo creíble de lejos; cara, pelo y manos sin detalle, huecos en la ropa | creíble a tamaño de reel, dedos reales, todos se parecen | creíble en plano medio, cuerpos y caras distintos, la mano agarra el balón | un primer plano no lo delata |
| 2 Materiales (piel, tela, madera, cuero) | todo el mismo plástico | colores planos | cada material se distingue | se ven tejido, brillo de piel, barniz | parece fotografía |
| 3 Luz | plana, sin sombras | hay sombra, el fondo está vacío o tapado | coherente, el jugador se separa del suelo | distinta según la intención, sin perder lectura | cine |
| 4 Realismo de la pista | dibujo plano | medidas correctas, superficie y grada simples | madera creíble, sala genérica | sala entera, reflejo correcto, público creíble de lejos | no se distingue de un pabellón |
| 5 Movimiento humano | muñeco que patina | se reconoce correr y andar; pies que resbalan o se cruzan, todos iguales | apoyos buenos, cambios algo mecánicos | peso, frenada y giro creíbles, cada jugador distinto | captura de movimiento limpia |
| 6 Física del balón | flota o atraviesa cosas | arcos razonables, la mano no coincide | bote y pase creíbles, algún contacto raro | contacto exacto, aro y red reaccionan | no se distingue de un vídeo |
| 7 Bloqueos | no hay contacto | hay bloqueador, pero no frena a nadie o se atraviesan | contacto claro, el defensor tiene que rodear | ángulo, contacto y continuación creíbles | vídeo de clínic |
| 8 Defensa natural | estatuas | solo se mueve quien defiende el balón | los cinco se ajustan al balón | ayudas, rotaciones y manos de equipo entrenado | un entrenador no corrige nada |
| 9 Comprensión táctica | no se ve la ventaja | se entiende con esfuerzo o pausa | quien juega lo entiende a la primera | quien empieza lo entiende, incluso sin sonido | además sabe qué leer y por qué |
| 10 Composición | acción cortada o diminuta | se ve, pero pequeña o descentrada, mucho vacío | centrada y grande para un móvil | tamaño justo siempre, nada tapado | cada plano sería una foto |
| 11 Tipografía | ilegible o cortada | se lee, genérica o con fallos | limpia, con la marca, sin fallos | jerarquía clara, integrada en la imagen | se reconoce sin logotipo |
| 12 Efectos | ruido | básicos pero claros | limpios y útiles | exactos en el suelo, explican solos | enseñan lo que no se vería |
| 13 Movimiento de cámara | fija o marea | sigue la acción, planos largos | suave y con intención básica | cada movimiento enseña algo | realizador experto |
| 14 Coherencia entre vídeos | cada uno parece de otra marca | mismos colores; pista, ropa y rótulos cambian | mismo estilo, diferencias sueltas | un sistema | se reconoce en un segundo |
| 15 Coste de render | más de 3 s por fotograma | 2 a 3 s | 1 a 2 s | 0,5 a 1 s | menos de 0,5 s |
| 16 Reutilización | desde cero cada vez | se copia un programa largo y se retoca | piezas comunes, hay que programar | receta corta con nombres | lo hace quien no programa |

*Render* = calcular cada imagen del vídeo. Un reel de 40 s tiene 1.200 fotogramas: a 1 s por fotograma son 20 minutos.

## 2. Motor actual (V3.3): el punto de partida
Mirado: másteres de cuatro reels publicados (`lastman`, `twirl` y las partes 3D de `spain` y `veer`), cuatro primeros planos y seis momentos del bloqueo y el pase de
`gev2-spain` en el motor antiguo (`BASE-01` a `BASE-04`, apartado 5).

| # | Criterio | Nota a ojo | Evidencia (lo que se ve) | Medido |
|---|---|---|---|---|
| 1 | Anatomía | **3** | proporciones bien de lejos; pelo como un casquete negro de borde duro, ojos como rendijas, manos en manopla, huecos entre camiseta y pantalón; un cuerpo por equipo | 29.412 y 29.400 triángulos por jugador, 2 mapas de imagen (`python3 tools/gev2/bench.py models`) |
| 2 | Materiales | **3** | piel de arcilla, tela blanca lisa, zapatilla de líneas simples | 2 mapas por jugador; el resto, sin dato |
| 3 | Luz | **5** | jugadores bien separados del suelo, sombra suave, esquinas oscurecidas; fondo negro sin sala | casi negro (L<2): 0,0 a 0,4 % en dos fotogramas del motor; 5,9 % `lastman`, 15,4 % `twirl` con rótulos y cierres (`bench.py video`) |
| 4 | Pista | **4** | líneas y medidas correctas; tablas rayadas en los bordes; público = filas de bolas grises; la zona es marrón en unos vídeos y azul en otro | sin dato |
| 5 | Movimiento | **4** | se reconoce correr y defender; piernas rígidas, pies juntos o cruzados, el mismo codo levantado en varios | en cinco jugadas: 6 a 14 patinazos de más de 2 cm, un pie apoyado llega a moverse 13 a 26 cm, 150 a 886 fotogramas con un pie dentro del otro, 5 a 12 segundos de jugador congelado (tabla del apartado 3b) |
| 6 | Balón | **4** | arcos creíbles a velocidad normal; en plano medio la mano y el balón no coinciden | 11 a 14 errores del juez por jugada (3b); en jugadas publicadas, balón hasta 9,9 cm dentro del aro y un pase a 31,9 m/s (`BALL_V2.md` §7) |
| 7 | Bloqueos | **4** | el bloqueador está en su sitio, el contacto casi no se nota | la jugada Spain antigua: bloqueo sin colocar en el contacto y segundo bloqueo a 1,0 m del defensor (`TACTICS_V2.md` §7); cuerpos uno dentro de otro 1 a 21 fotogramas por jugada (3b) |
| 8 | Defensa | **4** | defensores lejos del balón casi quietos; manos bajas ante el tirador | defensores que se mueven más de 1 m: 2, 2, 5, 1 y 5 de 5 (`TACTICS_V2.md` §7); al puntear, la mano más alta queda 14 a 24 cm **por debajo** del hombro (3b) |
| 9 | Comprensión táctica | **6** | con la voz y los rótulos se entiende a la primera; es lo mejor del motor actual | sin dato (no hay prueba con espectadores) |
| 10 | Composición | **4** | en `lastman` jugadores muy pequeños, media pantalla de madera vacía, jugadores cortados en el borde | encuadre automático de los últimos reels, en 15 planos y con sus dos reglas: los jugadores que importan ocupan el 11,0 % / 20,3 % de la altura; balón en pantalla 98 % / 79 % (`COMPARISON.md` §2) |
| 11 | Tipografía | **5** | subtítulos blancos muy legibles; un título cruza el tablero y otro sale cortado por los dos lados (`spain`, final) | sin dato |
| 12 | Efectos | **5** | anillos, flechas y arcos de puntos claros; planos y con cajas de texto | sin dato |
| 13 | Cámara | **4** | sigue la acción sin marear, planos muy largos y parecidos | `lastman` 6 planos, el más largo 14,8 s; `twirl` 7 planos, el más largo 12,2 s (`bench.py video`, cortes detectados por diferencia de imagen) |
| 14 | Coherencia | **4** | misma paleta, pero tres combinaciones de equipación y dos colores de zona en cuatro vídeos | 3 combinaciones y 2 zonas en 4 vídeos (contado a ojo) |
| 15 | Coste | **6** | - | 1,06 y 1,23 s por fotograma (`docs/innovation-lab/factory/AUDIT.md`); 1,1 normal, 1,9 con caras, 30 a 45 min por reel de 40 s (`docs/e2a-video-memory/03-architecture-3d.md` §6) |
| 16 | Reutilización | **4** | cada vídeo es un programa copiado y retocado a mano | 125 generadores, mediana 153 líneas, el mayor 476 (`python3 tools/gev2/bench.py code`) |
| | **Media a ojo** | **4,3** | | |

**Lo que el motor antiguo hace bien y no se puede perder:** se entiende el concepto, los equipos se separan sin esfuerzo (blanco contra azul marino), los subtítulos se leen, no hay parpadeos
(`python3 tools/gev2/flash.py`: PASS en `lastman` y `twirl`) y cuesta alrededor de un segundo por fotograma en una máquina sin tarjeta gráfica.

## 2b. El jurado a ciegas y la matriz de evaluación
**Cómo se hizo.** `tools/gev2/jury.py` copia los cuatro vídeos sin sonido, sin nombre y con los mismos ajustes, y los reparte a cada jurado con letras en distinto orden. La clave queda fuera de su carpeta. Las instrucciones
(`kit/jurado.md`) son las mismas para los cuatro: 24 fotogramas repartidos, cinco a tamaño completo, tres tiras de momentos seguidos y dos a tamaño de móvil. El sistema original es *The Last Man* (V003, 20 de diciembre), el reel
que el propietario dio por casi terminado el 20 de diciembre. Los otros tres son los prototipos. Cuentan jugadas distintas: se juzga el sistema, no la jugada.

| Criterio | Peso | Sistema original (V3.3) | Signature V2 | Cinematic 3D | Tactical Pro |
|---|---|---|---|---|---|
| Calidad visual | 20 % | 3,7 (4 · 4 · 3) | 7,2 (7,5 · 7 · 7) | **7,7** (8 · 7,5 · 7,5) | 5,8 (6 · 5,5 · 6) |
| Naturalidad del movimiento | 20 % | 3,8 (4 · 3,5 · 4) | 6,0 (5,5 · 6 · 6,5) | **6,3** (6,5 · 6,5 · 6) | 5,2 (5 · 5 · 5,5) |
| Claridad táctica | 20 % | 7,0 (6,5 · 8 · 6,5) | 6,5 (6 · 7 · 6,5) | 4,0 (4 · 4,5 · 3,5) | **8,0** (8 · 8 · 8) |
| Correctitud física y reglamentaria | 15 % | 4,7 (4,5 · 4,5 · 5) | **6,3** (6 · 6,5 · 6,5) | 5,8 (6 · 5,5 · 6) | 4,8 (5 · 4,5 · 5) |
| Identidad E2A | 10 % | 4,8 (4,5 · 5,5 · 4,5) | **8,2** (8 · 8,5 · 8) | 7,2 (7 · 7,5 · 7) | 7,3 (7 · 7,5 · 7,5) |
| Rendimiento | 10 % | **6,0** | 5,5 | 5,5 | **6,0** |
| Reutilización | 5 % | 4,0 | **8,0** | 6,5 | 7,5 |
| **Total sobre 10** | 100 % | **4,88** | **6,65** | **6,07** | **6,23** |

Con una imagen de cada vídeo al lado de cada nota: lámina `13_matriz.jpg` de la carpeta del proyecto (`tools/gev2/matrix_sheet.py`).

**Por qué esas notas.** Lo que escribieron los tres jurados; los segundos son los de las versiones V001, que son las que vieron.
- **Calidad visual.** Cinematic 3D gana por la piel, la tela, la luz y las caras en plano corto. Signature V2 va detrás por un pabellón y un parqué que se creen. A Tactical Pro le restan los jugadores pequeños y el tercio de
  abajo vacío entre 6,3 y 12,4 s. Al original, maniquíes sin cara y jugadores del 6 % de la altura de la imagen.
- **Naturalidad del movimiento.** Los tres nuevos van por delante (5,2 a 6,3 frente a 3,8) por los apoyos, las manos y el balón. Lo que más les resta: en Signature, dos defensores con los brazos arriba como si uno fuera el
  espejo del otro durante el mate (11,0 a 13,4 s) y una zancada casi abierta (3,6 a 3,8 s); en Cinematic, la punta de la zapatilla que se dobla en el aire como goma (4,3 a 4,9 s).
- **Claridad táctica.** Tactical Pro es el mejor (8,0): metros escritos en el suelo y un resumen numerado. **El original (7,0) gana a Signature (6,5) y a Cinematic (4,0)**: cuenta la lección entera, con los cinco atacantes y
  toda la rotación en pantalla. En la única explicación de Cinematic (7,2 a 8,3 s) la espalda del atacante tapaba al defensor.
- **Correctitud física y reglamentaria.** Signature es el mejor (6,3) por el contacto de los bloqueos. **Tactical Pro casi empata con el original** (4,8 y 4,7): decía "el segundo llega tarde" y ese defensor acababa dentro del espacio
  donde cae el tirador (12,7 a 13,3 s). Es el error más grave que encontró el jurado.
- **Identidad E2A.** Signature 8,2: la marca vive en el pabellón, la palabra está detrás de los jugadores y todo comparte paleta. El original, 4,8: se reconoce por el logotipo y poco más.
- **Rendimiento.** No es una opinión: sale de los segundos medidos por fotograma con la escala del criterio 15, menos medio punto por la preparación que ahora necesita cada jugada. Tactical Pro se queda en 6 porque está en el
  límite entre dos tramos (0,99 s).
- **Reutilización.** La escala del criterio 16: el original es un programa por vídeo; Signature, una receta que ya funciona con seis jugadas; Tactical Pro, textos y marcas; Cinematic pide más mano en cada plano.

**Dónde gana el motor antiguo, según el jurado:** defensa natural (6,7 frente a 5,0, 5,0 y 6,0) y, contra Signature y Cinematic, comprensión táctica (7,7 frente a 6,3 y 3,7).

**Orden de preferencia, igual en los tres.** Para publicar todos los días: Tactical Pro, Signature V2, el original y Cinematic 3D. Para promoción: Cinematic 3D, Signature V2, Tactical Pro y el original.

**Lo que esta matriz no dice.** Tres agentes de IA mirando fotogramas pueden compartir manías. No oyen la música, no ven el movimiento a velocidad real y no son ni tu público ni un entrenador. La diferencia entre Signature V2 (6,65) y
Tactical Pro (6,23) es pequeña: cambia si das más peso a la claridad. La diferencia con el original (4,88) aguanta con cualquier reparto de pesos salvo que la claridad valga más de la mitad.

**Después del jurado.** Los errores que contradecían el texto o el baloncesto se han corregido en las versiones V002 (`EXPERIMENT_LOG.md`, filas MOV-48 a MOV-50, CAM-31, TRN-17 y TRN-18; además, el marcador de posesión de Signature V2 ya corre). **Las notas no se han tocado**: son de las V001 y nadie ha vuelto a puntuar.

### Los catorce criterios que se pueden juzgar mirando (misma escala del apartado 1)
| # | Criterio | Original | Signature V2 | Cinematic 3D | Tactical Pro |
|---|---|---|---|---|---|
| 1 | Anatomía | 3,7 | 7,3 | 8,0 | 6,7 |
| 2 | Materiales | 3,7 | 7,0 | 8,0 | 5,7 |
| 3 | Luz | 4,0 | 7,3 | 8,0 | 5,7 |
| 4 | Pista | 4,0 | 8,0 | 7,0 | 5,0 |
| 5 | Movimiento | 4,0 | 6,3 | 6,7 | 5,3 |
| 6 | Balón | 4,3 | 6,7 | 7,0 | 5,0 |
| 7 | Bloqueos | - | 7,0 | - | - |
| 8 | Defensa | 6,7 | 5,0 | 5,0 | 6,0 |
| 9 | Comprensión táctica | 7,7 | 6,3 | 3,7 | 8,0 |
| 10 | Composición | 3,3 | 6,7 | 7,7 | 5,3 |
| 11 | Tipografía | 5,0 | 7,7 | 5,3 | 7,3 |
| 12 | Efectos | 6,0 | 6,7 | 3,7 | 8,7 |
| 13 | Cámara | 4,7 | 7,0 | 7,7 | 7,0 |
| 14 | Coherencia | 6,0 | 8,3 | 7,3 | 7,7 |

### La misma escena en los dos motores, sin decir cuál es cuál
| Escena | Mejor el nuevo | Mejor el antiguo | Igual |
|---|---|---|---|
| Jugadores | 3 | 0 | 0 |
| Cara | 3 | 0 | 0 |
| Dedos y balón | 3 | 0 | 0 |
| Choque en el bloqueo | 3 | 0 | 0 |
| Luz de cerca | 3 | 0 | 0 |
| Luz de lejos | 3 | 0 | 0 |
| Pabellón | 3 | 0 | 0 |
| Suelo | 3 | 0 | 0 |
| Camiseta | 3 | 0 | 0 |
| Zapatilla | 3 | 0 | 0 |
| Penetración | 3 | 0 | 0 |
| Defensa del balón | 3 | 0 | 0 |
| Tiro | 3 | 0 | 0 |
| Pista desde arriba | 3 | 0 | 0 |
| **Total** | **42** | **0** | **0** |

## 3. Motor nuevo (Graphics Engine V2)
Nota a ojo: media del jurado a ciegas para **Signature V2 / Cinematic 3D / Tactical Pro** (apartado 2b). Las cifras son de las cinco jugadas `gev2-*` si no se dice otra cosa. "Antes" = motor antiguo con el mismo medidor;
"primera versión" = el motor nuevo unas horas antes.

| # | Criterio | Nota a ojo | Medido | Fuente |
|---|---|---|---|---|
| 1 | Anatomía | **7,3** / **8,0** / **6,7** | 5 cuerpos y 12 personajes de 1,88 a 2,13 m; 23.895 a 26.779 triángulos (menos que antes) y otra versión ligera de 6.082 a 7.030 para los lejanos; unos 1.100 triángulos por mano (primera versión: 87) | `bench.py models`, `ATHLETES_V2.md` |
| 2 | Materiales | **7,0** / **8,0** / **5,7** | 14 mapas por jugador (antes 2), 6,9 MB de texturas en total; 3 acabados de piel y tela; 10 maderas | `bench.py models`, `ATHLETES_V2.md`, `LOOK.md` |
| 3 | Luz | **7,3** / **8,0** / **5,7** | 15 luces, 10 tratamientos de color, 10 maderas y 11 estilos, todos con números. Distancia de color al suelo: atacante / defensor / balón 47/51/28 en `signatureV2`, 54/24/29 en `cinematic3d`, 59/51/39 en `tacticalPro`. **Peor que antes:** fondo más negro, 14 a 27 % de la imagen casi negra (luz por debajo de 2 sobre 100) en los dos primeros estilos (antes 0 a 0,4 %), 1 % en `tacticalPro`. Negro cerrado del todo: 0,7 %, máximo 3,1 % (antes 0) | `LOOK.md` §8; `bench.py video` sobre `f1_*.jpg`; `COMPARISON.md` |
| 4 | Pista | **8,0** / **7,0** / **5,0** | frente a la primera versión: manchas de los focos en el suelo de +11,2 a +0,6 puntos de luz y texto de la valla reflejado de 40,5 a 13,1; parpadeo 0,315 % (PASS); en los tres estilos definitivos, con la cámara quieta, 0,27 a 0,35 % (PASS). Motor antiguo: sin dato | `LOOK.md` §2 y §10 |
| 5 | Movimiento | **6,3** / **6,7** / **5,3** | patinazos de más de 2 cm: 0 (antes 6 a 14); pie apoyado, máximo 1,0 a 1,5 cm (antes 13 a 26); pies cruzados 2 a 11 fotogramas (antes 150 a 886); congelado 0,0 s (antes 5 a 12). **Más brusco que antes:** muñecas entre 1,4 y 2,9 veces según la jugada, y el golpe más fuerte de la cadera sube en cuatro de las cinco (44 a 65 m/s², antes 27 a 53). Parte es normal: antes los brazos colgaban quietos | 3b, `MOTION_V2.md`, `COMPARISON.md` |
| 6 | Balón | **6,7** / **7,0** / **5,0** | errores del juez: 0 en las cinco (antes 11 a 14 por jugada); en 15 jugadas antiguas no usadas para construir, de 170 a 12 en total. La palma ya no se mete en el balón (3 fotogramas, antes 121); a cambio queda algo más lejos de su centro en los peores momentos: 20 a 23 cm, antes 18 a 19 (el radio es 12) | 3b, `BALL_V2.md` §7, `COMPARISON.md` |
| 7 | Bloqueos | **7,0** / - / - | el defensor choca con el tronco del bloqueador: hueco entre las dos pieles de -0,9 a +1,5 cm (antes 11 a 34 cm de aire), contacto de los cuerpos 0,3 a 0,6 s, después lo rodea; bloqueador quieto desde 0,27 a 0,29 s antes; cuerpos uno dentro de otro: 0 fotogramas (antes 1 a 21) | `MOTION_V2.md` §8, 3b |
| 8 | Defensa | **5,0** / **5,0** / **6,0** | 5 de 5 defensores se mueven en cuatro jugadas (`gev2-iso`: 4); reaccionan 0,17 a 0,27 s después del estímulo; mano al puntear 47 a 54 cm **por encima** del hombro (antes 14 a 24 por debajo) | `TACTICS_V2.md` §7, 3b |
| 9 | Comprensión táctica | **6,3** / **3,7** / **8,0** | 10 a 37 hechos tácticos detectados por jugada, 0 rechazados; 82 de 82 comprobaciones de la jugada | `TACTICS_V2.md` §7. Espectadores: sin dato |
| 10 | Composición | **6,7** / **7,7** / **5,3** | balón y cuerpos enteros en pantalla 100 % en el plano `elevated`; con el director automático, en 15 planos, los jugadores que importan ocupan el 26,2 % de la altura (antes 11,0 % / 20,3 %) y el balón está en pantalla el 90 % del tiempo (antes 98 % / 79 %). En el plano táctico general solo 12 a 18 %, sin mejora. Defecto conocido: ahí la acción queda alta, con madera vacía abajo: 32 a 33 % de la imagen bajo el último pie en el prototipo Signature | `CAMERA.md`, `COMPARISON.md` |
| 11 | Tipografía | **7,7** / **5,3** / **7,3** | nada por debajo de 34 px a 1080 (11 px en un móvil de 360 px); el revisor automático comprueba tiempo de lectura, zonas seguras y líneas | `EDIT.md` |
| 12 | Efectos | **6,7** / **3,7** / **8,7** | 26 efectos; error de los que enseñan metros o segundos: 0,006 m y 0,005 s; pasillo libre 0,007 m; nunca más de dos a la vez (regla con prueba) | `VFX.md` |
| 13 | Cámara | **7,0** / **7,7** / **7,0** | aceleración de la imagen 0,7 alturas/s² (límite 1,4; una versión con cámaras sueltas daba 15,8); corte automático de `gev2-under`: 5 planos en 13,6 s | `VFX.md` §1; `gev2-cam.mts auto` |
| 14 | Coherencia | **8,3** / **7,3** / **7,7** | un estilo con nombre fija pista, sala, luz, ropa y color; 3 estilos finales; con visión normal, ningún límite de lectura roto en los tres. Sin color, el balón queda corto en dos (`signatureV2` 9,3 y `cinematic3d` 7,8; hace falta 12,5) | `LOOK.md` §8 |
| 15 | Coste | **5,5** / **5,5** / **6,0** (medido, no opinado) | 1,0 a 1,4 s por fotograma en las películas; en la misma escena 1,41 frente a 1,16 del motor actual; vista previa 0,38; portada 15,1; portada con Cycles (render de fotografía) 118 a 120 s. **No es más barato que antes** | §4 de este documento, `CYCLES.md` §3 |
| 16 | Reutilización | **8,0** / **6,5** / **7,5** (escala del apartado 1) | receta de un montaje de 9 s: 18 líneas; jugada nueva: 23 líneas; de escenario a cuerpos 39 s de cálculo (sin render) | `bench.py code`, `GUIA_DE_USO.md` |

### 3b. Cinco jugadas, los mismos jueces: motor antiguo con sus opciones de producción / motor nuevo
Cada casilla: antiguo (medido el 23 dic a las 04:49 UTC) / nuevo (08:09 UTC).

| | `gev2-spain` | `gev2-hammer` | `gev2-zone23` | `gev2-iso` | `gev2-rotation` |
|---|---|---|---|---|---|
| patinazos de más de 2 cm | 8 / 0 | 7 / 0 | 11 / 0 | 6 / 0 | 14 / 0 |
| pie apoyado, lo que más se mueve (cm) | 16,1 / 1,0 | 21,8 / 1,2 | 25,8 / 1,5 | 19,9 / 1,0 | 13,0 / 1,0 |
| un pie dentro del otro (fotogramas a 60 fps) | 150 / 6 | 608 / 2 | 886 / 9 | 268 / 6 | 357 / 7 |
| espinilla dentro de espinilla (fotogramas) | 24 / 0 | 144 / 6 | 135 / 3 | 23 / 0 | 121 / 0 |
| jugador congelado (segundos sumados) | 9,8 / 0,0 | 8,5 / 0,0 | 5,0 / 0,0 | 12,3 / 0,0 | 7,1 / 0,0 |
| dos cuerpos uno dentro del otro (fotogramas) | 16 / 0 | 21 / 0 | 12 / 0 | 1 / 0 | 2 / 0 |
| mano más alta del que puntea, respecto a su hombro (cm) | -14 / +54 | sin punteo | -18 / +54 | -17 / +53 | -16 / +53 |
| balón, errores / avisos del juez | 13/6 / 0/3 | 12/9 / 0/1 | 11/5 / 0/1 | 14/4 / 0/0 | 12/5 / 0/1 |

```bash
O=/tmp/gev2/anim-oldprod/gev2-spain.v33.anim.json; N=/tmp/gev2/anim/gev2-spain.anim.json        # cuerpos del motor antiguo y del nuevo
python3 tools/gev2/motion/slide.py $O $N ; python3 tools/gev2/motion/behaviour.py $N ; python3 tools/gev2/ball/validate.py $N --play template/tactical/plays/gev2-spain.json
```
Los cuerpos antiguos los preparó el equipo de comparación con las opciones que usan los reels. Un juez automático no ve si algo *parece* natural: por eso falta la nota del jurado.

Cifras nuevas: cuerpos definitivos, los de las películas (23 dic, 08:09 UTC, `tools/gev2/compare_numbers.py bodies`, 13 s). `gev2-spain-dunk`, la jugada del prototipo Signature: 0 patinazos, 1,0 cm, 0 cuerpos atravesados,
0 errores de balón. Muñecas y cadera siguen igual de bruscas (criterio 5).

## 4. Lo que empeora o no cambia (honesto)
- **No es más rápido.** En la misma escena, el nivel PRODUCTION tarda 1,41 s por fotograma y el motor actual 1,16 (un 22 % más); con el mismo encuadre repetido en los dos motores la diferencia fue menor, 1,25 frente a 1,13 (un 11 % más). Un fotograma dentro de una transición cuesta unas tres veces más (se dibujan dos escenas).
- **Más preparación:** cada jugada necesita sus cuerpos calculados (39 s) y un paquete del proyecto (18 s) antes de la primera imagen.
- **Más piezas que mantener:** captura de movimiento, texturas y modelos generados; las licencias están en `LICENSES.md`.
- **Fondos más oscuros** en dos de los tres estilos (cifra en el criterio 3).
- **En planos cercanos la ropa y el balón destacan menos que antes**: distancia de color al fondo 27 / 38 / 57 (ataque, defensa, balón) frente a 49 / 55 / 62, mediana de siete imágenes en `signatureV2`.
  La zona es azul, la valla y la grada tienen color y el ataque viste de azul; el peor caso es una bandeja delante de la valla (ataque de 69 a 8). Salida: estilo con el ataque de blanco (`cinematic3d`) o `kits` al revés.
- **Manos y cadera más bruscas** que antes en los números (criterio 5). Nadie de fuera ha mirado si se nota a velocidad real.
- El tiro y la bandeja siguen siendo el movimiento del motor antiguo; solo son nuevas las manos, el balón y la caída.
- **Primeros planos:** mejores que antes, pero siguen sin ser fotografía. Dedos con forma de garra al botar, uñas pintadas, público repetido.
- **Tamaño de los jugadores en el plano táctico general:** sin mejora clara. En los planos cercanos sí (criterio 10).

### 4b. Rendimiento medido
**Las seis películas, exportadas enteras** (4 núcleos, 15 GB de memoria, sin tarjeta gráfica; había otras tareas ligeras en marcha):

| Película | Dura | Fotogramas | Dibujo por fotograma | Dibujo en total | Tamaño | Sonido |
|---|---|---|---|---|---|---|
| Signature V2 | 18,0 s | 540 | 1,21 s (0,07 a 1,77) | 12,9 min | 32,5 MB, 15,2 Mb/s | -14,0 LUFS, pico -1,5 |
| Cinematic 3D | 17,0 s | 510 | 1,27 s (0,07 a 2,23) | 12,6 min | 30,8 MB, 15,2 Mb/s | -14,0 LUFS, pico -1,5 |
| Tactical Pro | 20,2 s | 605 | 0,99 s (0,07 a 1,34) | 11,8 min | 27,6 MB, 11,5 Mb/s | -14,0 LUFS, pico -2,8 |
| Showcase | 54,6 s | 1639 | 1,42 s (0,53 a 3,21) | 45,2 min | 98,0 MB, 15,1 Mb/s | -14,0 LUFS, pico -1,5 |
| Antes / ahora | 31,5 s | 944 | 0,98 s (0,37 a 2,24) | 17,5 min | 55,9 MB, 14,9 Mb/s | -14,0 LUFS, pico -2,2 |
| Estilos (720x1280) | 33,6 s | 1007 | 0,79 s (0,54 a 1,19) | 16,1 min | 38,9 MB, 9,7 Mb/s | -14,0 LUFS, pico -1,5 |

Las cifras de los prototipos son las de sus versiones V001, dibujadas de principio a fin. Las V002 solo repitieron los fotogramas que cambian (328 de 510 en Cinematic 3D, 361 de 605 en Tactical Pro y 383 de 540 en Signature V2), por turnos con otras exportaciones, así que no dan un tiempo limpio. Donde se juntan fotogramas de las dos versiones, la unión queda entre 44 y 48 dB: es la punta de una zapatilla que cambia menos de 3 píxeles.

Memoria del navegador y de los procesos de exportación juntos, medida cada 3 segundos durante más de dos horas de exportaciones: 3,4 GB de mediana y 5,9 GB en el momento más alto, de los 15 que tiene la máquina.

**El mismo instante en cada nivel**, uno detrás de otro y sin otro render a la vez (`tools/gev2/compare_numbers.py tiers`):

| Nivel | Tamaño | Segundos por fotograma | Arranque hasta la primera imagen | Memoria máxima | Archivo por segundo de vídeo |
|---|---|---|---|---|---|
| Motor actual | 1080x1920 | 1,16 | 6,9 s | 1,7 GB | 1,1 MB |
| DEVELOPMENT, vista previa | 540x960 | 0,38 | 7,1 s | 2,8 GB | 0,6 MB |
| PRODUCTION, el reel de cada día | 1080x1920 | 1,41 | 8,7 s | 3,3 GB | 2,1 MB |
| CINEMATIC, portadas y congelados | 1080x1920 | 15,14 | 40,6 s | 3,5 GB | 2,2 MB |

| Nivel | Para qué | Lo que cambia |
|---|---|---|
| DEVELOPMENT | mirar movimiento, cámaras y ritmo; borradores | 0,6 del tamaño, jugadores ligeros, sin sombra de contacto ni desenfoque |
| PRODUCTION | el reel de cada día | tamaño completo, sombras que se abren con la distancia, reflejo, desenfoque y brillo |
| CINEMATIC (`CINEMATIC_GL`) | portadas, congelados, planos clave | cada imagen es la media de 12: movimiento borroso de verdad y bordes más finos |

Tarjeta gráfica: no hay en esta máquina, así que no hay cifra de este motor. Como referencia, el 20 de diciembre un PC de E2A con tarjeta dibujó un tramo de Learn a 7,57 fotogramas por segundo y la nube a 1,19 (6,4 veces más despacio); es el motor de los reels, no este. Otra máquina: sin probar. Complejidad: 125 generadores de una mediana de 153 líneas en el motor actual; una receta de 18 líneas en el nuevo, a cambio de más piezas
que mantener (`tools/gev2/` y `template/src/gev2/`). Cambiar una jugada: 23 líneas y 39 s de cálculo; cambiar un texto o un plano: solo se repiten los fotogramas afectados.

## 5. Pruebas y cómo repetirlas
```bash
python3 tools/gev2/bench.py models                       # triángulos y mapas de los jugadores
python3 tools/gev2/bench.py code                         # líneas por vídeo
python3 tools/gev2/bench.py video máster.mp4             # planos, zonas casi negras y quemadas
python3 tools/gev2/flash.py máster.mp4                   # parpadeos
python3 tools/gev2/compare_numbers.py bodies             # antiguo y nuevo en las cinco jugadas, 6 s; con `framing` los 15 planos, 46 s (rama de comparación)
```
Imágenes miradas del motor antiguo (carpeta de pruebas de la noche, `/tmp/gev2/out/bench/proof/`; no están en el repositorio): `BASE-01` cuerpos de cerca, `BASE-02` cuerpos en movimiento,
`BASE-03` seis momentos de `gev2-spain`, `BASE-04` cabeza y torso, antiguo y nuevo. Los másteres publicados no se copian: dos de ellos (`spain`, `veer`) llevan imágenes de televisión de terceros.

**Repetir el jurado** (con personas, por ejemplo). La clave no se abre hasta tener todas las notas:
```bash
python3 tools/gev2/jury.py deal  --out jurado --key clave.json --clip original=reel_actual.mp4 --clip signature=signature.mp4 --clip cinematic=cinematic.mp4 --clip tactical=tactical.mp4 --pairs /tmp/gev2/out/final/cmp/cells
python3 tools/gev2/jury.py score --out jurado --key clave.json --order original,signature,cinematic,tactical --also "performance:10=original:6,..." --also "reuse:5=original:4,..."
python3 tools/gev2/matrix_sheet.py lamina.json --name 13_matriz      # la lámina 13: una nota y una imagen por criterio y vídeo
```

## 6. V2.1 frente a V2, con el mismo medidor (23 de diciembre, tarde)
Cómo se repite: `python3 tools/gev2/pieces/bench21.py --style before|after`, exportar las dos, `tools/gev2/compare_film.py`. Los cuerpos se miden con `compare_numbers.py bodies` y `motion/behaviour.py`; las manos, con la medida por fases de la línea `hands2`.
La V2 se mide con sus propias jugadas (etiqueta `gev2-v2.0`). Aviso de honradez: el juez de movimiento se escribió durante la V2.1, así que la V2.1 se ha construido mirándolo; la V2, no.

### Las tres jugadas de la comparación (mismo identificador en los dos motores)
| Jugada | Fallos de movimiento V2 | V2.1 | Lo que queda en la V2.1 |
|---|---|---|---|
| `gev2-iso` | 8 | 2 | dos saltitos de O2 (2,12 y 3,83 s) |
| `gev2-spain-dunk` | 10 | 1 | X5 usa a ratos un movimiento de alguien con balón |
| `gev2-rotation` | 17 | 4 | tres saltitos y X3 0,43 s en el aire |
| **Suma** | **35** | **7** | |

| Muñeca (mediana en grados) | `gev2-iso` V2 → V2.1 | `gev2-spain-dunk` | `gev2-rotation` |
|---|---|---|---|
| al botar | 67 → 15 | 66 → 16 | 61 → 11 |
| antes del pase | sin pase | 62 → 30 | 67 → 31 |
| al recibir | sin recepción | 62 → 31 | 68 → 36 |
| antes de tirar | 54 → 46 | 35 → **53** (peor) | 54 → 39 |

Hueco entre palma y balón, peor caso: antes del pase 8,0 → 0,2 cm (`gev2-spain-dunk`), antes de tirar 3,9 → 0,0 cm (`gev2-rotation`), al botar 2,1 → 0,0 cm (`gev2-iso`).
Palma que resbala al recibir (95 %): 2,95 → **3,50 m/s** en `gev2-rotation` (peor).
Pies cruzados (fotogramas, suma de las tres): 20 → 10. Pie apoyado que se mueve, peor caso: 1,1 → **2,5 cm** (peor).
Un cuerpo dentro de otro: 0 → **5 fotogramas** (0,08 s) en `gev2-spain-dunk`, el muslo del bloqueador O5 dentro del de X1 (peor; la versión `-b` de las películas no lo tiene).
Coro de movimientos (1 = todos iguales): `gev2-iso` 0,32 → **0,53** y `gev2-rotation` 0,46 → **0,54** (peor), `gev2-spain-dunk` 0,85 → 0,74.

### Las jugadas de las películas (V2: `spain-dunk`, `rotation`, `iso`; V2.1: las versiones `-b`)
| Medida | V2 | V2.1 |
|---|---|---|
| Fallos de movimiento | 35 | 5 |
| Errores de balón / avisos | 0 / 2 | 0 / 0 |
| Fotogramas con un cuerpo dentro de otro | 0 | 0 |
| Pies que resbalan más de 2 cm | 0 | 0 |
| Pie apoyado que se mueve, peor caso | 1,1 cm | **2,0 cm** (peor) |
| Fotogramas con los pies cruzados | 20 | 4 |
| Fotogramas con las espinillas cruzadas | 3 | **4** (peor) |
| Apoyos de pie en el suelo | 453 | 579 |
| Jugadores que se mueven a la vez (1 = todos iguales) | 0,85 | 0,44 |
| Trozos de movimiento copiados | 8,9 % | 4,2 % |
| Giros bruscos de un hueso | 9 | 8 |
| Hueco entre troncos en los dos bloqueos | −0,3 y +1,5 cm | −0,8 y −0,3 cm |
| Tiempo de contacto en los dos bloqueos | 0,40 y 0,13 s | **0,27** y 0,47 s |

### Las cinco jugadas antiguas, rehechas con el motor nuevo
Mejoran los pies cruzados (30 → 16), las espinillas (9 → 6), lo copiado (13,2 → 5,6 %) y los apoyos (827 → 963). Empeoran: un error de balón (`gev2-zone23`), 6 fotogramas con un cuerpo dentro de otro (`gev2-spain`), un pie que
resbala más de 2 cm, los giros bruscos (14 → 16) y el movimiento del pie apoyado (1,5 → 2,5 cm). Por eso se recomienda usar las versiones `-b`.

### La imagen (77 fotogramas iguales de las cinco escenas)
Medido con `skin.py` (cara y cuello de los jugadores a la vista, zona de piel por tono) y con la parte de la imagen por debajo de L* 6. La V2.1 es la última versión, con la piel corregida.

| Medida (mediana) | V2 | V2.1 |
|---|---|---|
| Imagen casi negra | 30,7 % | 26,9 % |
| · uno contra uno / bloqueo / penetración / triple / mate | 36 / 31 / 24 / 21 / 35 % | 31 / 28 / 14 / 13 / 28 % |
| Imagen quemada (algún canal por encima de 250) | 0,46 % | 0,40 % |
| Piel, tono 1 (la más clara): luminosidad L* y saturación | 61,8 y 0,51 | 61,0 y 0,43 |
| Piel, tono 3 | 46,8 y 0,61 | 51,4 y 0,54 |
| Piel, tono 4 | 32,8 y 0,61 | 42,1 y 0,61 |
| Piel, tono 6 (la más oscura) | 23,9 y 0,60 | 28,7 y 0,55 |

Los tonos 2 y 5 salen en menos de diez muestras y no se comparan. En la ronda 2 el tono 4 había subido a L* 52,4 con 0,46 de saturación: era una cara oscura vuelta pálida, y por eso se rehízo el dibujo (`ATHLETES_V2.md`, «Lesson of the pale skin»).

### El jurado a ciegas de la V2.1: sin notas
Se repartieron las cuatro películas (Signature y Tactical de la V2 y de la V2.1) y diez parejas de fotogramas a tres agentes sin contacto entre sí. A los ocho minutos los cortó el límite semanal de uso del plan (23 de diciembre, 14:35 UTC) y ninguno
llegó a escribir sus notas. **No hay notas de la V2.1 y no se comparan con las de la V2.** Para repetirlo hace falta una orden, con las películas de la carpeta del proyecto y las instrucciones de `kit/jurado-v21.md`:

```bash
python3 tools/gev2/jury.py deal --out DIR --key CLAVE.json --clip sigold=E2A_GEV2_PROTOTYPE_01_SIGNATURE_V2_V002.mp4 --clip signew=E2A_GEV21_SIGNATURE_REALISM_V001.mp4 \
  --clip tacold=E2A_GEV2_PROTOTYPE_03_TACTICAL_PRO_V002.mp4 --clip tacnew=E2A_GEV21_TACTICAL_PRO_V001.mp4 --jurors 3 --brief docs/graphics-engine-v2/kit/jurado-v21.md --weights motion:25,graphics:20,ball:15,clarity:15,light:10
```
