# Punto de partida y comparación: motor actual frente a motor nuevo

Fecha: 23 de diciembre de 2026. Escrito durante la noche de construcción (04:45 a 06:00 UTC).

**Qué es esto.** Antes de decir que algo es mejor hay que apuntar de dónde se parte. Este documento puntúa el motor que hace los reels publicados
(versión V3.3) en los 16 criterios del propietario y deja preparada la misma tabla para el motor nuevo (Graphics Engine V2).

**Tres reglas de lectura**
1. *A ojo* y *medido* van en columnas distintas. Un número medido lleva el comando o la guía de donde sale.
2. La nota a ojo del motor antiguo la ha puesto **una sola persona** (Claude, encargado de documentación, que no ha construido ninguno de los dos motores)
   mirando los vídeos publicados y las pruebas de abajo. No es la opinión del propietario.
3. La nota a ojo del motor nuevo está **vacía a propósito**: la pone un jurado que no sepa qué imagen es de quién. Hasta entonces nadie puede decir "hemos pasado de X a Y".

La comparación con la misma jugada, el mismo instante y la misma cámara en los dos motores está en `COMPARISON.md` (otro equipo de esta noche, en inglés, con hojas de imágenes).
Sus cifras de cuerpos, balón, encuadre y contraste se han repetido para este documento (05:23 UTC) y salen iguales.
<!-- OLA3: enlazar aquí las hojas finales de COMPARISON.md cuando su rama esté fusionada -->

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
| 10 | Composición | **4** | en `lastman` jugadores muy pequeños, media pantalla de madera vacía, jugadores cortados en el borde | encuadre automático de los últimos reels, en 15 planos y con sus dos reglas: los jugadores que importan ocupan el 10,0 % / 18,3 % de la altura; balón en pantalla 98 % / 79 % (`COMPARISON.md` §2) |
| 11 | Tipografía | **5** | subtítulos blancos muy legibles; un título cruza el tablero y otro sale cortado por los dos lados (`spain`, final) | sin dato |
| 12 | Efectos | **5** | anillos, flechas y arcos de puntos claros; planos y con cajas de texto | sin dato |
| 13 | Cámara | **4** | sigue la acción sin marear, planos muy largos y parecidos | `lastman` 6 planos, el más largo 14,8 s; `twirl` 7 planos, el más largo 12,2 s (`bench.py video`, cortes detectados por diferencia de imagen) |
| 14 | Coherencia | **4** | misma paleta, pero tres combinaciones de equipación y dos colores de zona en cuatro vídeos | 3 combinaciones y 2 zonas en 4 vídeos (contado a ojo) |
| 15 | Coste | **6** | - | 1,06 y 1,23 s por fotograma (`docs/innovation-lab/factory/AUDIT.md`); 1,1 normal, 1,9 con caras, 30 a 45 min por reel de 40 s (`docs/e2a-video-memory/03-architecture-3d.md` §6) |
| 16 | Reutilización | **4** | cada vídeo es un programa copiado y retocado a mano | 125 generadores, mediana 153 líneas, el mayor 476 (`python3 tools/gev2/bench.py code`) |
| | **Media a ojo** | **4,3** | | |

**Lo que el motor antiguo hace bien y no se puede perder:** se entiende el concepto, los equipos se separan sin esfuerzo (blanco contra azul marino), los subtítulos se leen, no hay parpadeos
(`python3 tools/gev2/flash.py`: PASS en `lastman` y `twirl`) y cuesta alrededor de un segundo por fotograma en una máquina sin tarjeta gráfica.

## 3. Motor nuevo (Graphics Engine V2): solo cifras
Nota a ojo: **pendiente: jurado a ciegas**. Las cifras son de las cinco jugadas `gev2-*` si no se dice otra cosa. "Antes" = motor antiguo con el mismo medidor;
"primera versión" = el motor nuevo unas horas antes.

| # | Criterio | Nota a ojo | Medido | Fuente |
|---|---|---|---|---|
| 1 | Anatomía | *pendiente* | 5 cuerpos y 12 personajes de 1,88 a 2,13 m; 23.895 a 26.779 triángulos (menos que antes) y otra versión ligera de 6.082 a 7.030 para los lejanos; unos 1.100 triángulos por mano (primera versión: 87) | `bench.py models`, `ATHLETES_V2.md` |
| 2 | Materiales | *pendiente* | 14 mapas por jugador (antes 2), 6,9 MB de texturas en total; 3 acabados de piel y tela; 10 maderas | `bench.py models`, `ATHLETES_V2.md`, `LOOK.md` |
| 3 | Luz | *pendiente* | 14 luces, 10 tratamientos de color, 10 maderas y 11 estilos, todos con números (rama `gev2/w3-fix`, `c2fdf9f`). Distancia de color al suelo: atacante / defensor / balón 48/55/28 en `signatureV2`, 55/29/28 en `cinematic3d`, 57/54/37 en `tacticalPro`. **Peor que antes:** fondo más negro, 14 a 27 % de la imagen casi negra (luz por debajo de 2 sobre 100) en los dos primeros estilos (antes 0 a 0,4 %), 1 % en `tacticalPro`. Negro cerrado del todo: 0,5 %, máximo 1,9 % (antes 0) | `LOOK.md` §8; `bench.py video` sobre `f1_*.jpg`; `COMPARISON.md` |
| 4 | Pista | *pendiente* | frente a la primera versión: manchas de los focos en el suelo de +11,2 a +0,6 puntos de luz y texto de la valla reflejado de 40,5 a 13,1; parpadeo 0,315 % (PASS); en los tres estilos definitivos, con la cámara quieta, 0,27 a 0,35 % (PASS, rama `gev2/w3-fix`). Motor antiguo: sin dato | `LOOK.md` §2 y §10 |
| 5 | Movimiento | *pendiente* | patinazos de más de 2 cm: 0 (antes 6 a 14); pie apoyado, máximo 1,0 a 1,8 cm (antes 13 a 26); pies cruzados 0 a 7 fotogramas (antes 150 a 886); congelado 0,0 a 0,5 s (antes 5 a 12). **Más brusco que antes:** muñecas entre 1,4 y 3,3 veces según la jugada, y el golpe más fuerte de la cadera sube en cuatro de las cinco (37 a 52 m/s², antes 27 a 53). Parte es normal: antes los brazos colgaban quietos | 3b, `MOTION_V2.md`, `COMPARISON.md` |
| 6 | Balón | *pendiente* | errores del juez: 0 en las cinco (antes 11 a 14 por jugada); en 15 jugadas antiguas no usadas para construir, de 170 a 12 en total. La palma ya no se mete en el balón (3 fotogramas, antes 121); a cambio queda algo más lejos de su centro en los peores momentos: 20 a 23 cm, antes 18 a 19 (el radio es 12) | 3b, `BALL_V2.md` §7, `COMPARISON.md` |
| 7 | Bloqueos | *pendiente* | pies colocados 0,32 a 0,80 s antes del contacto, 0,64 a 0,66 m entre los dos jugadores; cuerpos uno dentro de otro: 0 fotogramas (antes 1 a 21; la primera versión nueva llegó a 89) | `TACTICS_V2.md` §7, 3b |
| 8 | Defensa | *pendiente* | 5 de 5 defensores se mueven en cuatro jugadas (`gev2-iso`: 4); reaccionan 0,17 a 0,27 s después del estímulo; mano al puntear 51 a 54 cm **por encima** del hombro (antes 14 a 24 por debajo) | `TACTICS_V2.md` §7, 3b |
| 9 | Comprensión táctica | *pendiente* | 10 a 37 hechos tácticos detectados por jugada, 0 rechazados; 82 de 82 comprobaciones de la jugada | `TACTICS_V2.md` §7. Espectadores: sin dato |
| 10 | Composición | *pendiente* | balón y cuerpos enteros en pantalla 100 % en el plano `elevated`; con el director automático, en 15 planos, los jugadores que importan ocupan el 26,1 % de la altura (antes 10,1 % / 18,4 %) y el balón está en pantalla el 90 % del tiempo (antes 98 % / 80 %). En el plano táctico general solo 12 a 18 %, sin mejora. Defecto conocido: ahí la acción queda alta, con madera vacía abajo: 34 a 42 % de la imagen bajo el último pie, 29 a 36 % con la rama `gev2/w3-sig` | `CAMERA.md`, `COMPARISON.md` |
| 11 | Tipografía | *pendiente* | nada por debajo de 34 px a 1080 (11 px en un móvil de 360 px); el revisor automático comprueba tiempo de lectura, zonas seguras y líneas | `EDIT.md` |
| 12 | Efectos | *pendiente* | 24 efectos (26 con la rama `gev2/w3-tac`); error de los que enseñan metros o segundos: 0,006 m y 0,005 s; pasillo libre 0,007 m; nunca más de dos a la vez (regla con prueba) | `VFX.md` |
| 13 | Cámara | *pendiente* | aceleración de la imagen 0,7 alturas/s² (límite 1,4; una versión con cámaras sueltas daba 15,8); corte automático de `gev2-under`: 5 planos en 13,6 s | `VFX.md` §1; `gev2-cam.mts auto` |
| 14 | Coherencia | *pendiente* | un estilo con nombre fija pista, sala, luz, ropa y color; 3 estilos finales; con visión normal, ningún límite de lectura roto en los tres. Sin color, el balón queda corto en dos (`signatureV2` 9,5 y `cinematic3d` 6,1; hace falta 12,5) | `LOOK.md` §8 |
| 15 | Coste | *pendiente* | 1,08 s por fotograma con la máquina tranquila, 2,38 con la máquina ocupada; vista previa 0,37; portada 7,2 a 7,8; portada con Cycles (render de fotografía) 118 a 120 s. **No es más barato que antes** | `RENDER_CORE.md` §6, `CYCLES.md` §3 |
| 16 | Reutilización | *pendiente* | receta de un montaje de 9 s: 18 líneas; jugada nueva: 23 líneas; de escenario a cuerpos 10 s de cálculo (sin render) | `bench.py code`, `GUIA_DE_USO.md` |

### 3b. Cinco jugadas, los mismos jueces: motor antiguo con sus opciones de producción / motor nuevo
Medido otra vez para este documento (23 dic, 04:49 UTC). Cada casilla: antiguo / nuevo.

| | `gev2-spain` | `gev2-hammer` | `gev2-zone23` | `gev2-iso` | `gev2-rotation` |
|---|---|---|---|---|---|
| patinazos de más de 2 cm | 8 / 0 | 7 / 0 | 11 / 0 | 6 / 0 | 14 / 0 |
| pie apoyado, lo que más se mueve (cm) | 16,1 / 1,0 | 21,8 / 1,2 | 25,8 / 1,8 | 19,9 / 1,0 | 13,0 / 1,0 |
| un pie dentro del otro (fotogramas a 60 fps) | 150 / 3 | 608 / 0 | 886 / 7 | 268 / 6 | 357 / 7 |
| espinilla dentro de espinilla (fotogramas) | 24 / 0 | 144 / 0 | 135 / 6 | 23 / 0 | 121 / 0 |
| jugador congelado (segundos sumados) | 9,8 / 0,0 | 8,5 / 0,0 | 5,0 / 0,1 | 12,3 / 0,5 | 7,1 / 0,0 |
| dos cuerpos uno dentro del otro (fotogramas) | 16 / 0 | 21 / 0 | 12 / 0 | 1 / 0 | 2 / 0 |
| mano más alta del que puntea, respecto a su hombro (cm) | -14 / +54 | sin punteo | -18 / +54 | -17 / +53 | -16 / +53 |
| balón, errores / avisos del juez | 13/6 / 0/1 | 12/9 / 0/1 | 11/5 / 0/2 | 14/4 / 0/0 | 12/5 / 0/1 |

```bash
O=/tmp/gev2/anim-oldprod/gev2-spain.v33.anim.json; N=/tmp/gev2/anim/gev2-spain.anim.json        # cuerpos del motor antiguo y del nuevo
python3 tools/gev2/motion/slide.py $O $N ; python3 tools/gev2/motion/behaviour.py $N ; python3 tools/gev2/ball/validate.py $N --play template/tactical/plays/gev2-spain.json
```
Los cuerpos antiguos los preparó el equipo de comparación con las opciones que usan los reels. Un juez automático no ve si algo *parece* natural: por eso falta la nota del jurado.

**Con los cuerpos de `gev2/w3-bodies`** (`f89e5ce`, calculados de nuevo en una copia con las ocho ramas unidas, 05:55 UTC; orden spain, hammer, zone23, iso, rotation) cambian estas filas:
pie apoyado en zone23, 1,5 cm; un pie dentro del otro, 3 / 0 / 9 / 6 / 7 fotogramas; espinillas, 0 / 0 / 3 / 0 / 0; congelado, 0,0 s en las cinco; avisos del balón, 1 / 1 / 1 / 0 / 1; saltos bruscos de un hueso,
10 en total (motor antiguo 148). Una mano o una pierna dentro de otro cuerpo: de 3 FAIL y 7 avisos a ninguno (tabla de `MOTION_V2.md` §6b). Muñecas y cadera siguen igual de bruscas (criterio 5).
<!-- OLA3: al fusionar, pasar estas cifras a la tabla; se repiten con `tools/gev2/compare_numbers.py bodies` (10 s) -->

## 4. Lo que empeora o no cambia (honesto)
- **No es más rápido.** Con la máquina tranquila cuesta lo mismo que el motor antiguo; un fotograma dentro de una transición cuesta unas tres veces más (se dibujan dos escenas).
- **Más preparación:** cada jugada necesita sus cuerpos calculados (unos 10 s) y un paquete del proyecto (18 s) antes de la primera imagen.
- **Más piezas que mantener:** captura de movimiento, texturas y modelos generados; las licencias están en `LICENSES.md`.
- **Fondos más oscuros** en dos de los tres estilos (cifra en el criterio 3).
- **En planos cercanos la ropa y el balón destacan menos que antes**: distancia de color al fondo 28 / 40 / 51 (ataque, defensa, balón) frente a 49 / 55 / 62, mediana de siete imágenes en `signatureV2`.
  La zona es azul, la valla y la grada tienen color y el ataque viste de azul; el peor caso es una bandeja delante de la valla (ataque de 69 a 8). Salida: estilo con el ataque de blanco (`cinematic3d`) o `kits` al revés.
- **Manos y cadera más bruscas** que antes en los números (criterio 5). Nadie de fuera ha mirado si se nota a velocidad real.
- El tiro y la bandeja siguen siendo el movimiento del motor antiguo; solo son nuevas las manos, el balón y la caída.
- **Primeros planos:** mejores que antes, pero siguen sin ser fotografía. Dedos con forma de garra al botar, uñas pintadas, público repetido.
- **Tamaño de los jugadores en el plano táctico general:** sin mejora clara. En los planos cercanos sí (criterio 10).

## 5. Pruebas y cómo repetirlas
```bash
cd /home/user/wt/bench                                   # o la carpeta del repositorio
python3 tools/gev2/bench.py models                       # triángulos y mapas de los jugadores
python3 tools/gev2/bench.py code                         # líneas por vídeo
python3 tools/gev2/bench.py video máster.mp4             # planos, zonas casi negras y quemadas
python3 tools/gev2/flash.py máster.mp4                   # parpadeos
python3 tools/gev2/compare_numbers.py bodies             # antiguo y nuevo en las cinco jugadas, 6 s; con `framing` los 15 planos, 46 s (rama de comparación)
```
Imágenes miradas del motor antiguo (carpeta de pruebas de la noche, `/tmp/gev2/out/bench/proof/`; no están en el repositorio): `BASE-01` cuerpos de cerca, `BASE-02` cuerpos en movimiento,
`BASE-03` seis momentos de `gev2-spain`, `BASE-04` cabeza y torso, antiguo y nuevo. Los másteres publicados no se copian: dos de ellos (`spain`, `veer`) llevan imágenes de televisión de terceros.

**Para el jurado a ciegas:** misma jugada, mismo instante, misma cámara, sin rótulos ni nombre de motor, orden al azar; al menos dos personas que no hayan construido nada; primero esta escala, después las imágenes;
una nota por criterio y una frase. **Todavía no existe esa hoja sin nombres**: las de `tools/gev2/compare.py` (rama
`gev2/w3-compare`) ponen lo viejo encima de lo nuevo y siempre en ese orden. Falta una opción que las mezcle y guarde la clave aparte (Q02).
