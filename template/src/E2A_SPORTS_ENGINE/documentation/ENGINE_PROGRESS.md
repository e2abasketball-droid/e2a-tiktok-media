# Estado del motor

| Fase | Estado |
|---|---|
| 1 Auditoría del piloto anterior | hecha; originales intactos |
| 2 Arquitectura y configuración | hecha |
| 3 Materiales y luces | hecha: 12 y 3 |
| 4 Pista y escenarios | hecha: ENV_01, ENV_02, ENV_03 |
| 5 Jugadores y material | pala y bola nuevas; cuerpos y ropa reutilizados |
| 6 Animación y física | física nueva con pruebas; animación reutilizada (qc002) |
| 7 Gráficos tácticos | hecha |
| 8 Cámaras y post | hecha: 12 cámaras, 4 calidades |
| 9 Optimización | hecha en CPU; **falta medir en la RTX 4070** |
| 10 Integración del piloto | hecha: social y educativo |
| 11 Renders y QA | hecha: vertical, horizontal y demo; ver PERFORMANCE_REPORT y QUALITY_CHECKLIST |
| 12 Documentación | hecha |

## Pendiente
- Medir en el PC de referencia (RTX 4070 Laptop): `gpu`, segundos por fotograma, VRAM, número de procesos.
- Generar jugadas nuevas: hoy se crean con `tools/padel/play002.py`. Faltan animaciones de bandeja, víbora, remate, globo, chiquita y bajada; su vuelo de bola ya existe.
- Separar de `World.ts` lo propio de pádel al construir el segundo deporte.
- Fuentes por marca. Caras y manos de más detalle.

## Continuar en otra sesión
1. `cd template && npm ci`; regenerar cuerpos y ropa si faltan (`tools/padel/athlete/`; no se versionan).
2. `node src/E2A_SPORTS_ENGINE/tests/run.mjs` y `npx tsc --noEmit -p .`
3. `node scripts/e2a-engine.mjs bundle` y un render PREVIEW con `--every 30`.
