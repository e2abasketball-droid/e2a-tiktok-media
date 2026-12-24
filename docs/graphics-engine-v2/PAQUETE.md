# E2A Graphics Engine V3.0 (candidato): cómo usar este paquete

Es una copia del motor en un commit concreto (`COMMIT.txt`). **V3.0 es un candidato; la versión estable sigue siendo la V2.1**: repositorio `e2a-tiktok-media`, commit `b48dbcb`.
La forma normal de trabajar es el repositorio, rama `claude/project-thread-ea4muq`. Este archivo sirve de copia de seguridad y para montar el motor en otra máquina.

| Carpeta | Qué hay |
|---|---|
| `template/src/gev2` | el motor: pista, jugadores, balón, luz, cámara, gráficos, montaje |
| `template/public/gev2` | modelos, texturas y mapas de los jugadores y del pabellón |
| `template/scripts` | exportador de vídeo, fotos, pruebas de imagen |
| `template/tactical/plays` | jugadas ya escritas (`gev2-…`), con las bandejas en carrera en `v3/` |
| `tools/gev2` | jugada, cuerpos, balón, sonido, montaje, control de calidad; las pruebas automáticas están en `tools/tests/test_gev2_*.py` |
| `docs/graphics-engine-v2` | guías (`GUIA_DE_USO.md`, `kit/`), estado (`V3_STATE.md`, `NOCHE_V3.md`), nota sobre 100 (`V3_RUBRIC.md`) y las 194 pruebas (`V3_TEST_TABLE.md`, `EXPERIMENT_LOG_V3_…`) |
| `music` | las dos músicas del reel y de la versión trial |

## Montarlo en una máquina nueva
Hace falta: Node 22, Python 3.11 o posterior con `numpy`, `scipy` y `pillow`, `ffmpeg`, unos 6 GB de memoria libre. Probado solo en Linux, en la nube, sin tarjeta gráfica; en Windows y con tarjeta gráfica **no está probado**.
```bash
cd template && npm ci && npx remotion browser ensure && cd ..
export GEV2_BROWSER=<ruta de chrome-headless-shell que acaba de instalar>        # en la máquina de la nube no hace falta
```
Con tarjeta gráfica, además, `export GEV2_GL=angle` y `CHROMIUM_WEBGL_RENDERER_OVERRIDE=` según el equipo: es lo primero que hay que medir.

## Un reel entero con una sola orden
```bash
python3 tools/gev2/pieces/make_reel.py tools/gev2/pieces/stories/zone-212-two-screens-v2.json --voice voice-A.flac --plays template/tactical/plays/v3 --out /tmp/reel                          # prueba rápida, media medida
python3 tools/gev2/pieces/make_reel.py tools/gev2/pieces/stories/zone-212-two-screens-v2.json --voice voice-A.flac --plays template/tactical/plays/v3 --out /tmp/reel --profile PRODUCTION     # el archivo para publicar
```
Hace los cuerpos, el sonido, el montaje, el aspecto V3, la película y el control final. Si se corta, la misma orden sigue donde estaba. No genera voz y no publica nada. La toma de voz no va en el paquete: está en la carpeta privada
del proyecto (`tactical-studio/two-screens-three-ways-v3/audio/`). Para un reel nuevo se copia la historia y se cambian textos, tiempos y jugadas: `docs/graphics-engine-v2/kit/LECTURAS.md`.

## Paso a paso (una jugada, una imagen)
```bash
GEV2_ARMSWING=1 python3 tools/gev2/bodies.py template/tactical/plays/v3/gev2-z212-cut.json --out /tmp/anim                    # cuerpos y balón: 1 min 20 s
cd template && GEV2_ATHLETES=/none GEV2_SEQ=/none GEV2_ANIM=/tmp/anim scripts/gev2-bundle.sh /tmp/bundle                     # 13 s
python3 ../tools/gev2/edit_frames.py montaje.json hoja.jpg --frames 505 --cols 1 --serve /tmp/bundle --full                 # una imagen: unos 18 s con otra película dibujándose a la vez
```
`montaje.json` es cualquier montaje cuyas jugadas estén todas calculadas en la carpeta de cuerpos (si falta una, el programa se para y dice cuál).

## Calidad y tiempo (reel de unos 40 s, 4 núcleos, sin tarjeta gráfica)
| Perfil | Para qué | Tiempo de dibujo |
|---|---|---|
| `PREVIEW` | mirar montaje y cámaras, media medida | unos 10 min |
| `PRODUCTION` | publicar | unos 35 min |
| `ULTRA` | portadas y reels especiales: dibuja a 1,5 veces la medida y con desenfoque de movimiento | 80 a 95 min |

## Pruebas automáticas
`OMP_NUM_THREADS=1 python3 -m pytest tools/tests -q -k gev2` (hace falta `pytest`; unos 2 minutos). Resultado con la V3: 245 en verde y 5 en rojo a propósito, defectos conocidos de jugadas antiguas (`STATUS_V21.md`, apartado 3): no se tocan para ponerlas en verde.

## Volver a la V2.1
Sin el aspecto V3: `--look none`. Opción por opción: `V3_STATE.md`, "Switches back to V2.1". Entera: el commit `b48dbcb`.
