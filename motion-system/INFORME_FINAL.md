# E2A MOTION DESIGN SYSTEM v1 — Informe final (27 dic 2026)

Rama: `claude/project-thread-l3zia9` del repo `e2a-tiktok-media` (subida, **sin fusionar**, nada publicado, 0 € gastados,
0 créditos de ElevenLabs). Vídeos y galerías: `/mnt/project-files/E2A_MOTION_DESIGN_SYSTEM/`.
Punto de entrada para cualquier sesión: `CLAUDE.md` regla 14 → `motion-system/README.md` → skill `e2a-motion-design`.

## Los 20 entregables
| # | Entregable | Estado | Dónde |
|---|---|---|---|
| 1 | 6 skills verificadas | LottieFiles, Three.js (9) y GSAP (6) instaladas en el proyecto (solo markdown + licencia, sin scripts); Remotion ya disponible como plugin `remotion:*`; HyperFrames e Impeccable solo como referencia (motivo en el registro) | `.claude/skills/`, `motion-system/vendor-skills/` |
| 2 | Registro de versiones y dependencias | commits de cada repo, licencias, cómo se instaló; añadidas solo dependencias exactas 4.0.539 de Remotion (transitions, shapes, paths, layout-utils) + gsap 3.15.1 | `motion-system/skills-registry.json` |
| 3 | Skill central | coordinadora en 11 pasos | `.claude/skills/e2a-motion-design/SKILL.md` |
| 4 | Biblioteca de motion graphics | 119 componentes catalogados (nombre, descripción, ejemplo, parámetros, duración, entrada/salida, usos, cuándo no, coste, compatibilidad, tests, estado) | `motion-system/CATALOG.md`, `catalog/*.json`, `template/src/mds/` |
| 5 | 30 transiciones | 30 funcionales: 23 candidatas, 7 experimentales | `MdsTransitionGallery` · `transitions/` |
| 6 | Tipografía cinética | 13 componentes con jerarquía y colocación que evita sujetos (experimentales) | `MdsTypeGallery` · `type/` |
| 7 | Gráficos deportivos | 22 (marcador, reloj, resultados, comparación, barras, clasificación, contrato, traspaso, dinero, mapa de tiro, radar, mapas…) siempre con `source` | `MdsSportsGallery` · `sports/` |
| 8 | Animación de fotos | 11 componentes + recorte local (rembg), sin zooms automáticos ni deformación | `MdsPhotoGallery` · `photo/` |
| 9 | Recursos 3D | 12 (balón, trofeo, medalla, camiseta, marcador, logo, texto extruido, globo, escenario, teléfono…) | `Mds3DGallery` · `three/` |
| 10 | Subtítulos | los 8 estilos pedidos + pista genérica + detector de conflictos con sujetos (10 entradas) | `MdsSubtitleStyles` · `subs/` |
| 11 | Perfiles de edición | 7 (Tactical, Coaching Lab, Weekly, Stories, Creative Studio, Team Tours, Learn) | `motion-system/profiles/` |
| 12 | Sincronización audiovisual | puntos de sync, pausas, energía, ducking, mezcla A/B/C (−14 LUFS) | `tools/mds/mds_audio_sync.py`, `mds_mix.py` · `audio/` |
| 13 | Control de calidad | `mds_qc.py` (formato, negros, congelados, parpadeo, saltos de color, audio, sonoridad, determinismo), auditoría de dirección de arte, 111 tests | `tools/mds/` |
| 14 | Seis demos | A showreel 54,7 s · B táctica antes/después · C Weekly 27,5 s · D E2A × OSE 17,3 s · E comercial ×3 identidades · F Learn 16:9 | `demos/` |
| 15 | Antes / después | B (Twirl V2) y F (Learn 004), secuenciales, sin pantalla dividida en juego | `demos/B_tactical`, `demos/F_learn` |
| 16 | Remotion vs GSAP vs HyperFrames | 3 escenas × 3 tecnologías, medido | `motion-system/benchmarks/RESULTS.md` · `lab/` |
| 17 | Documentación | 16 documentos por categoría + convenciones | `motion-system/docs/`, `CONVENTIONS.md` |
| 18 | Catálogo visual | hojas de contacto por módulo | `motion-system/showcase/` |
| 19 | Limitaciones | abajo | — |
| 20 | Rutas | este documento + `motion-system/README.md` | — |

## Decisión técnica propuesta (pendiente de vuestro OK)
Remotion sigue como compositor principal. GSAP solo dentro de Remotion mediante `useGsapValues` (línea de tiempo pausada,
resultado idéntico bit a bit entre renders). HyperFrames renderiza clips cortos ~2× más rápido, pero no reutiliza
nuestro React/three.js y una escena no fue exactamente determinista: solo como ruta opcional de clips offline.
Unreal no se migra: Three.js para insertos y gráficos 3D de edición; Unreal/gev2 para jugadas realistas.

## Prueba obligatoria con sesión nueva
Un agente sin contexto encontró el sistema (CLAUDE.md → README → skill), eligió perfil Weekly y `sp.money-magnitude`
sin inventar datos, renderizó una tarjeta correcta (auditoría 98/100) y dejó el repo limpio. Sus observaciones ya
están corregidas (perfil Weekly, nota de fuentes, tarjetas sin voz).

## Limitaciones reales y errores pendientes
- **Vídeo de referencia**: no ha llegado; el análisis plano a plano (apartado 5) está pendiente.
- Nadie ha escuchado aún las mezclas de las demos: solo están medidas (−13,8 a −14,8 LUFS, TP ≤ −1,2).
- Una escena 3D que sale con una transición diseñada pierde un fotograma (`present()` vuelve a montar el lienzo): de momento salir con corte.
- 7 transiciones y las 13 piezas de tipografía siguen experimentales; nada está "approved" (solo vosotros podéis aprobar).
- Los renders anteriores a este informe salieron en `yuvj420p`; `render.sh` ya genera yuv420p estándar. Recodificar antes de subir cualquier demo.
- Demo C es solo tipografía (sin fotos con derechos claros); Demo D lleva la música de referencia de V004 (licencia desconocida) y "co-founder" debe confirmarse.
- Demo F: los masters de Learn no tienen franja libre para subtítulos; es la principal mejora a planificar.
- Las demos A y D muestran caras de fundadores y jugadores menores: uso interno hasta revisar derechos.
- Fuentes: el MDS usa el sistema Barlow del Elite Standard; la regla 4 de CLAUDE.md (Anton + Inter) queda para episodios antiguos. Confirmad si queréis otra cosa.
- Numeración: la rama ipzwiq también añade una "regla 14" (estándar gráfico gev2); al fusionar ambas habrá que renumerar.

## Qué necesitamos de vosotros
1. Ver las demos y decir qué componentes pasan a "approved".
2. Aprobar (o no) la decisión técnica Remotion + GSAP / HyperFrames opcional.
3. Decidir si se fusiona la rama a `main`.
4. Enviar el vídeo de referencia para el análisis plano a plano.
