# E2A INNOVATION LAB: estado centralizado

> Registro único para Claude y ChatGPT. Fuente: Master Prompt V001 del propietario (19 dic 2026, 18:35 UTC).
> Última actualización: **2026-12-20 ~22:00 UTC** (sesión autónoma de 8 h, oleadas A–D: ver §10 y `SESSION_2026-12-20_INFORME_FINAL.md`).
> Regla de este archivo: solo se marca algo como hecho si hay evidencia (commit, archivo, test o render). Lo no verificado se dice.

## 0. Dónde está todo (léelo primero)

| Qué | Dónde | Visible para ChatGPT |
|---|---|---|
| **Código del Lab** | repo `e2abasketball-droid/e2a-tiktok-media`, rama **`claude/project-thread-r27ykq`** (NO en `main`, sin PR) | Sí, si se abre esa rama (por defecto el conector mira `main`) |
| Este estado + evidencias | `docs/innovation-lab/` en esa misma rama; copia en el Knowledge Hub (rama `claude/project-thread-r27ykq`, PR a `main`) | Sí |
| Vídeos, previews, informes privados | carpeta privada del proyecto Claude `/mnt/project-files/E2A_INNOVATION_LAB/` (START_HERE, BACKLOG.json, RUN_LOG, NEXT_ACTION, checkpoints, A_…G_) | **No** (no está en GitHub; los MP4 no se suben a un repo público) |
| **Showroom privado (20 dic)** | Artifact privado: https://claude.ai/artifact/VyPva5ddojE7hhqwwLifZm (originales en `SHOWROOM/` de la carpeta privada) | No (privado del propietario) |
| Prototipo interactivo | Artifact privado "Read the Defense": https://claude.ai/artifact/Sas3K9tR3zhBc7P4stVcnw | No (privado del propietario) |

Por qué ChatGPT no lo encontraba: todo el código está en una rama `claude/*` sin fusionar y los entregables visuales están en la carpeta
privada del proyecto, no en GitHub. Nada se ha fusionado a `main` porque el Master Prompt lo prohíbe sin autorización.

### Commits del Lab (rama `claude/project-thread-r27ykq`, base `main` d72d150)
| commit | contenido |
|---|---|
| `3a5b3fed` | A2/A4: reglas ampliadas de balón/pase/cuerpo, 12 fixtures deterministas, runner de suite, catálogo de jugadas |
| `3c31384a` | F1: prototipo Read the Defense (3 escenarios validados, validador, build de un solo archivo, tests) |
| `a2e209bc` | B01/D01: tablero 2D sobre el sampler canónico, 5 técnicas, config de marca blanca + demo de explainer (composiciones opt-in) |
| `00d9dc54` | este registro de estado + evidencias re-ejecutadas + `tools/lab/learn_manifest.py` |
| `9a7760ce` | D02 marca blanca 3D desde un JSON + A2b gate con código de salida (ver §9) |

Cambios locales sin sincronizar al iniciar esta revisión: **ninguno** en el código (rama local = `origin`, `git status` limpio, HEAD a2e209bc).
Solo existían fuera de git: el script del manifiesto Learn (`/home/user/lab/learn_manifest.py`, ahora en `tools/lab/`) y datos de G en la
carpeta privada. Los MP4 de previews no se versionan (repo público, regla de binarios).

## 1. Estado por proyecto

| Proyecto | Estado real | Evidencia | Siguiente acción concreta |
|---|---|---|---|
| **A Basketball Engine** | A2 QC_PASS, A2b gate QC_PASS, A4 CANDIDATE, A3 BLOQUEADO | suite 12/12 (re-ejecutada 19 dic 20:30 UTC), baseline de 20 jugadas reales, gate rc 0/1 verificado | decisión de entrenador sobre el pase "pocket" (§5) y después jugadas corregidas con id nuevo |
| **B Creative Lab** | B01a PREVIEW (5 de 20 técnicas) | 5 fichas JSON + 5 MP4 renderizados (blackdetect 0) | B01b: T01/T03/T06/T07/T08 + A/B frente al estilo actual |
| **C Content Factory** | IN_PROGRESS en su propio hilo (Point Guard V002) | ver memoria `e2a-point-guard-ep01` | C1 catálogo editorial (~140 ideas) |
| **D Client Studio** | D01 PREVIEW; **D02 PREVIEW (Lote 2)** | 2 MP4 2D + 2 MP4 3D de marca blanca, generados desde un JSON por identidad | D03: overlays tácticos y voz con la marca del cliente; demo Matchday/Academy |
| **E Learn Platform** | E1 CANDIDATE; E2 READY (no empezado) | manifiesto 60 masters | E2: módulo de muestra en rama de e2a-web (sin deploy) tras decisiones de hosting/acceso/precio |
| **F Interactive** | F1 CANDIDATE | validador 12/12, e2e Playwright sin errores de consola | revisión de entrenador de las 3 respuestas; F2 preguntas 4-5 |
| **G Growth Intelligence** | G01 CANDIDATE | 26 reels reales de Metricool (lectura), 3 hipótesis, 3 experimentos | ventana fija 72 h para comparar; separar main vs trial |

## 2. Archivos y componentes creados (todos en la rama `claude/project-thread-r27ykq`)

**A Engine**
- `tools/lab/e2a_ball_rules_ext.py`: 8 reglas opt-in: PASS_TARGET_TEAMMATE, PASS_LANE_CLEAR, CATCH_ARRIVAL, CATCH_CONTROL, HOLDER_DISTANCE,
  DRIBBLE_POCKET, BODY_OVERLAP, SHOT_ORIENTATION. Filas NOT_COVERED explícitas: FOOT_SKATE, HAND_BALL_CONTACT_RADIUS, OVERLAY_ANCHOR.
- `tools/lab/ball_fixtures.py`: 12 casos sintéticos F01–F12 (2 limpios, 10 con violación plantada).
- `tools/lab/run_ball_suite.py`: ejecuta validador base (`tools/e2a_ball_control.py`) + extensiones sobre fixtures o jugadas reales.
- `tools/lab/play_catalog.py`: catálogo de 10 conceptos / 23 variantes con sha, último commit, duración, roles y resultado de suite.
- `tools/tests/test_lab_ball_suite.py`: tests unitarios (fixtures + Read the Defense).

**F Interactive**
- `interactive/read-the-defense/index.html` (JS sin dependencias, canvas, teclado 1-3/espacio/R/N, aria-live, puntuación local),
  `scenarios.json` (schema `e2a.interactive.scenario/v1`, 3 preguntas, estado CANDIDATE), `build_single.py`, `README.md`.
- `tools/lab/build_read_the_defense.py`, `tools/lab/validate_read_the_defense.py`.

**B Creative / D Client (Remotion, composiciones opt-in; no cambian defaults)**
- `template/src/lab/Board.tsx` (media pista SVG sobre `sample()` canónico), `LabTechniques.tsx` (comp `LabTechnique` T02/T04/T05/T10/T11 y
  comp `LabTacticalDemo`), `brandkit.ts` (BrandConfig, E2A + 2 identidades demo, contraste WCAG), `cards/tec-lab-T*.json`.
- `template/src/Root.tsx`: +2 composiciones al final (`LabTechnique`, `LabTacticalDemo`).

**E Learn**
- `tools/lab/learn_manifest.py` (añadido en este lote): manifiesto desde punteros LFS + SRT, sin descargar vídeo.

## 3. Prototipos funcionales y vídeos generados (carpeta privada `/mnt/project-files/E2A_INNOVATION_LAB/`)

| Entregable | Ruta | Duración / tamaño | Estado |
|---|---|---|---|
| Read the Defense (HTML único) | `F_INTERACTIVE/read-the-defense.html` + artifact privado | 239 KB | CANDIDATE, revisión de entrenador pendiente |
| Capturas e2e | `F_INTERACTIVE/02_question1.png`, `04_resolution.png` | | |
| Técnica T02 freeze + dim | `B_CREATIVE/previews/T02.mp4` | 4.8 s | PREVIEW |
| Técnica T04 anillo anclado | `B_CREATIVE/previews/T04.mp4` | 3.6 s | PREVIEW |
| Técnica T05 ventana de pase verificada | `B_CREATIVE/previews/T05.mp4` | 4.8 s | PREVIEW |
| Técnica T10 título con máscara | `B_CREATIVE/previews/T10.mp4` | 2.4 s | PREVIEW |
| Técnica T11 contador de espacio medido | `B_CREATIVE/previews/T11.mp4` | 4.8 s | PREVIEW |
| Explainer marca blanca Northcourt (concept) | `D_CLIENT/LAB-D01_tactical_explainer_NORTHCOURT_concept.mp4` | 9.0 s | PREVIEW |
| Explainer marca blanca Harbour (concept) | `D_CLIENT/LAB-D01_tactical_explainer_HARBOUR_concept.mp4` | 9.0 s | PREVIEW |
| Hoja A/B identidades | `D_CLIENT/AB_identities_and_techniques_sheet.png` | | |
| **3D marca blanca Northcourt (concept)** | `D_CLIENT/LAB-D02_3D_whitelabel_NORTHCOURT_concept.mp4` | 8.6 s, 1080x1920, sin voz | PREVIEW (Lote 2) |
| **3D marca blanca Harbour (concept)** | `D_CLIENT/LAB-D02_3D_whitelabel_HARBOUR_concept.mp4` | 8.6 s, 1080x1920, sin voz | PREVIEW (Lote 2) |
| Hoja comparativa 3D | `D_CLIENT/LAB-D02_3D_identities_sheet.png` | | |
| Manifiesto Learn | `E_LEARN/learn_manifest.json/.md` | 60 masters | CANDIDATE |
| Memoria de experimentos | `G_GROWTH/G01_experiment_memory.md`, `reels_sample.csv`, `g_summary.json` | 26 filas | CANDIDATE |

Nada de esto está publicado. 0 créditos de ElevenLabs. Metricool solo en lectura.

## 4. Pruebas ejecutadas y resultados reales

| Prueba | Resultado | Cuándo |
|---|---|---|
| Fixtures A2 (`ball_fixtures.py --out` + `run_ball_suite.py --fixtures`) | **12/12** se comportan como se espera; F03 es un hueco conocido del validador base (DRIBBLE_CONTACT no detecta un bote que nunca toca el suelo; lo cubre DRIBBLE_POCKET) | re-ejecutado 19 dic 20:30 UTC ([evidencia](evidence/A2_fixtures_suite_2026-12-19.md)) |
| Jugadas reales (20) | 16 limpias; fallan spain-a-roll y spain-b-pop (PASS_LOWER_BODY + PASS_ORIENTATION), zone23-a-nail (BALL_CONTINUITY), zone23-b-skip (PASS_LOWER_BODY). En el catálogo (23) también zone23-c-slow y e2al5-broken-good | 19 dic ([evidencia](evidence/A2_real_plays_baseline.md)) |
| Validador Read the Defense | **12/12 PASS** (RTD-001 O4 4.96 m libre vs O5 1.3 m; RTD-002 O5 4.46 vs O4 1.29; RTD-003 espacio de tiro 2.08 m) | re-ejecutado 19 dic 20:30 UTC ([evidencia](evidence/F1_read_the_defense_validation.md)) |
| `pytest tools/tests/test_lab_ball_suite.py` | 2 passed | 19 dic 20:30 UTC |
| Suite completa `tools/tests` | 146 passed, **1 fallo preexistente** (`test_narrator::test_params_one_take_and_tags_only_on_change`, existía antes del Lab: Audio System V2 vs etiquetas por frase), 2 skipped | 19 dic (Ola 1) |
| `tsc --noEmit` en `template/` | 0 errores | 19 dic 20:30 UTC |
| Playwright e2e Read the Defense (420x900) | flujo completo, 0 errores de consola, progreso final "2/3 correct" | 19 dic (Ola 1) |
| Renders B/D | 7 MP4, blackdetect 0, fotogramas revisados | 19 dic (Ola 1) |

## 5. Trabajo pendiente y errores detectados

- **Calidad de jugadas existentes** (detectado por A2): spain-a-roll, spain-b-pop, e2al5-broken-good pasan sin cuadrar cadera/cuerpo al
  pasador (spain-a: O1→O5 a 55° del cuerpo, límite 35° para pase de pecho). Hipótesis probada en el Lote 2: activar `squareUp/catchV2`
  NO lo arregla (spain-a pasa a 12/15). Es un pase "pocket" al bloqueador que rueda, normal en baloncesto real: hace falta decisión
  de entrenador (¿estilo `pocket` con límite ~60° o re-coreografiar hombros?) antes de tocar validador o jugada; zone23-a-nail tiene un salto de balón; zone23-b-skip/c-slow pase sin cuadrar. Corregir como jugadas nuevas (A2b).
- **Huecos del validador** (declarados, no cubiertos): patinaje de pies (FOOT_SKATE), radio mano-balón, anclaje de overlays.
- Read the Defense: 3 preguntas (el brief pedía 5); respuestas sin revisar por entrenador.
- Learn: duraciones del manifiesto salen del SRT (aproximadas), 17 masters sin SRT.
- G: métricas acumuladas, no ventana fija; trial vs main no distinguible; solo Instagram.
- A3 (puente Unreal): necesita el PC Windows del propietario; regla NoAI de MetaLab (no leer ni pegar curvas ni `samples*.json`).
- Test preexistente `test_narrator` falla (no lo causó el Lab; no tocado).

## 6. Ramas de GitHub

| Desarrollo | Repo / rama | Estado |
|---|---|---|
| Todo el código del Lab (A, B, D, F, E-script, este estado) | `e2a-tiktok-media` / `claude/project-thread-r27ykq` | empujada, sin PR, sin fusionar |
| Copia de este estado para ChatGPT | `e2a-ai-knowledge-hub` / `claude/project-thread-r27ykq` (PR a `main`, sin fusionar) | ver §9 |
| Base white-label 3D reutilizada en D02 | `e2a-tiktok-media` / `claude/project-thread-9f1gpo` (Studio V4/V5: temas y kits por marca) | se trajeron a la rama del Lab solo los cambios opt-in de 5 archivos de motor (Athlete, Court3D, Scene, Tactical3D, brandTheme) |
| C Point Guard V002 | su propio hilo y rama (`claude/project-thread-e0967w`) | fuera de este registro |
| e2a-web, E2A-Unreal-Studio, e2a-learn-masters | solo lectura | sin cambios |

## 7. Próxima acción por proyecto (orden de prioridad del propietario: utilidad comercial, calidad audiovisual, reutilización)

1. **D03** (comercial): demo de marca blanca con overlays tácticos (T04/T05 en 3D) + Matchday/Academy; reutiliza D02.
2. **A2b** jugadas corregidas cuando el entrenador decida el criterio del pase pocket; usar el gate en cada vídeo nuevo.
3. **B01b** 5 técnicas más, integrables en el motor 3D.
4. **F2** preguntas 4-5 desde jugadas validadas (no inventar jugadas).
5. **E2** módulo Learn en e2a-web (bloqueado por decisiones del propietario).
6. **G-E01..E03** en sombra cuando haya contenido nuevo.
7. **A3** Unreal cuando el PC Windows esté disponible.

## 8. Decisiones que necesita el propietario
- Revisión de entrenador de las 3 respuestas de Read the Defense.
- E2: hosting, autenticación y precio del módulo Learn.
- Si alguna demo de marca blanca puede enseñarse a clientes (hoy todas son "concept", identidades inventadas).

## 9. Lote 2 (19 dic): qué se hizo, con evidencia

**D02 Marca blanca 3D desde un único JSON** (utilidad comercial + reutilizable en cualquier vídeo 3D)
- Un cliente = un archivo `template/src/lab/brands/<ID>.json`. `template/src/lab/whitelabel3d.tsx` deriva sin código por cliente:
  equipaciones 3D (casa con la identidad, rival neutro con contraste garantizado, nunca rojo), tema del motor (acento, gradas, fondo,
  logo central) y aspecto de pista (zona en el color del club). Se registra en los registros opt-in del motor (`KITS_BRAND`, `THEMES`).
- `tools/lab/make_brand_crest.py`: escudo monograma generado si no hay logo autorizado (nunca se redibuja un logo ajeno).
- `tools/lab/gen_brand3d_props.py`: jugada validada (por defecto horns-rp-a-help, 15/15 en A2) + marca → props de la composición `LabBrand3D`.
- Instrucciones de alta de cliente: `template/src/lab/brands/README.md`.
- Evidencia: `tsc` 0 errores; 2 renders de 8.6 s (753 s y 740 s de render a concurrency 4), blackdetect 0, tiras de fotogramas revisadas.
- Error detectado y corregido en el lote: el primer render (cámara con acercamiento) dejaba al tirador fuera de cuadro al final; se
  cambió a cámara que hace paneo (sin zoom) hacia el lado del pase antes del tiro, y se volvió a renderizar.
- Limitaciones honestas: sin voz ni música (demo muda), jugadores pequeños en plano general vertical, sin overlays tácticos 3D todavía,
  identidades inventadas y marcadas "concept".

**A2b Gate de calidad de jugadas** (calidad audiovisual de todos los vídeos futuros)
- `tools/lab/run_ball_suite.py --plays <id o ruta.json> ...` ahora devuelve código de salida 1 si una jugada real falla (antes siempre 0)
  y acepta rutas a jugadas candidatas fuera de la biblioteca. Verificado: horns-rp-a-help rc=0, spain-a-roll rc=1.
- Hallazgo: ver §5 (pase pocket de spain-a/b necesita criterio de entrenador).

**Sincronización:** commits `00d9dc54` y `9a7760ce` empujados a `origin/claude/project-thread-r27ykq`. Sin PR, sin fusiones, sin
publicaciones, 0 créditos, 0 €.

## 10. Sesión autónoma de 8 h (20 dic 2026, 18:08 UTC →): oleadas A–D
Informe completo con tablas: `docs/innovation-lab/SESSION_2026-12-20_INFORME_FINAL.md`. Commit final **423b3ccb** (empujado).
Pruebas al cierre: 470 pytest pasan (+1 fallo previo del narrador), 21+22+6 JS, test-stable-marker, `tsc` 0 errores (tras las Olas E y F; ver §9–§10 del informe).

| Oleada | Ramas `lab/*` integradas | Qué dejó (docs de cada una en `docs/innovation-lab/<área>/`) |
|---|---|---|
| A | ball, audio, camera, mg, qc, playbook, vi3d, client, overlay | Ball State V2 + FIBA pasos; audio_qc2 (duck/rank) + 8 plantillas; smart_camera; 26 MG; qc2 + 28 regresiones; board→play; VI3D; Brand Engine v2 + 4 marcas; causa raíz del parpadeo + `episode.stableOverlays` |
| B | integ, factory, anim, research | `shot.vi` en Tactical3D + project3d.ts; Video Factory (12 puertas); Motion V5 (`play.motionV5` en rig.ts); pose / motion matching / decision_sim |
| C | playfix, vi2, factory2, cine2, decision | falso positivo de bote corregido + jugadas `*-v2`; analytics2 (PnR, rotaciones, espaciado), labelLayout, budget; portada Anton, SRT, MG, benchmark; cut_planner + 16:9; decision_sim v2 (no default) + rtd_check |
| D | integ2, anim2, pb2v, client2 | `shot.vi.deoverlap/budget`; feasible.py + lint_play.py + jugadas `*-v3`; pb2v.py (pizarra→vídeo); onboard_brand.py + pitch_pack.py + marca E_SCHOOL |

Todo opt-in; sin marcas, salida idéntica (Tactical3D comprobado píxel a píxel, rig.ts por sha). Ningún máster, jugada aprobada,
default de producción, tarea programada o publicación tocados. 0 créditos, 0 €.
Próxima acción y decisiones: §6–§7 del informe final y `NEXT_ACTION.md` en la carpeta privada.

## 11. Sesión 2 de 10 h (21 dic 2026, 23:05Z →): oleadas 1–7
- Brief del propietario "10-HOUR AUTONOMOUS DEVELOPMENT SESSION" (equipos A–I, proyectos P1–P11). 36 equipos en 7 oleadas, todos fusionados en `claude/project-thread-r27ykq`.
- Evidencia final: pytest 880 pasan (7 omitidas, 1 fallo previo de narrator deseleccionado), 8 suites JS rc 0, tsc 0.
- Informe: `docs/innovation-lab/SESSION_2026-12-21_INFORME_FINAL.md`. Galería privada S2: https://claude.ai/artifact/Bj5vVgqwzFn6NjwGTZXWcA. Vista previa: `/mnt/project-files/E2A_INNOVATION_LAB/SHOWROOM/S2/`.
- Recursos: 429 créditos ElevenLabs (5 tomas de estilo, flujo 72ytn3rSRBJYRzJEe5zS, nunca regenerar), 0 €.
- Nada publicado, nada fusionado a producción, ningún contacto. Decisiones pendientes: §14 del informe.


## 12. Operación Graphics Engine V2 (23 dic 2026, 00:23Z → 11:08Z)
- Brief del propietario "OPERATION GRAPHICS ENGINE V2". Motor gráfico nuevo en `template/src/gev2/` y `tools/gev2/`, rama `claude/project-thread-ea4muq` (sale de 317e0681). Todo es código añadido: el motor de los reels no cambia y nada es opción por defecto.
- Punto de entrada: `docs/graphics-engine-v2/GRAPHICS_ENGINE_V2_STATUS.md`; para usarlo, `GUIA_DE_USO.md` y `kit/`; para seguir, `ACTIVE_TASK_QUEUE.md` y `NEXT_ACTIONS.md`.
- Evidencia: 293 experimentos en `EXPERIMENT_LOG.md`, 434 pruebas de Python del motor en verde, `tsc` 0 errores. Antes / ahora con cifras en `COMPARISON.md`; notas y matriz en `BENCHMARK_RESULTS.md`.
- Vídeos, láminas e informe: `/mnt/project-files/E2A_INNOVATION_LAB/GRAPHICS_ENGINE_V2/`. Son internos: el propietario no los ha aprobado y nada está publicado.
- Recursos: 0 créditos de ElevenLabs, 0 €. Unreal Engine sin probar (PC no conectado).
- Decisiones pendientes: `NEXT_ACTIONS.md` §1 (aspectos, piloto, ataque azul o blanco, entrenador).
