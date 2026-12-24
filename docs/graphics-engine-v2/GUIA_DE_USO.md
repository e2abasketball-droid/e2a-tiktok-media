# Guía de uso: de una idea a un reel terminado

> **Camino corto (V2.1):** una jugada es un archivo y una orden. `python3 tools/gev2/play21.py docs/graphics-engine-v2/kit/jugada.json --out /tmp/mi-jugada --draft`. Cómo se escribe el archivo: `kit/JUGADA.md`. Los estilos
> nuevos son `socialV21` (reels) y `tacticalV21` (explicar). Estado, cifras y defectos: `STATUS_V21.md`. Los diez pasos de abajo siguen valiendo cuando se quiere controlar cada parte.

**Para el propietario:** lee el apartado 1 (qué se hace en cada paso), el 2 (elegir el aspecto) y el 6 (qué no hacer). No hace falta entender los comandos.
**Para una Claude futura:** los comandos están ejecutados el 23 de diciembre de 2026, en este orden y con el ejemplo del kit (`gev2-under`). Cópialos y cambia el nombre de la jugada.
No repitas la investigación: primero `EXPERIMENT_LOG.md` (qué se probó y qué falló), después esta guía.

> **Estado:** el motor nuevo está en una rama aparte. No es el motor de producción, no sustituye a ningún valor por defecto y nada de lo que sale de aquí se publica sin una orden expresa del propietario.

## 0. Preparar (una vez por sesión)
```bash
cd <carpeta del repositorio>/template
export OMP_NUM_THREADS=1 GEV2_ANIM=/tmp/gev2/anim               # carpeta de los cuerpos calculados; usa una tuya si hay más gente trabajando
CAM="node --experimental-strip-types --no-warnings --import ../tools/lab/ball/json_hook.mjs scripts/gev2-cam.mts"
FX="node --experimental-strip-types --no-warnings --import ../tools/lab/ball/json_hook.mjs scripts/gev2-vfx.mts"
B=/tmp/gev2/bundle/mio                                          # "bundle" = el proyecto empaquetado para el navegador que dibuja
```
Hace falta: `template/node_modules` instalado, los cuerpos de jugador en `template/public/gev2/athletes` (están en el repositorio), Python con numpy y scipy.
Dibujar imágenes usa toda la máquina: todos los programas de dibujo pasan solos por un turno (`tools/gev2/lock.sh`). Si hay cola, esperan.

## 1. Los diez pasos
Tiempos de una máquina de 4 núcleos sin tarjeta gráfica. Del paso 1 al 8 no se dibuja nada en alta calidad: todo junto es alrededor de un minuto de cálculo.

### Paso 1. Escribir la jugada (0,6 s)
Un *escenario* dice quién hace qué y cuándo. La defensa no se dibuja a mano: el programa la mueve según la cobertura elegida y con tiempo de reacción humano.
```bash
python3 ../tools/gev2/tactics/scenario.py ../docs/graphics-engine-v2/kit/escenario.json
```
Copia `kit/escenario.json`, cambia el `id` (empieza por `gev2-`), los jugadores y las acciones. Lo más importante es `expect`: ahí escribes lo que el vídeo va a **afirmar**
("el tirador está libre"). Si no es verdad en metros, el programa dice FAIL. Sale `template/tactical/plays/<id>.json`. Formato completo: `TACTICS_V2.md`.

### Paso 2. Comprobar el baloncesto (1 s)
```bash
node --experimental-strip-types --no-warnings scripts/test-play.mts tactical/plays/gev2-under.json     # 13/13 en el ejemplo
python3 ../tools/gev2/tactics/strip.py gev2-under                                                      # la jugada desde arriba en viñetas: /tmp/gev2/out/tactics/gev2-under.jpg
```
**Mira las viñetas.** Aquí se arregla el baloncesto; después es caro. Si un control dice FAIL, está mal la jugada o la frase, no el control. En el ejemplo pasó: "el tiro tras bote queda libre" era falso
contra una defensa hundida (defensor a 0,87 m) y se cambió la jugada.

### Paso 3. Sacar la inteligencia táctica (0,2 s)
```bash
python3 ../tools/gev2/tactics/intel.py gev2-under          # escribe <id>.intel.json: bloqueos, ventajas, ayudas, ventanas de pase, con metros y segundos medidos
```
Los gráficos leen este archivo: así ningún rótulo dice algo que no pasa en la jugada.

### Paso 4. Calcular los cuerpos y el balón (unos 39 s)
```bash
mkdir -p $GEV2_ANIM && python3 ../tools/gev2/bodies.py gev2-under --out $GEV2_ANIM
```
Al final escribe un resumen. Tiene que decir `final ball errors 0` y `0 frames of overlapping bodies`. El control de calidad del paso 9 mira además manos y pies y dice quién, dónde y cuándo.
Si dos cuerpos se atraviesan, cambia en el escenario el camino (`via`), el sitio (`spot`) o el segundo del bloqueador y repite los pasos 1 a 4 (unos 39 s). En el ejemplo hicieron falta 19 variantes:
el camino de llegada quitó un fallo y mover el bloqueo 9 cm quitó los otros dos.

### Paso 5. Empaquetar (3 a 20 s, cada vez que cambian el código o los cuerpos)
```bash
scripts/gev2-bundle.sh $B
```
Con una jugada o unos cuerpos nuevos hay que volver a empaquetar. Si alguien está dibujando con ese paquete, usa otra carpeta.
Cuidado: si en la máquina existe `/tmp/gev2/athletes` (el taller donde se construyen los jugadores), el paquete coge **esos** jugadores y no los del repositorio, sin avisar.
Para usar solo lo que está en el repositorio: `GEV2_ATHLETES=/nada GEV2_SEQ=/nada scripts/gev2-bundle.sh $B`.

### Paso 6. Corte automático (7 s)
```bash
$CAM auto gev2-under auto.json --style signature --seconds 12      # propone planos con su motivo ("idea", "detail", "payoff")
$CAM check auto.json                                               # jugadores cortados, balón tapado, cortes en mal momento, tirones de cámara
$CAM previs auto.json auto.jpg 12 6                                # viñetas con muñecos sencillos, sin dibujar de verdad
```
Es un **borrador**: enseña qué planos funcionan. El montaje final lo decide una persona. `$CAM presets` lista los 12 planos y 10 movimientos; `kit/camaras.json` explica cuándo usar cada uno.

### Paso 7. Efectos tácticos (0,4 s)
```bash
$FX direct gev2-under fx.json --anims $GEV2_ANIM                   # propone una idea por momento; nunca más de dos gráficos a la vez
$FX list                                                           # los 26 efectos
```
Ojo: este comando no lee `$GEV2_ANIM`. Sin `--anims` avisa "simple camera" y usa una cámara peor.

### Paso 8. Montaje y títulos (5 s y 1 s)
La forma corta es una *receta*: nombres en vez de cientos de líneas. La del kit dura 9 s y ocupa 18 líneas.
```bash
python3 ../tools/gev2/kit.py list                                                                # todo lo que tiene nombre en el kit
python3 ../tools/gev2/kit.py expand ../docs/graphics-engine-v2/kit/receta.json edit.json         # receta -> montaje completo
node scripts/gev2-export.mjs edit.json x.mp4 --lint                                              # normas: tiempo de lectura, zonas seguras, dos gráficos como máximo
$CAM check edit.json
python3 ../tools/gev2/edit_block.py edit.json bloque.png --every 24                              # el montaje en cajas, sin dibujar
python3 ../tools/gev2/edit_frames.py edit.json hoja.jpg --every 15 --cols 7 --serve $B           # fotogramas reales a media medida (0,3 s cada uno más la cola)
```
**Con otra jugada** se copia `kit/receta.json` y se cambian: `play`; los tres tramos `time` (segundo del plano, segundo de la jugada); `key` (el momento que la cámara tiene que enseñar) e `ids`
(quién tiene que verse); y los textos. Los segundos salen de `<jugada>.intel.json`. Probado con `gev2-hammer`: plano 1 de 1,5 a 3,0 s (la ayuda sale), plano 2 de 3,4 a 4,5 (bloqueo en 3,95),
plano 3 de 4,5 a 6,4 (triple). El primer intento cortaba con el pase en el aire y el control lo dijo; bastó cortar 0,1 s más tarde.

**Si un subtítulo cae sobre las piernas**, se le pide a la cámara más sitio abajo: `"safe": {"b": 0.29}` dentro de `view` (así está el tercer plano del kit). En planos muy cercanos no: los jugadores salen pequeños y `$CAM check` avisa.

Textos en inglés, cortos y de entrenador. Una sola idea a la vez. No cortar durante el contacto de un bloqueo ni con el balón en el aire: el control lo marca como FAIL.

### Paso 9. Borrador y control de calidad
```bash
node scripts/gev2-export.mjs edit.json borrador.mp4 --preset draft --serve $B
python3 ../tools/gev2/flash.py borrador.mp4                                                      # destellos
python3 ../tools/gev2/qc/run.py --spec edit.json --video borrador.mp4 --out qc                   # seis jueces: cuerpos, balón, táctica, cámara, gráficos, imagen
```
Abre `qc/qc.jpg` y **mira el borrador entero en un móvil**. Con la receta del kit todos los controles estaban en verde y al mirarla (9 s, a media medida) salieron tres cosas que ningún control dice: un subtítulo
encima de las piernas del tirador (corregido con `safe`), el antetítulo sobre la cabeza del defensor del fondo (corregido con uno más corto) y mucha madera vacía debajo en el plano táctico (D07).
Las dos correcciones se han comprobado con figuras sencillas y con los controles; **falta verlas dibujadas**. PASS significa "ningún juez encontró un fallo que conoce", no "aprobado".

### Paso 10. Exportar
```bash
node scripts/gev2-export.mjs edit.json final.mp4 --preset reel --serve $B --step 14               # antes: una de cada 14 imágenes, para mirar una hoja; después --step 2 (medio borrador); lo dibujado se aprovecha
node scripts/gev2-export.mjs edit.json final.mp4 --preset reel --serve $B                        # tiktok, shorts, learn (16:9), square (4:5), master (ProRes)
```
Tiempo real de los prototipos, de principio a fin y con otros programas en marcha: Tactical Pro (20 s) 17 minutos; Signature V2 (18 s) 22 minutos. A ese ritmo, un reel de 40 s son 35 a 50 minutos de máquina.
Se puede parar y seguir, y si cambias el montaje solo se repiten los fotogramas afectados. Si vuelves a calcular los **cuerpos**, el exportador no lo nota: guarda antes
el `anim` viejo y pide que se quiten solo los fotogramas en los que algo visible se mueve más de 3 píxeles (0,4 s):
`python3 ../tools/gev2/redraw.py montaje.json --old viejo.anim.json --new nuevo.anim.json --frames final.mp4.frames --delete`. Después exporta otra vez.
El sonido se añade en el campo `audio` del montaje (archivos que ya existen; se ajusta solo a -14 LUFS).
La voz sigue el proceso de siempre (Nathaniel, una sola toma, controles de narración): este motor no genera voz ni música.
El control se repite sobre el archivo terminado: `python3 ../tools/gev2/qc/run.py --spec edit.json --video final.mp4 --out qc` (unos 12 s) y `python3 ../tools/gev2/flash.py final.mp4`.

## 2. Elegir el aspecto
| Quiero | Estilo | Sala y suelo | Cuidado |
|---|---|---|---|
| el reel de cada día | `signatureV2` | la casa E2A, arce claro, luz cálida | nada especial |
| un gancho, una portada, el final de la jugada | `cinematic3d` | casa de noche, roble ahumado, una luz fuerte | no para explicar: parte de la silueta azul se pierde |
| explicar con gráficos | `tacticalPro` | sala tranquila sin público, arce mate | poco ambiente para el primer segundo |

Los tres son la misma pista: se puede enseñar en uno y rematar en otro dentro del mismo vídeo. Se cambian en la receta con `"look"`.
Para tocar solo una cosa: `"light"` (nombres de `kit/luces.json`; `medida` dice cuánto se separan del suelo atacante / defensor / balón, más es mejor, con 18 / 18 / 25 como mínimo) o `overrides`. Otras ocho direcciones existen (`darkElite`, `nightGlass`,
`whiteLab`...) y están valoradas en `EXPERIMENT_LOG.md`, grupo ART. Hojas para comparar, una imagen real por nombre:
```bash
python3 ../tools/gev2/kit.py sheet looks looks.jpg --serve $B --cols 3        # también: luces, camaras, equipaciones
```

## 3. Equipación y colores de un club
1. Copia la entrada `albor` (club inventado) de `kit/equipaciones.json` con otro nombre y cambia los colores: `jersey` camiseta, `side` lateral, `trim` ribete, `number` dorsal, `outline` borde del dorsal,
   `shorts`, `stripe` franja, `sock`, `shoe`, `sole`, `word` texto del pecho. `O` = ataque, `X` = defensa.
2. Colores de la pista en la misma entrada, `court`: `key` zona, `circle` círculo central, `apron` franja de fondo, `word` y `wordColor` rótulo.
3. Comprueba que los dos equipos se distinguen también en gris (sol en la pantalla, personas daltónicas):
```bash
python3 ../tools/gev2/kit.py colours '#0E5A4A' '#F3EFE4'                      # 61, OK. Rojo contra verde da 9: demasiado parecidos
python3 ../tools/gev2/kit.py sheet equipaciones ropa.jpg --serve $B --cols 3
```
4. En la receta: `"kits": "albor"`.

**¿Ataque de azul o de blanco?** Medido desde la cámara táctica (`LOOK.md`, distancia de color al suelo, más es mejor): sobre la madera, azul 59 y blanco 32; dentro de la zona pintada, azul 22 y blanco 58.
Si la jugada acaba en la zona o hay muchos planos cercanos, viste el ataque de blanco: `"kits": "e2a-blanco"` en la receta.

Regla de oro: un equipo claro contra uno oscuro. No juntar `white` con `lab` ni `navy` con `black`. Si la camiseta se pierde sobre la zona, aclara **la zona**, no la camiseta.
La valla y la base de la canasta siguen llevando E2A. El escudo o el nombre de un club real solo con su permiso; el rojo queda reservado para errores defensivos.

## 4. Portada
```bash
python3 ../tools/gev2/kit.py expand ../docs/graphics-engine-v2/kit/portada.json portada.json
python3 ../tools/gev2/edit_frames.py portada.json prueba.jpg --frames 6 --cols 1 --serve $B                      # prueba a media medida, con una franja de datos arriba
python3 ../tools/gev2/edit_frames.py portada.json prueba.jpg --frames 6 --cols 1 --serve $B --full --keep portada # la imagen limpia de 1080x1920 es portada/f00006.jpg
```
Con luz de fotografía (Cycles; necesita `/opt/venv-bpy`). Una prueba de 540x960 cuesta unos 11 s de dibujo; a tamaño completo, unos dos minutos:
```bash
python3 ../tools/gev2/kit.py expand ../docs/graphics-engine-v2/kit/portada.json plano.json --shot 1     # solo el plano, sin títulos
node ../tools/gev2/cycles/export.mjs plano.json /tmp/portada --frames 6 --shutter 0.04
/opt/venv-bpy/bin/python ../tools/gev2/cycles/render.py /tmp/portada foto.jpg --samples 16 --no-blur                # prueba rápida: --scale 0.5 --samples 8
python3 ../tools/gev2/kit.py expand ../docs/graphics-engine-v2/kit/portada.json portada_foto.json --photo foto.jpg # la misma receta: la foto debajo y los mismos títulos encima
python3 ../tools/gev2/edit_frames.py portada_foto.json prueba.jpg --frames 6 --cols 1 --serve $B --full --keep portada_foto
```
Un gesto claro, un balón visible, una frase de dos a cuatro palabras. El título no tapa caras ni balón.

## 5. Dónde vive cada cosa
| Qué | Carpeta | Guía |
|---|---|---|
| Jugadas y su inteligencia | `template/tactical/plays/gev2-*.json`, `*.intel.json` | `TACTICS_V2.md` |
| Escenarios | `tools/gev2/tactics/scenarios/`, `docs/graphics-engine-v2/kit/escenario.json` | `TACTICS_V2.md` |
| Cuerpos y balón calculados | `$GEV2_ANIM` (no están en el repositorio: se recalculan en unos 39 s por jugada) | `MOTION_V2.md`, `BALL_V2.md` |
| Jugadores, ropa, pista, salas, luces, estilos | `template/src/gev2/` | `ATHLETES_V2.md`, `LOOK.md`, `RENDER_CORE.md` |
| Cámaras | `template/src/gev2/cam/` | `CAMERA.md` |
| Efectos tácticos | `template/src/gev2/vfx/` | `VFX.md` |
| Títulos, transiciones, exportación | `template/src/gev2/edit/`, `template/scripts/gev2-export.mjs` | `EDIT.md` |
| Portadas con luz real, archivos para otros programas | `tools/gev2/cycles/` | `CYCLES.md` |
| Control de calidad | `tools/gev2/qc/run.py` | `CAMERA.md` |
| Comparar con el motor antiguo | `tools/gev2/compare.py` (imágenes), `tools/gev2/compare_numbers.py` (cifras) | `COMPARISON.md` |
| Jurado a ciegas y ficha con sus notas | `tools/gev2/jury.py`, `tools/gev2/matrix_sheet.py`, instrucciones en `kit/jurado.md` | `BENCHMARK_RESULTS.md` §2b |
| Máscaras de equipos y de jugadores y profundidad, para otro editor | `tools/gev2/passes.py` | `EDIT.md` §6 |
| Recetas con nombre | `docs/graphics-engine-v2/kit/`, `tools/gev2/kit.py` | esta |
| Piezas de la noche | `tools/gev2/pieces/` | apartado 8 |
| Licencias de lo que no es nuestro | - | `LICENSES.md` |
| Pruebas automáticas | `tools/tests/test_gev2_*.py` | abajo |

```bash
OMP_NUM_THREADS=1 python3 -m pytest tools/tests -q -k gev2                       # desde la raíz; 1,5 a 2 minutos. Por partes: -k "gev2 and (ball or look)"
cd template && npx tsc --noEmit -p .                                             # 0 errores
for f in scripts/test-gev2-cam.mts src/gev2/edit/edit.test.mts src/gev2/vfx/vfx.test.ts scripts/test-gev2-athletes.mjs scripts/test-gev2-stands.mjs; do
  node --experimental-strip-types --no-warnings --import ../tools/lab/ball/json_hook.mjs --test $f | grep -E "^# (pass|fail)"; done      # 25, 16, 12, 6 y 5; la de cámaras tarda más de un minuto
```

## 6. Qué NO hacer
- **No publicar ni programar nada** sin una orden expresa en la conversación actual. Un PASS no es un permiso.
- No unir esta rama a `main`, no cambiar valores por defecto de producción, no tocar las jugadas anteriores a `gev2-*`.
- No subir imágenes de partidos reales, marcas de otros ni datos de jugadores: el repositorio es público.
- No poner más de dos gráficos a la vez, ni pantalla partida, ni rojo si no es un error defensivo, ni caja detrás de los subtítulos.
- No añadir sonido de bote de balón, nunca. Tampoco nada rítmico que lo parezca.
- No corregir un FAIL cambiando el límite del control.
- No enseñar en `cinematic3d` ni usar `noirRim` durante una jugada.
- No copiar un vídeo 9:16 a 16:9: cámaras y textos se rehacen.
- No lanzar dos dibujos a la vez ni saltarse `lock.sh`: la máquina se queda sin memoria y salen imágenes blancas.
- No repetir lo que ya falló: está en `EXPERIMENT_LOG.md`.

## 7. Mensajes que asustan y qué significan
| Mensaje | Causa | Arreglo |
|---|---|---|
| `holds pictures of another version of the engine` (salida 4) | empaquetaste otra vez el proyecto, o cambió el tamaño | borra `<salida>.mp4.frames` y repite; `--keep` solo si sabes que esas imágenes siguen valiendo. Si solo cambió el montaje no hace falta nada: el exportador repite los fotogramas afectados |
| `ENOENT ... <jugada>.anim.json` | faltan los cuerpos o el paquete es anterior | paso 4 y luego paso 5 |
| `simple camera, cam/ not used` | falta `--anims` en el paso 7 | añade `--anims $GEV2_ANIM` |
| `FAIL cut-contact` | el corte cae en el choque del bloqueo | corta 0,2 s antes |
| `reading: ... stands 2.15 s, needs 2.27 s` | el texto está poco tiempo | alarga el texto o quita palabras |
| `JOIN FAILED` (salida 5) | dos trozos de versiones distintas | borra la carpeta de fotogramas |
| `through each other` | dos cuerpos se atraviesan | separa los caminos en el escenario o cambia el plano |
| salen otras zapatillas u otras caras que en la guía | el paquete cogió los jugadores de `/tmp/gev2/athletes` | paso 5, con `GEV2_ATHLETES=/nada` |
| el programa no hace nada durante minutos | espera su turno de dibujo | normal; mira quién lo tiene con `ps aux` |

## 8. Las piezas de la noche: una orden cada una
Cada programa escribe el montaje completo en segundos, sin dibujar. Después se sigue desde el paso 8 (`--lint`, hoja, borrador).
| Pieza | Para qué | Dura | Orden (desde la raíz) |
|---|---|---|---|
| SIGNATURE | el reel de cada día; sirve para cualquier jugada con un final y dos acciones antes (bloqueo, ventaja, ayuda…); cómo usarlo con la próxima jugada: arriba en el propio programa | 17 s, con mate 18 s | `python3 tools/gev2/pieces/signature.py gev2-spain-dunk --out <carpeta>` |
| CINEMATIC | un duelo contado como una película; con otra jugada sale un primer borrador | 17 s | `python3 tools/gev2/pieces/cinematic.py gev2-iso edit.json` |
| TACTICAL | una lección; otra jugada = una entrada en `LESSON` (tres marcas y ocho textos cortos). Solo la idea, sin pregunta ni cierre: `gev2-zone23 --chain`, 7 s | 20 s | `python3 tools/gev2/pieces/tactical.py gev2-rotation --out edit.json` |
| SHOWCASE | película interna que enseña lo que sabe hacer el motor | 55 s | `python3 tools/gev2/pieces/showcase.py edit.json` |
| ANTES / AHORA | el motor de hoy y el nuevo en el mismo recorrido, ocho capítulos; antes hay que dibujar las imágenes viejas (`python3 tools/gev2/compare.py plates`) | 32 s | `python3 tools/gev2/pieces/before_after.py edit.json` |
| ESTILOS | el mismo instante en los once estilos, un corte cada seis golpes de la música | 34 s | `python3 tools/gev2/pieces/styles_film.py edit.json` |

`tools/gev2/pieces/beatfilm.py` es la base para montar sobre música: se escribe en golpes de compás, no en segundos. Ninguna de estas piezas lleva voz.
