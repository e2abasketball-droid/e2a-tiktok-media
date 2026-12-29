# E2A Sports Graphics Engine · V1.0

Motor 3D modular para vídeos deportivos de E2A, sobre Remotion 4 + three.js + React. Un vídeo es **un archivo JSON**: planos, tiempos, cámara, entorno, luz, gráficos y textos. El módulo de pádel está completo; baloncesto, tenis y fútbol son interfaces.

| Documento | Para qué |
|---|---|
| GRAPHICS_ENGINE_ARCHITECTURE | carpetas, flujo de un fotograma, qué se reutiliza |
| MATERIAL_LIBRARY · LIGHTING_PRESETS · CAMERA_LIBRARY | bibliotecas y sus parámetros |
| SPORTS_PHYSICS | modelo de la bola: qué está verificado y qué es aproximado |
| TACTICAL_GRAPHICS · BRANDING_GUIDE | lenguaje táctico e identidad por cliente |
| PERFORMANCE_REPORT · QUALITY_CHECKLIST | medidas reales y control de calidad |
| FUTURE_SPORTS_INTEGRATION · CHANGELOG · ENGINE_PROGRESS | cómo seguir |

## Uso (desde `template/`)
```bash
node scripts/e2a-engine.mjs gpu
node scripts/e2a-engine.mjs bundle
node scripts/e2a-engine.mjs render pelicula.film.json salida --quality PREVIEW --every 15
node scripts/e2a-engine.mjs render pelicula.film.json salida --quality ULTRA --workers auto
node src/E2A_SPORTS_ENGINE/tests/run.mjs
```
Los fotogramas son archivos sueltos: si el render se corta, el mismo comando sigue donde estaba. Se cierra con `tools/e2a_engine/mix.py` (sonido) y `tools/padel/finish.py` (MP4 y controles).

## Configuración central
`engine.config.ts` define deporte, cliente, preset, entorno, calidad, cámara, luz, materiales, gráficos y salida. Orden: valores por defecto ← preset ← bloque `engine` de la película.
```json
{"engine": {"sport": "padel", "client": "e2a", "preset": "educational", "environment": "ENV_01", "quality": "ULTRA", "materials": {"turf": {"color": "#17407A"}}},
 "shots": [{"id": "saque", "from": 0, "to": 4, "time": [[0, 2.6], [4, 4.7]], "camera": {"use": "CAM_01"}, "sweep": {"to": "ENV_03", "t0": 1, "t1": 2.4},
   "tac": [{"k": "ghost", "on": "R1", "at": 3.4, "t0": 2, "t1": 4}]}]}
```
`time` une segundos de vídeo con segundos de jugada: cámara lenta, congelado y repetición son solo esas parejas. Ejemplo completo: `tests/films/e2a-sports-engine-demo.film.json`.

## Regla de uso
Los vídeos deportivos nuevos y compatibles usan este motor por defecto. Lo ya aprobado (gev2, estudio de pádel V1 y V2, baloncesto) no se toca ni se migra sin orden del propietario.
