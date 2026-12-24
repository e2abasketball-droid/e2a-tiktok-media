# EP10 con el motor nuevo: TERMINADO (24-12-2026, dibujado en la nube)

Base: V1 (59,2 s; no V2 FAST). 10 planos, 1374 imágenes (unos 13 minutos a 0,55 s por imagen, más unos 44 s de arranque por plano).
Motor en `3b3cfd80`. Gestos: `gestos_mindset_v3.zip` (guía `GUIA_OTROS_VIDEOS_v3.md`). Los `.anim.json` de `anim_ep10/` ya llevan los gestos de la v3.

## Pasos en el equipo (tras `. ./env.sh`; cada trabajo pesado con `render.lock`)
1. `plays/*-g.json` a `repo/template/tactical/plays/`; `anim_ep10/*.anim.json` a `$WROOT/anim_ep10` (comprobar `MD5.txt`). Los cuerpos ya llevan los gestos: **no hace falta calcular nada**.
2. Desde `repo/template`: `GEV2_ANIM="$WROOT/anim_ep10" node ../../bundle_x.mjs ../../bundle/ep10`.
3. `python spec_ep10.py --plates <source/plates.json> --plays <plays> --out specs_ep10 --bundle bundle/ep10` (necesita `cams_ep10.json` al lado).
4. Cada plano: `gev2-clip.mjs specs_ep10/<plano>.json frames_ep10/<plano>/ --serve bundle/ep10`.
5. `assemble_ep10.py`, `bundle_film.mjs`, `render_film.mjs`; audio copiado del máster V1 sin tocar.
6. Las 4 fotos no están en el repositorio: originales en `library/photos/tim_duncan` y `library/photos/popovich`; redimensionar a los tamaños de `source/props.json`.

## Gestos (X3, segundos de la jugada, en `v33gesture`)
| Plano | Gesto | De / a |
|---|---|---|
| s4 (16,22–18,62) | de espaldas: soplar + negar con la cabeza | 7,38–8,68 / 7,45–8,45 |
| s4 | se gira, brazos abiertos con palmas arriba, mira al entrenador | 8,60–10,38 |
| s6 (21,94–26,91) | de pie, tranquilo, mira al entrenador | todo el plano |
| s6 | mano al pecho | 8,30–9,35 |
| s6 | palmas arriba al preguntar | 10,40–12,38 |

Si se cambian: editar `mkplays.py`, ejecutarlo sobre las jugadas originales de `plays/` y volver a pasar solo `gestures.py`.

## Cambios respecto a la V1
- Jugadas: X2 persigue 20 cm más atrás (el balón le entraba 8,5 cm en la cabeza). En `xout2`, X4 llega 0,27 s más tarde a O3 (si no, el motor se para) y luego se aparta 16 cm. Mismos pases, tiro y segundos.
- Cámaras: mismo ángulo y lente; cambian puntería y distancia, porque la V1 cortaba a jugadores.
- s3: la flecha SINK salía del lado contrario de la pista. s10: no se veía al jugador con balón. s2: el rótulo NO SINK duraba una imagen.
- Dorsales de la V1 (el número del jugador). Decisión propia: quien escucha (s6 a s10) es otro personaje, con el 12.
- Sin letrero en la línea de fondo, para que se lean los títulos.

## Comprobado en la nube
- Balón con gestos: `ep10-fail-g` 0 errores, `xout2-g` 0, `ep10-listen-g` 1 (segundo 1,6; ese tramo no sale en el vídeo). Cuerpos superpuestos: 0.
- 10 imágenes de s4 y s6 y 5 de los demás planos con los gestos y dorsales finales.
- El control de cámara sigue dando FAIL: jugadores pequeños (8–10 % de alto, como en la V1), "cámara en la grada" en s4 y s6 (no tapa nada) y algún jugador secundario cortado.
- Sin ver aún en movimiento: la negación con la cabeza es de espaldas y en las imágenes fijas apenas se nota; vista en el plano 4 dibujado: se lee.

## Cómo se dibujó (en la nube, sin el ordenador)
- `nube/draw.py`: dos procesos con `CHROMIUM_WEBGL_RENDERER=lavapipe-patched` y `CHROMIUM_LAVAPIPE_THREADS=2`, trozos de 60 imágenes, reanudable. Unos 1,2 s por imagen.
- `nube/finish.py`: planos, composición original de la V1 (rama `claude/project-thread-xycu53`) y montaje. Máximo dos procesos de montaje a la vez (tres agotan la memoria).
- Fotos (41,34-54,74 s): sacadas del máster V1. La V1 usó copias oscurecidas que no se guardaron; con las originales el tramo no queda igual.
- Audio: copiado de la V1 sin recodificar (mismo MD5).
- Logos del suelo: sin los de las esquinas y el central al 40 % (`court.logo`), porque tapaban OPEN, WIDE OPEN, CONTESTED y un subtítulo.
- `../planos_dibujados/`: las imágenes de cada plano.
