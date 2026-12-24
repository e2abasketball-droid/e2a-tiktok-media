# Próximos pasos del Graphics Engine V2

> **Después de la V2.1** cambian las prioridades de trabajo: `STATUS_V21.md` §3 (defectos E01 a E11) y el apartado 6 de este documento. Las decisiones del propietario del apartado 1 siguen abiertas.

Fecha: 23 de diciembre de 2026. Para el propietario: apartados 1 y 2. Para la próxima Claude: apartado 5. La lista completa de tareas está en `ACTIVE_TASK_QUEUE.md`.

## 1. Lo que tiene que decidir el propietario
Si una pregunta se queda sin respuesta, se aplica la columna "mientras tanto": nada se rompe por esperar.

| # | Pregunta | Recomendación | Mientras tanto |
|---|---|---|---|
| 1 | ¿Qué aspecto será el de E2A? | Tres con un trabajo cada uno, todos en la misma pista: `signatureV2` para el reel diario, `tacticalPro` para explicar, `cinematic3d` para el gancho y la portada. El jurado, para publicar a diario, pondría antes `tacticalPro`: explica mejor | los reels siguen con el aspecto actual |
| 2 | ¿Hay un jurado de personas? | Dos que no hayan construido nada (por ejemplo, el propietario y un entrenador), con la escala de `BENCHMARK_RESULTS.md` y los vídeos sin nombre. El de esta noche eran tres agentes de IA | valen las notas de `BENCHMARK_RESULTS.md` §2b, dichas siempre como lo que son |
| 3 | ¿Hacemos un reel piloto? ¿Con qué jugada? | Sí: Spain, completo, con voz y subtítulos, **sin publicar**, al lado del reel de Spain que ya está publicado. Guion, plan y coste en `PILOT_SPAIN.md` | el motor nuevo queda en su rama |
| 4 | ¿Cuándo se fusiona? | Después del piloto aprobado, y como opción que se pide por su nombre, no como sustituto automático | nada en `main` |
| 5 | Seis dudas de baloncesto (abajo) | que conteste un entrenador antes del piloto | las jugadas se usan solo para pruebas |
| 6 | ¿Se conecta el PC con tarjeta gráfica? | Útil. El 20 de diciembre un PC de E2A con tarjeta gráfica dibujó los Learn 6,4 veces más rápido que la nube (7,57 frente a 1,19 fotogramas por segundo). Con este motor no está probado: sería lo primero; después, las portadas con luz de fotografía; Unreal, no | portadas en la nube, unos dos minutos cada una |
| 7 | ¿El ataque va de azul o de blanco? | De blanco, como en los reels publicados, cuando la jugada acaba en la zona o hay planos cercanos: dentro de la zona el blanco se separa del suelo 58 y el azul 22 (en la madera es al revés: 32 y 59). Se cambia con una línea | azul contra blanco en `signatureV2`, como está |

**Las seis dudas de baloncesto** (`TACTICS_V2.md` §8)
1. Uno contra uno (`gev2-iso`): el tiro tras bote sale con un defensor a 0,8 m; el pase a la esquina de X4 vale más. ¿Qué lectura enseña el vídeo?
2. Spain (`gev2-spain`): la ayuda de X3 llega tarde y la finalización tiene un defensor a 0,7 m, mientras la esquina débil es el hombre más libre. ¿Se queda así?
3. Zona 2-3 (`gev2-zone23`): O2 está solo a 2,9 m en el ala y O3 a 2,4 m en la esquina, y los dos pasan. ¿Demasiado generosos? El sitio del poste medio en la zona es criterio nuestro.
4. Hammer (`gev2-hammer`): el pase sale con X4 a un brazo de distancia. Bien como lectura tardía; ¿vale como modelo para jóvenes?
5. Rotación (`gev2-rotation`): X3 deja la zona un segundo antes del pase. ¿Demasiado pronto?
6. La redacción FIBA sobre bloqueos no se ha podido contrastar en directo. ¿Quién la confirma?

## 2. Qué falta para usarlo en producción
Las casillas marcadas tienen su prueba escrita; las demás faltan de verdad.
- [x] Ramas unidas, con todas las pruebas del motor en verde (23 de diciembre).
- [ ] Jurado de personas. El de agentes de IA está hecho: `BENCHMARK_RESULTS.md` §2b.
- [ ] Propietario: aspecto elegido y piloto aprobado, por escrito en la conversación.
- [x] Una exportación completa a 1080x1920 con su tiempo real y sin fallos de imagen (seis películas, `BENCHMARK_RESULTS.md` §4).
- [ ] Cero FAIL de cuerpos, balón y táctica en la pieza que se vaya a usar (los prototipos de esta sesión: `BENCHMARK_RESULTS.md` §4).
- [x] Ninguna zapatilla, camiseta ni valla que parezca de otra marca (mirado en las piezas terminadas).
- [ ] Cadena completa unida: voz de Nathaniel en una toma, subtítulos blancos sincronizados, sonido de la biblioteca de E2A, -14 LUFS, versión modificada de prueba, portada.
- [ ] Licencias leídas por una persona (`LICENSES.md`): captura de movimiento de Carnegie Mellon (pide reconocimiento), cuerpos MakeHuman CC0.
- [ ] Vuelta atrás probada: el mismo reel se puede sacar con el motor actual sin tocar nada.
- [ ] `CLAUDE.md` y `docs/e2a-video-memory/` puestos al día por quien dirige.
- [ ] El fallo antiguo de `test_narrator.py` reparado, para que una prueba en rojo vuelva a significar algo.

## 3. Orden propuesto
1. El propietario mira las seis películas y las hojas antes / ahora en su móvil y contesta a las decisiones 1 a 3.
2. Un entrenador contesta a las seis dudas.
3. Corregir solo lo que ellos y el jurado señalen (P0 y P1 de la cola).
4. Reel piloto completo, con voz y subtítulos, sin publicar (`PILOT_SPAIN.md`). Comparar tiempo, coste y resultado con el actual.
5. Decidir la fusión.

## 4. Unreal Engine
**Estado: pendiente. No se ha probado nada**, porque el PC del propietario no está conectado. Lo que sí se sabe (`CYCLES.md` §6, todo medido al volver a abrir los archivos en Blender):

| Formato | Tamaño (10 jugadores, 7 s) | Error al volver a abrirlo | Valoración |
|---|---|---|---|
| USD | 18 MB | 0,016 mm | el más pequeño |
| FBX | 30 MB | 0,018 mm | el camino más antiguo y seguro hacia Unreal |
| Alembic | 2.181 MB | - | descartado: cien veces más grande y sin esqueleto |

- **Viaja:** los cuerpos con sus huesos, la animación y el balón.
- **No viaja:** el movimiento del bajo de la ropa, las camisetas pintadas, la pista, el público, los gráficos, las luces y el color. Es decir, casi todo lo que hace que parezca E2A; habría que construirlo otra vez.
- **Recomendación: ahora no.** Si el PC se conecta, primero se usa su tarjeta gráfica para la fotografía que ya tenemos (Cycles). Si eso no basta, el experimento es pequeño: un jugador, un clip, un archivo FBX,
  una imagen al lado de la nuestra, y se decide con esa imagen.

## 5. Para la próxima Claude: los primeros diez minutos
1. Lee, en este orden: este documento, `GRAPHICS_ENGINE_V2_STATUS.md` §4, `EXPERIMENT_LOG.md` (las diez lecciones y las filas "Descartado" del tema que vayas a tocar), `GUIA_DE_USO.md`.
   Las guías técnicas en inglés se abren solo para el módulo que se cambia.
2. Comprueba que todo sigue vivo, sin dibujar nada (desde la raíz del repositorio):
```bash
export OMP_NUM_THREADS=1 GEV2_ANIM=/tmp/gev2/anim; mkdir -p $GEV2_ANIM
python3 -m pytest tools/tests -q -k gev2                                        # verde
python3 tools/gev2/bodies.py gev2-under --out $GEV2_ANIM                        # cuerpos nuevos en 39 s; "final ball errors 0"
python3 tools/gev2/kit.py expand docs/graphics-engine-v2/kit/receta.json /tmp/receta.json
cd template && npx tsc --noEmit -p . && node scripts/gev2-export.mjs /tmp/receta.json /tmp/x.mp4 --lint
```
3. Una imagen de verdad (unos minutos; pasa por el turno de dibujo):
```bash
scripts/gev2-bundle.sh /tmp/gev2/bundle/mio
python3 ../tools/gev2/edit_frames.py /tmp/receta.json /tmp/hoja.jpg --every 15 --cols 7 --serve /tmp/gev2/bundle/mio
```
4. Toma la primera tarea P0 libre de `ACTIVE_TASK_QUEUE.md`.

**Lo que no está en el repositorio y desaparece con la máquina**
| Qué | Dónde | ¿Se puede rehacer? |
|---|---|---|
| Cuerpos calculados | `/tmp/gev2/anim` (77 MB) | sí: `python3 tools/gev2/bodies.py --all` y las alineaciones y el mate (`gev2-lineup`, `gev2-lineup-five`, `gev2-lineup-wedge`, `gev2-spain-dunk`); con el mismo código salen idénticos |
| Cuerpos del motor antiguo para comparar | `/tmp/gev2/anim-oldprod` (11 MB) | sí: `python3 tools/gev2/compare.py old-bundle` (46 s; según `COMPARISON.md`, salen idénticos byte a byte) |
| Proyecto empaquetado | `/tmp/gev2/bundle` | sí, `scripts/gev2-bundle.sh` |
| Imágenes de prueba del registro | `/tmp/gev2/out/bench/proof` (54 imágenes, 12 MB) | no hace falta: están copiadas en la carpeta del proyecto, `GRAPHICS_ENGINE_V2/pruebas/` |
| Captura de movimiento original | `/tmp/gev2/mocap` (536 MB) | descarga pública; solo hace falta para rehacer `motion/library.npz`, que sí está en el repositorio |
| Mallas originales de MakeHuman | `/tmp/gev2/mh` (143 MB) | descarga pública; solo para cambiar los cuerpos |

**Reglas que no cambian:** no publicar ni programar sin orden expresa; no generar voz ni gastar créditos sin permiso; nada de imágenes de terceros en el repositorio (es público);
nunca un sonido que recuerde a un bote; rojo solo para un error defensivo; como máximo dos gráficos a la vez.

## 6. Cola después de la V2.1 (23 de diciembre, tarde)
Orden de trabajo recomendado: primero lo que se nota en cada vídeo. Los códigos E son los de `STATUS_V21.md` §3.

| Prioridad | Qué | Por qué | Cómo se sabrá que está hecho |
|---|---|---|---|
| P0 | Que el propietario y un entrenador vean las cuatro películas en movimiento | nadie lo ha hecho; los jueces automáticos no juzgan si algo parece natural | sus notas, por escrito |
| P0 | Repetir el jurado a ciegas (V2 contra V2.1) | el límite semanal de uso del plan lo cortó el 23 de diciembre antes de que diera notas; no hay puntuación de la V2.1 | tres `marks.json` completos y la tabla de `jury.py score` en `BENCHMARK_RESULTS.md` §6 |
| P0 | Reel piloto con voz (`PILOT_SPAIN.md`), sin publicar, con `socialV21` | probar la cadena completa: voz, subtítulos, sonido, versión de prueba | un reel entero al lado del publicado |
| P1 | E09: capturar o conseguir con licencia cierres al tirador, primer paso y defensa que recupera | hoy esas piernas son calculadas; es el techo de la naturalidad | la biblioteca tiene al menos 10 clips de cada, con su licencia |
| P1 | E01: quitar los saltitos que quedan | los ve cualquiera a cámara lenta | `behaviour.py`: 0 `hops` en las jugadas `-b` |
| P1 | E02: carga y muñecas antes del mate | es el momento más mirado de la película | mediana de la muñeca por debajo de 45° y el balón delante del cuerpo |
| P1 | E08: cámara táctica más baja o encuadre 4:5 | un tercio de la imagen es suelo vacío | menos del 20 % por debajo del último pie |
| P1 | E05: pasar las jugadas antiguas a su versión `-b` (`spain`, `hammer`, `zone23`) | conservan fallos ya resueltos en las nuevas | 0 fallos de cuerpos, balón y defensa |
| P2 | Tarjeta gráfica: dibujar una película en el PC | 1,0 a 1,5 s por fotograma es el freno de todo | la misma película, con su tiempo |
| P2 | E06 y E07: barbas en sombra, dientes, público | solo se ve de cerca | un primer plano aceptado por el propietario |
| P2 | `edit_block.py` no tiene en cuenta la altura de una palabra colgada; `cueBox` (`cam/over.ts`) no lee la altura del subtítulo | avisos falsos o que faltan | un caso de prueba para cada uno |
| P3 | Un juez de "naturalidad" entrenado con las notas de personas | los de hoy cuentan fallos conocidos | acierta el orden que dan las personas en 8 de 10 parejas |

**Para no repetir trabajo:** una jugada nueva se hace con `play21.py`, sin tocar el motor. En la única prueba hecha, el esfuerzo bajo llegó a la misma nota que el máximo pero no gastó menos tokens (`STATUS_V21.md` §5): elige el esfuerzo por la dificultad, no por el ahorro. La música `cine-02` tiene sus golpes en 8,0 y 16,0 s, no en 7,5 y 15,5 como dice
`music/cinematic/library.json`; no se ha cambiado porque ese archivo lo usan los reels de siempre.
