# Próximos pasos del Graphics Engine V2

Fecha: 23 de diciembre de 2026. Para el propietario: apartados 1 y 2. Para la próxima Claude: apartado 5. La lista completa de tareas está en `ACTIVE_TASK_QUEUE.md`.

## 1. Lo que tiene que decidir el propietario
Si una pregunta se queda sin respuesta, se aplica la columna "mientras tanto": nada se rompe por esperar.

| # | Pregunta | Recomendación | Mientras tanto |
|---|---|---|---|
| 1 | ¿Qué aspecto será el de E2A? | Tres con un trabajo cada uno, todos en la misma pista: `signatureV2` para el reel diario, `tacticalPro` para explicar, `cinematic3d` para el gancho y la portada | los reels siguen con el aspecto actual |
| 2 | ¿Quién puntúa a ciegas? | Dos personas que no hayan construido nada (por ejemplo, el propietario y un entrenador), con la escala de `BENCHMARK_RESULTS.md`, 15 imágenes sin nombre de motor | no se dice "es mejor" en ningún sitio, solo cifras |
| 3 | ¿Hacemos un reel piloto? ¿Con qué jugada? | Sí: uno, completo, con voz y subtítulos, **sin publicar**, puesto al lado del mismo reel hecho con el motor actual | el motor nuevo queda en su rama |
| 4 | ¿Cuándo se fusiona? | Después del piloto aprobado, y como opción que se pide por su nombre, no como sustituto automático | nada en `main` |
| 5 | Seis dudas de baloncesto (abajo) | que conteste un entrenador antes del piloto | las jugadas se usan solo para pruebas |
| 6 | ¿Se conecta el PC con tarjeta gráfica? | Útil, no urgente. Lo primero sería usar la tarjeta para las portadas y los congelados con luz de fotografía, no Unreal | portadas en la nube, unos dos minutos cada una |
| 7 | ¿El ataque va de azul o de blanco? | De blanco, como en los reels publicados, cuando la jugada acaba en la zona o hay planos cercanos: dentro de la zona el blanco se separa del suelo 58 y el azul 22 (en la madera es al revés: 35 y 63). Se cambia con una línea | azul contra blanco en `signatureV2`, como está |
| 8 | ¿Qué imágenes de prueba guardamos? | Las de la carpeta de pruebas (unas 50, 12 MB), en la carpeta del proyecto, no en el repositorio | se pierden cuando se apague esta máquina |

**Las seis dudas de baloncesto** (`TACTICS_V2.md` §8)
1. Uno contra uno (`gev2-iso`): el tiro tras bote sale con un defensor a 0,8 m; el pase a la esquina de X4 vale más. ¿Qué lectura enseña el vídeo?
2. Spain (`gev2-spain`): la ayuda de X3 llega tarde y la finalización tiene un defensor a 0,7 m, mientras la esquina débil es el hombre más libre. ¿Se queda así?
3. Zona 2-3 (`gev2-zone23`): O2 está solo a 2,9 m en el ala y O3 a 2,4 m en la esquina, y los dos pasan. ¿Demasiado generosos? El sitio del poste medio en la zona es criterio nuestro.
4. Hammer (`gev2-hammer`): el pase sale con X4 a un brazo de distancia. Bien como lectura tardía; ¿vale como modelo para jóvenes?
5. Rotación (`gev2-rotation`): X3 deja la zona un segundo antes del pase. ¿Demasiado pronto?
6. La redacción FIBA sobre bloqueos no se ha podido contrastar en directo. ¿Quién la confirma?

## 2. Qué falta para usarlo en producción
Ninguna casilla está marcada: ese es el estado real.
- [ ] Ramas de la ola 3 unidas, con todas las pruebas en verde. <!-- OLA3 -->
- [ ] Jurado a ciegas hecho y mejor que el motor actual en lo que importa: comprensión, jugadores, movimiento, composición.
- [ ] Propietario: aspecto elegido y piloto aprobado, por escrito en la conversación.
- [ ] Una exportación completa a 1080x1920 con su tiempo real y sin fallos de imagen.
- [ ] Cero FAIL de cuerpos, balón y táctica en la pieza que se vaya a usar.
- [ ] Ninguna zapatilla, camiseta ni valla que parezca de otra marca (la zapatilla propia está en `gev2/w3-fix`; falta mirar las piezas terminadas).
- [ ] Cadena completa unida: voz de Nathaniel en una toma, subtítulos blancos sincronizados, sonido de la biblioteca de E2A, -14 LUFS, versión modificada de prueba, portada.
- [ ] Licencias leídas por una persona (`LICENSES.md`): captura de movimiento de Carnegie Mellon (pide reconocimiento), cuerpos MakeHuman CC0.
- [ ] Vuelta atrás probada: el mismo reel se puede sacar con el motor actual sin tocar nada.
- [ ] `CLAUDE.md` y `docs/e2a-video-memory/` puestos al día por quien dirige.
- [ ] El fallo antiguo de `test_narrator.py` reparado, para que una prueba en rojo vuelva a significar algo.

## 3. Orden propuesto
1. Unir la ola 3 y rellenar las marcas `OLA3` de estos documentos (`grep -rn OLA3 docs/graphics-engine-v2`).
2. Enseñar al propietario las cuatro piezas y las hojas antes / ahora; pedirle las decisiones 1 a 3.
3. Jurado a ciegas. Escribir las notas en `BENCHMARK_RESULTS.md`, también las malas.
4. Corregir solo lo que el jurado y el entrenador señalen (P0 y P1 de la cola).
5. Reel piloto completo. Comparar tiempo, coste y resultado con el actual.
6. Decidir la fusión.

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
python3 tools/gev2/bodies.py gev2-under --out $GEV2_ANIM                        # cuerpos nuevos en unos 8 s; "final ball errors 0"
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
| Cuerpos calculados | `/tmp/gev2/anim` (77 MB) | sí: `python3 tools/gev2/bodies.py --all` (71 s); con el código de `5c0d912` salen idénticos, comprobado <!-- OLA3: la rama de cuerpos cambia el código. En `/tmp/gev2/anim`, las cinco jugadas `gev2-*` y el mate ya son nuevas (05:51, idénticas a las que calcula la copia unida); las cinco antiguas son de las 03:55: `bodies.py --all` después de fusionar, y empaquetar otra vez. Añadir a la lista `gev2-lineup`, `gev2-lineup-wedge` y `gev2-spain-dunk` --> |
| Cuerpos del motor antiguo para comparar | `/tmp/gev2/anim-oldprod` (11 MB) | sí: `python3 tools/gev2/compare.py old-bundle` (46 s, rama `gev2/w3-compare`; según `COMPARISON.md`, salen idénticos byte a byte) |
| Proyecto empaquetado | `/tmp/gev2/bundle` | sí, `scripts/gev2-bundle.sh` |
| Imágenes de prueba del registro | `/tmp/gev2/out/bench/proof` (unas 50 imágenes, 12 MB) | en parte; conviene copiarlas a la carpeta del proyecto |
| Captura de movimiento original | `/tmp/gev2/mocap` (536 MB) | descarga pública; solo hace falta para rehacer `motion/library.npz`, que sí está en el repositorio |
| Mallas originales de MakeHuman | `/tmp/gev2/mh` (143 MB) | descarga pública; solo para cambiar los cuerpos |

**Reglas que no cambian:** no publicar ni programar sin orden expresa; no generar voz ni gastar créditos sin permiso; nada de imágenes de terceros en el repositorio (es público);
nunca un sonido que recuerde a un bote; rojo solo para un error defensivo; como máximo dos gráficos a la vez.
