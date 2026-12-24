# EP10 con el motor nuevo: preparación

Base: V1 (59,2 s; no V2 FAST). 10 planos, 1374 imágenes. Probado en la nube con el motor en `3b3cfd80`.

## Gestos que hacen falta (jugador X3, segundos de la jugada)
| Plano (s del vídeo) | Jugada | Gesto | De / a | Voz |
|---|---|---|---|---|
| s4 (16,22–18,62) | `ep10-fail-g` | soplar (`exhale`, ya escrito) | 7,38–8,68 | |
| s4 | `ep10-fail-g` | **negar con la cabeza** (no está escrito en la jugada) | 7,45–8,40 | "He shakes his head" |
| s4 | `ep10-fail-g` | **brazos abiertos**, palmas arriba (`call`, ya escrito) | 8,68–9,78 | "He was my man" |
| s6 (21,94–26,91) | `ep10-listen-g` | **cabeza y ojos hacia el entrenador** todo el plano (en la prueba mira al balón mientras sale LISTENS) | 7,24–12,21 | "He listens" |
| s6 | `ep10-listen-g` | **mano al pecho** | 8,30–9,20 | "Different player" |
| s6 | `ep10-listen-g` | **manos abiertas al preguntar** | 10,45–11,90 | "He asks one question" |

La mano al pecho y la pregunta no aparecen al buscar en `ep10-listen.json`: el generador las pedía (`tap`, `call`), pero otra acción
(`face` 7,28–12,18) las pisó. En la V1 tampoco se ven.
Todos con el cuerpo orientado al banquillo (`face: 0.0`). Los otros 8 planos no necesitan gestos.

En s4 también debe mirar al banquillo al abrir los brazos (8,68–9,84).

## Archivos
- `mkplays.py` hace las tres jugadas `-g`: X2 persigue 20 cm más atrás (el balón le entraba 8,5 cm en la cabeza); en `xout2`, X4 llega 0,27 s
  más tarde a O3 (si no, el motor se para) y luego se aparta 16 cm. Mismos pases, tiro y segundos. X3 sigue mirando al banquillo hasta el corte.
- `fit_cams.py` -> `cams_ep10.json`: mismo ángulo y lente que la V1; cambian puntería y distancia, porque la V1 cortaba a jugadores.
- `spec_ep10.py`: planos y gráficos. `assemble_ep10.py`: monta los planos y prepara la composición original.

## Pasos en el equipo (tras `. ./env.sh`)
1. Jugadas `-g` a `repo/template/tactical/plays/`; añadir los gestos según la guía.
2. `python tools/gev2/bodies.py ep10-fail-g ep10-listen-g xout2-g --out "$WROOT/anim_ep10"` (en la nube: 60–110 s).
3. `bundle/ep10`, planos sueltos, `gev2-clip.mjs` a `frames_ep10/<plano>`, `assemble_ep10.py`, `render_film.mjs`, audio copiado del máster V1.
4. Las 4 fotos no están en el repositorio: originales en `library/photos/tim_duncan` y `library/photos/popovich`; redimensionar a los tamaños de `props.json`.

## Resultado de las pruebas
Errores de balón: `ep10-fail-g` 0, `xout2-g` 0, `ep10-listen-g` 1 (segundo 1,6; ese tramo no sale en el vídeo). Cuerpos superpuestos: 0.
El control de cámara sigue avisando de jugadores pequeños (8–10 % de alto, como en la V1) y de cortes por la posición de quien no lleva la acción.
Corregido respecto a la V1: la flecha SINK de s3 salía del lado contrario de la pista; en s10 no se veía al jugador con balón.
Decisión propia: el jugador que escucha (s6 a s10) es otro personaje, con el 12; el de la excusa lleva el 3. En la V1 eran el mismo.

Pendiente al dibujar: en s3 el rótulo BALL STILL HERE cae sobre el aro y el letrero de fondo; moverlo o quitar el letrero en ese plano.
