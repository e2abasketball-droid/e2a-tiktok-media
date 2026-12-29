# Arquitectura

```
engine.config.ts   configuración central        EngineFilm.tsx · Overlay.tsx · entry.tsx   Remotion (composición E2ASportsEngine)
core/      shaders/surface · materials/library · lighting/{presets,rig} · cameras/library · physics/ball · renderer/mirror
           scene/{World,film,environment,crowd,signage,SportModule} · optimization/instancing
assets/environments   ENV_01 pista profesional · ENV_02 academia · ENV_03 estudio táctico
sports/    padel (pista, física, material, efecto) · basketball, tennis, football (interfaces)
tactical/  spec · draw · index · ghost-players · heatmaps · impact-effects
branding/  cargador; datos en public/e2a-engine/branding/<cliente>/brand.json
presets/ · quality/ · tests/ · documentation/
```
## Un fotograma
1. `World.render(v, frame)` busca el plano y el segundo de jugada. No guarda nada del fotograma anterior: cualquier orden y número de navegadores da el mismo resultado.
2. Coloca cuerpos, ropa, pala y bola desde datos precalculados (`*.anim.json`, 120 Hz; bola 480 Hz).
3. Cámara: claves del plano o cámara de la biblioteca; evita paredes, red y cuerpos; `keep` abre el campo hasta que entran los puntos pedidos.
4. Entorno y luz. En un `sweep` hay dos entornos cortados por el mismo plano y las luces se mezclan; la jugada no cambia.
5. Espejo del cristal elegido para el plano, gráficos tácticos y post: AO → profundidad de campo → bloom → exposición, tono (una sola vez), color, viñeta, nitidez, grano.
6. Títulos y subtítulos (React) encima.

## Qué se reutiliza y por qué
Atletas, piel, pelo, ropa, esqueleto y tubería de post vienen de `src/gev2` y `src/padel/v2`, ya aprobados. El motor los **importa sin modificarlos**; un cambio allí llega también aquí. Lo nuevo es pista, materiales, luces, entornos, espejo, física con efecto, pala, fieltro, cámaras, gráficos tácticos, marca y configuración.
`core/animation` y `core/postprocessing` no duplican código: remiten a `gev2/anim`, `gev2/Athlete`, `gev2/post`. No se migró a WebGPU: obligaría a rehacer todos los sombreadores aprobados sin ganancia medida.

## Límites conocidos
- La animación sale de un generador Python (`tools/padel/play002.py`), con apoyo de pies y agarre resueltos allí. El motor reproduce; todavía no crea jugadas nuevas desde TypeScript.
- La jugada del piloto conserva su vuelo aprobado, calculado **sin** efecto Magnus. El efecto visible es orientativo. La física nueva se usa en los vuelos hipotéticos.
- El espejo cubre 1 cristal por plano (2 en CINEMATIC); los demás usan un reflejo analítico del entorno, sin jugadores.
- Las caras son sencillas: evitar primeros planos de rostro.
