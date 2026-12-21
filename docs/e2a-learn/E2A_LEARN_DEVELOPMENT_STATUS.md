# E2A_LEARN_DEVELOPMENT_STATUS

Documento central de control y reanudación de los Master Prompts **"E2A Learn Autonomous Development & Quality Control" V001**
(19 dic 2026) y **"E2A Learn Overnight Development" V002** (20 dic 2026). Única fuente de estado. Se actualiza al cerrar cada
lote. Solo se marca "hecho" con evidencia verificable. La aprobación técnica automática (QC_PASS) NO es aprobación del propietario.

- Última actualización: **2026-12-21 ≈22:00 UTC · checkpoint CP-06 (sesión V005, 10 h, producto comercial)**. Informe: `E2A_LEARN_V005_MASTER_REPORT.md`.
- Anterior: CP-05 (sesión V004, 20 dic).
- Anterior: CP-04 (noche V002: QC V2.1, 11 lecciones, IQ V02, plataforma V01, laboratorio visual)
- Informe de la noche: `E2A_LEARN_OVERNIGHT_REPORT_V002.md` (misma carpeta).
- Copias: repo de medios `e2a-tiktok-media`, rama `claude/project-thread-yavgx0`, carpeta `docs/e2a-learn/` ·
  Knowledge Hub (PR, rama `claude/project-thread-yavgx0`) · carpeta del proyecto `E2A_LEARN/E2A_LEARN_DEVELOPMENT/`.
- Reglas que se mantienen: nada publicado, nada fusionado sin el propietario, ningún máster aprobado borrado,
  0 € de gasto. ElevenLabs: ≈1.326 cr en V004 (3 reels, permiso permanente). **E2AL-056 V2: audio intacto hasta la escucha C-056-2.**

## 0.B Tabla V005 (CP-06, 21 dic)
| Proyecto | Resultado | Estado |
|---|---|---|
| 1 Auditoría biblioteca | 198 hallazgos; 19 candidatos audio, 3 SYS-7, P0 dobles en 056/060/050/059 (5 bloqueados) | CANDIDATO · PENDIENTE ESCUCHA |
| 2 Aprendizaje continuo | 67 errores (53 con test), 87 entradas | VALIDADO AUTO |
| 3 Lecciones nuevas | N01, N02 V2 narradas (2.895 cr); N03/N05/N06 listas para voz | LISTO PARA REVISIÓN / BLOQUEADO (cr) |
| 4 Estándar educativo | 10 partes + lesson_lint | VALIDADO AUTO |
| 5 Academia L1/L2/L3 | 81 lecciones, 17 módulos, 28 huecos | LISTO PARA REVISIÓN |
| 6 Recursos y diagramas | 146 SVG, lecciones N01–N21 | VALIDADO AUTO |
| 7 Certificaciones | banco 240, generador, certificados DEMO ficticios | PROTOTIPO FUNCIONAL |
| 8 Situaciones | 9 situaciones, 26 desenlaces | PROTOTIPO FUNCIONAL · REVISIÓN ENTRENADOR |
| 9 Plataforma | web 2 secciones, alojamiento (no LFS), estructura comercial TBD | PROTOTIPO FUNCIONAL |
| 10 Captación | 6 reels, 10 stories, 3 comparativas, 20 CTA, quiz 13 | PENDIENTE REVISIÓN HUMANA |
| 11 Pipeline | automation/PIPELINE.md, learn_unit | VALIDADO AUTO |
| 12 QC independiente | 36 hallazgos; 3 P1 corregidos | VALIDADO AUTO |

## 0.A Tabla de tareas V004 (CP-05, 20 dic)
| TASK_ID | Estado | Versión | Evidencia | Próxima acción |
|---|---|---|---|---|
| L-P0-004-3SEC | REVIEW_REQUIRED | 004 V7 | carril 3,1 → 2,25 s; sha256 93ec9ab6…927cb; `E2AL-004_.../V7/ENTREGA_V7.md` | Revisión; PR de másteres (bloqueado por LFS) |
| L-P1-SYS7 | REVIEW_REQUIRED | 028 V3, 052 V3, 055 V3, 056 V3, 058 V4, 060 V3 | `V004/MASTERS_VIDEO/SYS7_TABLE.md` (9 arreglados, 9 alargados, 32 sin hueco, 5 marginales) | Texto más corto para 32 rótulos |
| L-P1-DROPOUT | REVIEW_REQUIRED | 17 candidatos | `V004/MASTERS_AUDIO/A_DROPOUT_TABLE.md` | Escucha; 048/053 no verificables; 026 y 056 también tienen caída (056 sin tocar) |
| L-P1-AUD-* (6) | BLOCKED (escucha) | — | `V004/MASTERS_AUDIO/listens/` (009: problema objetivo → candidato V6; 024/026/055 sin problema objetivo; 054/056 mezcla normal) | Escucha del propietario |
| L-MASTERS-PR | BLOCKED | 7 MP4 | GitHub: "repository exceeded its LFS budget" | Propietario sube el presupuesto LFS |
| L-QC-V3 | QC_PASS | learn_qa V3 | 140 tests; 214 avisos (13 críticos: 11 posibles dobles + 2 de 004) | Confirmar dobles a ojo |
| L-PLAT-V2 | REVIEW_REQUIRED | V2 | 34 + 1181 UI; artefacto 66cCB6WU38zwUHbgf5Qpg4 | Opinión |
| L-IQ-V03 | REVIEW_REQUIRED | V03 | 110 situaciones, 8 modos; selftest 0 sin detectar; artefacto 5pXxXoPGn3gVYgTJ5icGZS | Entrenador |
| L-VIS-LAB-V2 | REVIEW_REQUIRED | v2 | 18 experimentos, 63 tests, closeout arreglado (opt-in) | Elegir qué aplicar |
| L-DESIGN | REVIEW_REQUIRED | 12 propuestas | `V004/DESIGN/` | Elección |
| L-PLAYBOOK / L-COURT | QC_PASS / REVIEW_REQUIRED | v1 | 66 / 29 tests; artefacto HVki3rqBnHJyN7uuvG4qNj | Entrenador |
| L-CONTENT | REVIEW_REQUIRED (entrenador) | 34 lecciones | 102 ejercicios, 20 evaluaciones, 10 rutas, glosario 73, 35 conceptos | Entrenador |
| L-REELS | REVIEW_REQUIRED | 3 reels | `V004/REELS/` (sin publicar) | Escucha; drop-gives-up "the"/"a" |
| L-COACHES / L-PRODUCT | REVIEW_REQUIRED | DEMO | artefactos WVmJQauLcQwU7DViENNfc5 / MDeC3zgsMfGm6fx4MATAjG | Opinión |
| L-SYNC-HUB | REVIEW_REQUIRED | PR #60 | rama `claude/project-thread-yavgx0` | Fusión: propietario |

## 0. Tabla de tareas (V002, histórica)
Estados: PENDING · READY · RUNNING · BLOCKED · QC_FAIL · QC_PASS · REVIEW_REQUIRED · OWNER_APPROVED (ninguna tiene OWNER_APPROVED:
no hay evidencia de aprobación final del propietario para ningún entregable de Learn).

| TASK_ID | Prioridad | Estado | Versión | Evidencia | Dependencia | Próxima acción | Esfuerzo |
|---|---|---|---|---|---|---|---|
| L-P0-004-3SEC | P0 (regla) | REVIEW_REQUIRED | 004 V6 | `qa/E2AL-004.md` 2:41.8 y 2:46.2; captura `QC_EVIDENCE/E2AL-004_level-good_3s_2m41-2m55.png` | Decisión propietario/entrenador | Si se aprueba: O5 sale al dunker spot tras el roll (`learn/lib/pnr.py`, rama cwbw97) + re-render del segmento + candidata V7 | M |
| L-P1-AUD-056 | P1 (mezcla) | BLOCKED | 056 V2 | C-056-2 | Escucha del propietario | No tocar el audio hasta la escucha | — |
| L-P1-AUD-054 | P1 | BLOCKED | 054 V2 | C-054-2 | Escucha | Escuchar mezcla | — |
| L-P1-AUD-055 | P1 | BLOCKED | 055 V2 | C-055-2 | Escucha | Escuchar corte | — |
| L-P1-AUD-024 | P1 | BLOCKED | 024 V2 | corte de voz 0:14 | Escucha | Escuchar | — |
| L-P1-AUD-026 | P1 | BLOCKED | 026 V2 | corte de voz V2 | Escucha | Confirmar | — |
| L-P1-AUD-009 | P1 | BLOCKED | 009 V5 | C-009-4 (bajón 0:09.5) | Escucha | Escuchar | — |
| L-P1-DROPOUT | P1 | BLOCKED | ≈20 vídeos | A-DROPOUT aplazados | Decisión propietario | Corregir sin créditos (empalme desde la toma) o mantener aplazado | L |
| L-P1-SYS7 | P1 (rótulos) | BLOCKED | ≈20 vídeos | 55 `S-CAP-SHORT` confirmados (`qa/_ALL_FINDINGS.csv`) | Decisión propietario (re-render de vídeo) | Aplicar SYS-7 o aceptar | L |
| L-QC-PHRASE | P2 | PENDING | 60 | 29 `S-PHRASE-DUP` (sospecha) | Criterio de entrenador (repetición didáctica) | Revisar una muestra | S |
| L-QC-ANIM | P2 | PENDING | 60 | 23 A-ACCEL, 19 T-ARROW-ROUTE, 13 T-SCREEN-MARK, 2 A-TURN (007), 2 A-OOB (055), 1 T-PAINT (033) | Revisión visual | Pasada 3D (`motion_audit33`) sobre los de confianza media | M |
| L-QC-TOOL | P0/P1 | QC_PASS | learn_qa V2.1 | 29 tests OK; 60 informes; CSV agregado (146 warn+) | — | Paso 3D opcional + `--base-check` | M |
| L-RES-PILOT | P1 | REVIEW_REQUIRED | v2 | 001, 002, 003, 004, 007 (`pilot-resources/out/`) | Revisión de entrenador | Revisar diagramas y nombres | — |
| L-RES-BATCH2 | P1 | REVIEW_REQUIRED | v2 | 009, 016, 020, 034, 038, 047 | Revisión de entrenador | Revisar | — |
| L-RES-BATCH3 | P1 | READY | — | 49 másteres sin paquete | — | Siguiente lote de 5–10 lecciones | M |
| L-IQ-V02 | P1/P2 | REVIEW_REQUIRED | V02 | 15 preguntas, selftest 0 sin detectar, Playwright 0 errores (escritorio + móvil) | Revisión de entrenador | Revisar las 8 lecturas nuevas | — |
| L-IQ-MORE | P2 | PENDING | — | switch, X-out y defensa de transición completa sin clip limpio en los másteres | Jugadas fuente | Buscar jugadas o generar nuevas validadas | M |
| L-PLAT-V01 | P2 | REVIEW_REQUIRED | V01 | `interactive/learn-platform/` 7 tests + prueba UI; artefacto privado | Revisión propietario | Opinión sobre estructura/rutas | — |
| L-VIS-LAB | P1 | REVIEW_REQUIRED | v1 | `template/learn/lib/teach_overlays.py` (5 presets, 8 tests); antes/después en carpeta `LAB_VISUAL/` (004 drop y blitz, 007 help, 020 closeout, 038 transition) | Revisión propietario/entrenador | Clips cortos antes/después; aplicar a una candidata solo si se aprueba | M |
| L-PROMO | P2 | PENDING | — | — | Lo anterior | Storyboards sin publicar | M |
| L-SYNC-HUB | — | REVIEW_REQUIRED | PR #60 | rama `claude/project-thread-yavgx0` | Fusión: propietario | Revisar y fusionar | — |

## 1. Estado por fase

| Fase | Trabajo | Estado | Evidencia |
|---|---|---|---|
| 1 | Inventario y auditoría de masterclasses | **HECHO (lote 1)** | `E2A_LEARN_REGISTRY.md/.csv/.json` |
| 2 | Detección automática de errores | **HECHO V2.1** (60 + 60 props, 29 tests, chequeo de archivo) | `template/learn/tools/learn_qa.py`, `template/learn/QA_SCANNER.md`, `qa/E2AL-NNN.md` |
| 3 | Corrección de audio y animación verificados | BLOQUEADA por decisiones del propietario (ver §4) | — |
| 4 | Biblioteca de componentes visuales | **EN CURSO v1** (5 presets calculados) | `template/learn/lib/teach_overlays.py` |
| 5 | Ejercicios y recursos educativos | **HECHO v2 (11 lecciones), pendiente revisión de entrenador** | `pilot-resources/out/` |
| 6 | Simulador Basketball IQ | **HECHO V02 (15 preguntas, niveles), pendiente revisión de entrenador** | `interactive/learn-iq/`, artefacto privado |
| 7 | Prototipo de plataforma | **HECHO V01 (prototipo interno)** | `interactive/learn-platform/`, artefacto privado |
| 8 | Material promocional | PENDIENTE | — |

## 2. Fase 1: inventario (verificado)
- **60 masterclasses** (E2AL-001 a E2AL-060), exactamente **1 MP4 por carpeta** en la rama por defecto
  `claude/project-thread-gd0mz7` de `e2a-learn-masters` (head `2c1a85a`, 0 PR abiertas).
- Duración total **6,26 h** (375 min). Todas 1920x1080, 30 fps, H.264 + AAC; 4 con audio estéreo (012, 029, 049, 051), el resto mono.
- Versiones vigentes: V2 ×45, V3 ×4, V4 ×5, V5 ×3, V6 ×2 (002, 004), V7 ×1 (001). 11 ficheros se reemplazaron
  "en el sitio" sin sufijo de versión (045, 047, 050, 051, 054–057, 059, 060 = V2; 058 = V3): el registro lo aclara.
- Para cada vídeo: última PR de másteres fusionada (fecha), **rama y commit del repo de medios** de donde sale
  (= rama de esa PR, verificada en las 60) y sha256 LFS.
- **Ninguno publicado ni con aprobación final registrada.** Fusionado en git ≠ aprobado.
- Método: punteros LFS del árbol de git + `ffprobe` remoto sobre la URL LFS (solo cabeceras, sin descargar los
  másteres: no gasta la cuota de descarga LFS) + lista de PR fusionadas + `ENTREGA/CHANGES` de la última versión.

### Prioridades
- **P1 (6), esperan al propietario:** 009 (C-009-4, bajón de audio 0:09.5, aplazado) · 024 (escuchar corte de voz 0:14) ·
  026 (confirmar corte de voz V2) · 054 (C-054-2, escuchar mezcla) · 055 (escuchar corte C-055-2) · **056 (C-056-2, escuchar mezcla)**.
- **P2 (32):** pendientes conocidos (sobre todo los A-DROPOUT que el propietario aplazó: 011, 018–022, 044–053, 057, 058)
  o avisos QA de confianza alta.
- **P3 (22):** solo indicios del escáner.

### Vídeos recientes (prioridad especial del prompt)
| Vídeo | Versión | Estado |
|---|---|---|
| 001 | V7 (#112) | 0 avisos QA de confianza alta. Restos de empalme corregidos (16 dic). |
| 002 | V6 (#117) | 3 rótulos más cortos que SYS-7. |
| 003 | V4 (#110) | Límites anotados en V4 (rótulos sobre el tablero, O5 bajo el aro tras 05-drop). 1 aviso QA. |
| 004 | V6 (#119) | 2 rótulos cortos + O5 3,0–3,1 s en la zona en `drop-good` / `level-good` (rodador antes de recibir: revisar). |
| 005 | V5 (#121) | 0 avisos QA altos. |
| 006 | V4 (#120) | B-CARRY: O4 2,8 m con balón sin botar en `c3-screen` (1:17.0): revisar. |
| 007 | V4 (#122) | 6 rótulos cortos, 1 frase repetida en 12 s (4:55, enseñanza), X5 giro brusco en `dyn` (0:09.4 y 1:34.2). |
| 056 | V2 (#106) | Audio sin tocar (C-056-2). 9 rótulos más cortos que SYS-7. |

## 3. Fase 2: escáner `learn_qa.py` (verificado)
- 43 detectores en 5 categorías (balón, movimiento 2D, táctica, montaje, rótulos/voz); cada hallazgo con segundo exacto
  del máster, severidad, confianza y si basta el detector o hace falta entrenador. Ver `template/learn/QA_SCANNER.md`.
- **Pruebas ejecutadas:** 60 props de auditoría (V1, rama `mgxks2`) + 60 props vigentes; 0 fallos de ejecución; 24 s en total.
- **Validación contra errores ya conocidos:**
  - 056 V1: detecta el plano congelado 9,1 s de 5:13.7 (`E-REMAP-BAD`) + fogonazo de 0,19 s: el fallo del commit
    787f3c4c que faltaba en la base. 0 en la V2.
  - C-048-1 (O2 4,4 s en la zona) y C-052-1 detectados en V1 y ausentes en V2.
  - Rótulos cortos 364 → 55 y 3 segundos 707 → 23 entre V1 y vigentes (efecto de SYS-7 y SYS-1).
  - `T-3SEC` coincide con `lane3s_audit.py` (029, 011, 017, 048).
- **Error de herramienta encontrado:** `lane3s_audit.py` devuelve "0" en silencio si no encuentra los JSON de jugadas en
  la copia de trabajo. `learn_qa.py` usa las jugadas embebidas en el props.
- Resultado en las versiones vigentes: **0 errores de confianza alta**; 79 avisos de confianza alta
  (55 rótulos cortos, 23 tres segundos, 1 solape de rótulos en 057 5:38.3).
- Indicios de audio (palabra repetida en la alineación) revisados contra el guion: los 4 (010 5:18.1, 046 0:21.9,
  020 5:11.2, 048 2:22.5) eran falsos positivos (dos frases seguidas, "beat it. It is…", o "Top! Top!" escrito así en el guion).
  `S-WORD-DUP` ya ignora repeticiones separadas por un punto. Hoy: 0 en los 60.

Tabla V1 → vigente por código: `qa/_COMPARE_V1_VS_CURRENT.md`.

## 3b. Fase 5: recursos de los 5 pilotos (CP-02)
- Pilotos: E2AL-001 V7 (atacar la 2-3), 002 V6 (defensa 2-3), 003 V4 (Spain PnR), 004 V6 (coberturas PnR), 007 V4 (espaciado).
- Por piloto: resumen táctico (principios, objetivos, lecturas, responsabilidades, errores, respuestas defensivas,
  puntos de entrenador), 3 ejercicios progresivos (técnico → decisión → competitivo) con diagrama SVG, 5 preguntas de
  situación con explicación. En inglés (idioma de los vídeos). Contenido sacado de la narración ACTUAL de cada máster.
- Formatos: `<ID>.json` (listo para la plataforma de la Fase 7), `<ID>.md` (lectura), `<ID>_drillK.svg`,
  `index.json` (nivel, categoría, rutas) y `_DIAGRAMAS_CONTACT_SHEET.png`.
- Generador: `pilot-resources/build.py` (valida estructura: 3 ejercicios, 5 preguntas, respuesta válida, diagrama) +
  `court_svg.py` (media pista, paleta E2A) + `pilots_data.py` (contenido).
- Juicio de entrenador pendiente: los diagramas son esquemáticos; posiciones y nombres de ejercicios no están revisados
  por un entrenador. No se ha publicado nada.

## 3c. Fase 6: simulador Basketball IQ (CP-03)
- `interactive/learn-iq/` (fork del reproductor Read the Defense del Innovation Lab). Archivo único offline
  `dist/e2a-learn-iq.html`; artefacto privado https://claude.ai/artifact/5pXxXoPGn3gVYgTJ5icGZS (solo el propietario).
- 7 preguntas: PnR vs drop (004 `drop-pullup`), PnR vs blitz (004 `blitz-short`) + paso 2 (esquina débil), ayuda del
  lado débil A/B (007 `mid-x5` / `mid-x2`), atacar un closeout (020 `ex2`), 3 contra 2 defendiendo (038 `c5-tandem`).
- Todo movimiento sale de las jugadas de los másteres actuales (props del episodio; rama de origen y sha por jugada).
- `build_scenarios.py` no escribe si falla una comprobación táctica (la opción correcta es lo que hace la jugada y la
  pista es visible en la pausa); `--selftest` invierte cada respuesta y exige que se detecte: 0 sin detectar.
- Probado con Playwright: 7 preguntas, aciertos y fallos, 0 errores de consola.

## 3d. Noche V002 (20 dic 2026, CP-04)
- **P0 revisado con el escáner V2.1:** el único caso verificable de regla es E2AL-004 V6 `level-good` (O5 3,1 s en la zona,
  2,1 m dentro, con control en pista delantera; visible en 2:41.8 y 2:46.2). Al límite (0,07 s sobre 3,05): REVIEW_REQUIRED,
  no se ha renderizado ninguna candidata. Los 5 "pasos" `B-CARRY` (006, 026, 055) eran el sacador detrás de la línea de fondo
  (legal tras canasta): falsos positivos, corregido el detector.
- **learn_qa V2 → V2.1:** regla FIBA de 3 segundos (control en pista delantera, botador exento, margen de línea, duración
  visible en pantalla), solape de rótulos por posición, veredicto (confirmado / sospecha / falso positivo / no verificable),
  comprobaciones de archivo `--mp4` (resolución, fps, duración, pistas, negros, silencios, loudness, true peak), CSV, umbrales
  documentados, 29 tests (fixtures con defectos, regresiones 048/052/056 y del sacador). Vigentes: 146 warn+ (antes de V2: 621).
- **Recursos v2:** esquema común `e2a.learn.lesson/v2` + validador (ids, versión del máster vigente, orden de etapas, sin
  duplicados, preguntas con 3 opciones distintas y explicación, puntos dentro de la pista, capítulos dentro de la duración)
  + 8 tests. 11 lecciones (5 pilotos ampliados + 009, 016, 020, 034, 038, 047): 33 ejercicios con diagrama, 55 preguntas,
  656 capítulos con timecode de los 60 másteres, guía del entrenador, prerrequisitos, 4 puntos marcados como debatibles.
- **Basketball IQ V02:** 15 preguntas / 14 jugadas (DHO ×3, Spain PnR ×2, zona 2-3 ×2, 2 contra 1 defendiendo), selector de
  nivel, consecuencia visual de la opción equivocada (hipotética, no simulada), artefacto actualizado.
- **Plataforma V01:** catálogo de 60, búsqueda y filtros, rutas, vista de lección con vídeo marcado como PLACEHOLDER,
  progreso local, vista IQ; datos validados en el build; 7 tests + prueba UI escritorio/móvil.
- **Laboratorio visual v1:** `template/learn/lib/teach_overlays.py`: 5 presets (drop, blitz, help, closeout, transition) que
  calculan los overlays desde la jugada (sin coordenadas a mano) con primitivas que el motor ya tiene; validador + 8 tests.
  Antes/después (fotogramas, carpeta del proyecto `LAB_VISUAL/`): drop muestra la distancia real (4,4 m) y el espacio entre
  bote y pívot en lugar del círculo fijo; help muestra el vínculo de ayuda y 2,8 m al hombre liberado; transition, el tándem
  y la línea de pase. Límites: la etiqueta de distancia puede taparse con jugadores; la del closeout sale girada (desactivada).

## 4. Decisiones pendientes del propietario
1. Escuchas P1: 056 (C-056-2), 054 (C-054-2), 024 (0:14), 026 (corte V2), 055 (C-055-2), 009 (C-009-4).
2. Los A-DROPOUT aplazados (≈20 vídeos): ¿se corrigen en la Fase 3 (sin créditos, empalme desde la toma original) o siguen aplazados?
3. ¿Se aplica SYS-7 (rótulos) a los vídeos que aún no lo tienen (55 rótulos en ~20 vídeos)? Requiere re-render del vídeo (no del audio).
4. E2AL-004 V6 `level-good` (3 segundos al límite): ¿se prepara una candidata V7 con O5 saliendo al dunker spot, o se acepta?
5. Revisión de entrenador de las 11 lecciones, las 15 preguntas IQ y los presets visuales.
6. Fusión de la PR #60 del Knowledge Hub (no hay PR en el repo de medios: el trabajo está en la rama).

## 5. Ramas y archivos
- `e2a-tiktok-media` · `claude/project-thread-yavgx0` (desde `41dscu` 3f12334, E2AL-007 V4): `template/learn/tools/learn_qa.py`,
  `template/learn/QA_SCANNER.md`, `docs/e2a-learn/` (este documento, registro, `qa/`, `tools/build_registry.py`,
  `pilot-resources/`), `interactive/learn-iq/`, `interactive/learn-platform/`, `template/learn/lib/teach_overlays.py`,
  `template/learn/tools/stills_multi.mts`, tests en `template/learn/tools/tests/`.
- `e2a-ai-knowledge-hub` · `claude/project-thread-yavgx0`: copia de este documento y del registro (PR sin fusionar).
- Carpeta del proyecto: `E2A_LEARN/E2A_LEARN_DEVELOPMENT/` (copia de todo + informes QA).
- No se ha tocado ningún máster, ninguna rama de episodio ni `e2a-learn-masters`.

## 6. Próximas acciones (orden)
**NEXT_ACTION (V002):** decisión del propietario sobre L-P0-004-3SEC y las 6 escuchas P1; mientras tanto, L-RES-BATCH3
(siguiente lote de lecciones) y aplicar los presets visuales a una candidata de 004 solo si se aprueba.

1. **Fase 3 (audio):** bloqueada por decisiones del propietario: las 6 escuchas P1 y los A-DROPOUT aplazados. Los restos de
   empalme del 16 dic ya se corrigieron (001, 002, 005, 009, 010, 013, 014). La comparación guion ↔ audio real necesita STT
   (Scribe, con créditos): solo bajo petición. La Fase 5 (5 pilotos) quedó hecha en CP-02.
2. Añadir a `learn_qa.py` el paso 3D opcional (lanzar `leg_audit33` / `ballgrip_audit` / `ball_contact_audit` y
   traducir sus tiempos de jugada a tiempos de máster) y un `--base-check` para futuras V2 (último commit V1 en la base +
   props V1 regenerados idénticos byte a byte).
3. Siguiente lote: Fase 4 (componentes visuales con clips demo cortos), luego Fase 7 (prototipo de plataforma con los
   recursos de la Fase 5 y el simulador) y Fase 8 (material promocional, nada publicado).

## 7. Registro de checkpoints
- **CP-01 · 19 dic 2026:** fases 1 y 2. Registro de 60 vídeos, escáner validado, este documento.
- **CP-02 · 19 dic 2026:** fase 5 en 5 pilotos (15 ejercicios con diagrama, 25 preguntas). Fase 3 marcada como bloqueada.
- **CP-03 · 19 dic 2026:** fase 6: simulador Basketball IQ con 7 preguntas validadas, artefacto privado.
- **CP-04 · 20 dic 2026 (noche V002):** tabla TASK_ID; learn_qa V2.1 (29 tests, chequeo de archivo); 11 lecciones; IQ V02
  (15 preguntas, niveles); plataforma V01; laboratorio visual v1. Nada publicado, nada fusionado, 0 créditos, 0 €.
- **CP-06 · 21 dic 2026 (sesión V005):** 13 agentes / 3 oleadas integrados en yavgx0; ver tabla 0.B e informe V005. Nada publicado, nada fusionado en producción, 2.895 cr ElevenLabs (autorizados), 0 €. Carpeta del proyecto llena desde 21:03Z.
