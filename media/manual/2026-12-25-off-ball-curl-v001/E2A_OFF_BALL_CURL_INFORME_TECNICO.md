# E2A_OFF_BALL_CURL_V001 — informe técnico breve

## 1. Generación gráfica elegida (norma permanente nueva)
- **Motor: E2A Graphics Engine gev2 V3** (look `v3`), la generación más avanzada **que ya está validada en producción**: es la del reel 2-3
  poste alto V002 publicado hoy y la de los remakes de Learn. No elegí la rama más nueva sin más: V3 mejora lo medido frente a V2.1
  (pie plantado 2,52 → 0,40 cm de deriva, cuerpos que se atraviesan 21 → 2 fotogramas, dedos dentro del balón ≈130 → 0–1) y ganó 27 de 30
  comparaciones a ciegas. V2.1 queda como respaldo.
- **La norma queda escrita** para que los próximos vídeos la usen solos: regla 14 de `CLAUDE.md` del repositorio de vídeo,
  `docs/graphics-engine-v2/ESTANDAR_GRAFICO_VIGENTE.md` (pipeline recomendado, qué queda obsoleto, cómo se promueve una generación futura),
  Knowledge Hub (`docs/sistemas/produccion-video.md` + CHANGELOG) y memoria del proyecto. Rama `claude/project-thread-ipzwiq` en ambos
  repositorios, sin fusionar.
- **Obsoleto para vídeos nuevos (se conserva como respaldo, nada borrado):** motor Tactical3D «legacy» con atletas v33, Realism V2–V3.3,
  Motion Engine V4, el aspecto HORNS V2 como look 3D. Másteres aprobados de Learn: sin tocar.

## 2. Qué mejora este reel respecto a los anteriores
- **Jugada construida, no dibujada:** escenario con defensa reactiva (el defensor persigue por detrás, el pívot de ayuda se queda a 1 m),
  bloqueo `down` legal (bloqueador parado con los dos pies antes del contacto), curl por el hombro del bloqueo con velocidad limitada en la
  curva. Lo comprueba el motor: orden de eventos, bloqueo legal, cortador libre ≥ 1 m en la recepción, 0 errores de balón, 0 cuerpos solapados.
- **Gráficos con datos reales:** la separación en el suelo es la distancia medida cada fotograma (0,91 m en el contacto, 1,19 m al soltar el
  pase, 1,26 m en la recepción); la ventana de pase tiene la anchura de la holgura medida y solo existe desde "the passing window" hasta la
  recepción; el pase real libra a todos los defensores por 0,26 m (el más cercano, X4, el defensor del pasador).
- **Títulos inteligentes:** `placement.py` mira cada fotograma de cada título y elige sitio y tamaño sin tapar jugadores, balón, aro, rutas ni
  subtítulos; si no cabe lo reduce o lo cambia de sitio ("GREAT MOVEMENT" bajó de 92 a 70 px y pasó a la derecha).
- **Nunca más de dos gráficos a la vez:** las cuatro etiquetas de rol se encadenan con la voz (base → ala-pívot → alero + pívot).
- **Cámara principal a 26° de lado** en vez de desde detrás: la anchura de la pista pasa a profundidad y los diez jugadores salen más grandes.
- **Render en dos pasadas:** la imagen 3D (ULTRA) se dibuja una vez y los títulos van encima; cambiar un título cuesta ~3 minutos.
- **Sonido:** una toma continua, música licenciada 17 dB bajo la voz con subidas en el congelado, en "key", en la canasta y en el final;
  8 efectos de la librería E2A (sin botes ni zapatillas: la librería no tiene y la regla de la casa lo prohíbe por defecto).

## 3. Componentes reutilizables nuevos
| Componente | Para qué |
|---|---|
| `tools/gev2/pieces/offball.py` | Formato "acción sin balón" de 9 escenas para cualquier corte + bloqueo + pase (reparto configurable) |
| `tools/gev2/pieces/offball_audio.py` | Sonido del formato: voz continua procesada, cama musical con golpes en momentos de la película, SFX E2A, mezcla −14 LUFS |
| `tools/gev2/pieces/stories/off-ball-curl.json` | Historia de ejemplo (cortes, cámaras, títulos, etiquetas encadenadas, subtítulos) para copiar |
| `tools/gev2/tactics/scenarios/obc/gev2-obc.json` | Escenario 5c5 del corte por línea de fondo + bloqueo indirecto + curl |
| `docs/graphics-engine-v2/kit/OFFBALL.md` | Guía y comandos del formato |
