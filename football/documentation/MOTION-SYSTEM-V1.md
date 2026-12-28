# E2A FOOTBALL MOTION SYSTEM v1

Sistema propio de Football (no toca nada de Basketball) creado para la producción
`FB-20261204-body-orientation`. Sustituye, solo para las producciones que lo usen, al atleta procedimental
anterior (`remotion/src/athlete.tsx`, que sigue intacto para FB-SETPIECE-001).

Principio: **un único cálculo de movimiento** (`remotion/src/fbsys/motion.ts`, funciones puras) que usan a la vez
el render y el QC. Lo que el QC mide es exactamente lo que se ve.

## Módulos

| Módulo pedido | Dónde | Qué hace |
|---|---|---|
| Character | `fbsys/render3d.tsx` → `Character` | cápsulas entre las articulaciones reales, botas orientadas (yaw + pitch), torso con su propio marco, cabeza independiente (pelo, nariz y orejas indican hacia dónde mira), equipaciones navy/blanca, dorsal y número en el pecho |
| Locomotion | `motion.ts` → `pathAt`, `velAt`, `planActor` | trayectoria de pelvis (Hermite + suavizado gaussiano), planificador de pasos a 240 Hz: cadencia, apoyo y vuelo según la velocidad, pasos de ajuste en parado |
| Body Orientation | `motion.ts` → `makePose` | yaw de pelvis autorado, torso = pelvis + offset + contrarrotación por los pies + apertura hacia el golpeo, inclinación por velocidad/aceleración/agachado, transferencia de peso sobre el pie de apoyo |
| Ball Interaction | `motion.ts` → `makeBall`, `contactFoot`, pasos forzados | ver abajo |
| Defensive Behaviour | `fbsys/scenarios/bodyOrientation.ts` | trayectorias del extremo con aproximación curva, frenada, pasos de ajuste, cadera orientada, postura (crouch, brazos) |
| Tactical Scene | `fbsys/scenarios/*.ts` | escenarios con datos: actores, claves de trayectoria/yaw/cabeza, contactos |
| Camera | `fbsys/BodyOrientationVideo.tsx` → `camAuto`, `camFixed`, `camThreeQ`, `camDetail` | cámaras calculadas desde posiciones reales suavizadas, nunca desde la edición |
| Graphics/Editing | `render3d.tsx` → `GroundGraphic`; `BodyOrientationVideo.tsx` | flechas, sombra de cobertura, anillos, cono de visión; segmentos con remapeo de tiempo explícito y pantallas divididas |
| QA | `qa/qc_body_orientation.ts`, `qa/topview_body_orientation.py`, `qa/tests/test_body_orientation.py` | 61 comprobaciones automáticas + vistas cenitales |

## Sistema de interacción con el balón

1. **Eventos de contacto** (`Contact`): tiempo, jugador, pie, tipo (`pass`, `receive`, `touch`), punto, dirección
   de salida, superficie (`inside`, `outside`, `laces`) y nota.
2. **El balón solo cambia de dirección en un contacto.** Entre contactos rueda con deceleración constante
   (1,0 m/s² de césped): `v0 = D/T + aT/2`; si se pararía antes, la deceleración se reduce. La rotación (cuaternión)
   se integra desde la distancia recorrida, así que no patina.
3. **Pie de contacto** (`contactFoot`): la normal de la cara de la bota se calcula entre la dirección contraria al
   balón que llega y la de salida (amortiguación, peso 0,62 en recepciones). La posición del tobillo pone la cara
   interior (o el empeine) exactamente contra el balón: holgura `sqrt(R²−0,06²) + ancho/2 + 0,017`.
4. **Pie de apoyo**: se planta al lado del balón 0,06 s antes del contacto, mirando hacia la acción.
5. **Golpeo**: el pie de golpeo pasa por la posición exacta de contacto (con armado hacia atrás en los pases). Si la
   aproximación cruzara el balón, se curva hacia su propio lado (búsqueda iterativa de holgura).
6. **Después del contacto**: el pie se separa primero lateralmente de la línea del balón y luego avanza; aterriza en
   su propio lado (≥ 0,31 m de la línea) o detrás del balón que ya rueda (≥ 0,42 m), nunca encima.
7. **Pasos normales**: ninguna pisada a menos de 0,3 m del balón y ningún balanceo de la bota (talón a puntera) a
   menos de radio + media bota + 3 cm.
8. **QC por contacto**: hueco bota-balón, pie de apoyo plantado y su distancia, velocidad de entrada y salida.

## Tolerancias del QC

| Comprobación | Tolerancia |
|---|---|
| hueco bota-balón en el contacto | ≤ 3 cm |
| deslizamiento de un pie plantado | ≤ 2 mm por fotograma (240 Hz) |
| alcance de la pierna plantada | cadera-tobillo ≤ longitud de la pierna |
| giro de pelvis | ≤ 540 °/s |
| giro de cabeza | ≤ 720 °/s |
| velocidad / aceleración | ≤ 8,5 m/s / ≤ 6,5 m/s² |
| distancia entre pelvis de dos jugadores | ≥ 0,7 m |
| balón contra pierna (fuera de ±0,1 s de sus contactos) | ≥ 3,5 cm |
| tobillo bajo el césped | ≤ 5 mm |

## Propuesta de componentes reutilizables (siguiente paso)

1. Extraer `fbsys/` como **motor Football v2** para todas las piezas nuevas (set pieces incluidas): escenario →
   QC → vista cenital → render, con el mismo contrato de datos.
2. Biblioteca de **escenarios parametrizados**: recepción bajo presión (este vídeo), pared, tercer hombre, presión
   tras pérdida. Cada uno con sus comprobaciones tácticas declarativas.
3. **Generador de trayectorias de presión** (aproximación, frenada, cierre de carril) a partir de un objetivo
   táctico, en lugar de claves escritas a mano.
4. **Personaje v2**: sustituir las cápsulas por una malla deformable con licencia CC0 (MakeHuman/MPFB, pendiente de
   OK del propietario) manteniendo el mismo esqueleto, para que el QC siga siendo válido.
5. **QC de render** que proyecte las articulaciones a pantalla y compruebe oclusiones y encuadre de forma
   automática.
