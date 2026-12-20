# E2A_LEARN_OVERNIGHT_REPORT_V002

Informe de la ejecución del **Master Prompt "E2A Learn Overnight Development" V002** (propietario, 20 dic 2026 00:27 UTC).
Estado detallado y tabla de tareas: `E2A_LEARN_DEVELOPMENT_STATUS.md` (§0, única fuente de estado).
Todo lo de abajo está **sin publicar, sin fusionar y sin aprobación del propietario**. QC_PASS = prueba técnica, no aprobación.

## 1. Resumen ejecutivo
- **P0:** tras afinar el detector, queda **1 caso de regla verificable**: E2AL-004 V6, jugada `level-good`, O5 3,1 s en la zona
  (2:41.8 y 2:46.2). Está al límite (0,07 s sobre el umbral). No se ha renderizado ninguna corrección: necesita decisión.
  Los demás "P0" que marcaba el escáner eran falsos positivos (3 segundos en pista trasera / del botador / no visibles en
  pantalla; 5 "pasos" que eran el sacador detrás de la línea de fondo).
- **Detector QC:** `learn_qa.py` V2.1 con veredicto por hallazgo, comprobaciones de archivo y 29 tests. Avisos warn+ en los 60
  másteres vigentes: **621 → 146** (55 confirmados = rótulos cortos; 91 sospechas).
- **Recursos:** de 5 a **11 lecciones** con esquema y validador comunes (33 ejercicios con diagrama, 55 preguntas).
- **Basketball IQ:** de 7 a **15 preguntas**, selector de nivel y consecuencia visual de la opción equivocada.
- **Plataforma:** prototipo V01 nuevo (catálogo de 60, rutas, lección, progreso local, IQ), con tests.
- **Laboratorio visual:** 5 presets de overlays calculados desde la jugada, probados con antes/después en 5 situaciones de 4 vídeos.
- Fase 3 (audio) sigue **bloqueada** por las 6 escuchas del propietario. 0 créditos ElevenLabs, 0 €, nada publicado.

## 2. Inicio vs final por área
| Área | Al empezar (CP-03) | Al terminar (CP-04) |
|---|---|---|
| Correcciones P0 | 23 avisos "3 segundos" sin clasificar | 1 caso real (004), resto falsos positivos explicados; 0 renders |
| Detector QC | V1, 43 detectores, sin tests, sin chequeo de archivo | V2.1: regla FIBA 3 s, veredictos, `--mp4`, CSV, 29 tests |
| Recursos | 5 pilotos, esquema v1 | 11 lecciones, esquema v2 + validador + 8 tests, 656 capítulos de los 60 |
| Basketball IQ | 7 preguntas, sin niveles | 15 preguntas / 14 jugadas, 3 niveles, overlay de error, test escritorio + móvil |
| Plataforma | no existía | V01 offline + build validado + 7 tests + test UI |
| Componentes visuales | no existían | `teach_overlays.py` 5 presets + validador + 8 tests + antes/después |
| Promo | no existía | no empezado (prioridad P2, lo anterior no estaba terminado) |

## 3. Incidencias (ID y timecode del máster)
| ID | Vídeo | Timecode | Veredicto | Nota |
|---|---|---|---|---|
| L-P0-004-3SEC | E2AL-004 V6 | 2:41.8, 2:46.2 | sospecha alta, confirmada en imagen | O5 (rodador) 3,1 s en la zona, hasta 2,1 m dentro. Evidencia: `QC_EVIDENCE/E2AL-004_level-good_3s_2m41-2m55.png` |
| B-CARRY ×5 | 006 1:17.0 · 026 1:37.9 · 055 0:48.6, 1:06.3, 4:24.0 | — | falso positivo | Sacador detrás de la línea de fondo (legal tras canasta) |
| A-TURN ×2 | 007 0:09.4, 1:34.2 | — | sospecha media | X5 giro > 110° a > 3,5 m/s en `dyn` |
| A-OOB ×2 | 055 0:24.8, 3:55.7 | — | sospecha media | O4 fuera de la pista sin balón justo después de sacar |
| T-PAINT | 033 4:28.6 | — | sospecha media | 3 atacantes en la zona en `m-crowd` (el capítulo enseña precisamente ese error: probable intencionado) |
| S-CAP-SHORT ×55 | ≈20 vídeos | ver `qa/_ALL_FINDINGS.csv` | confirmado | Rótulos más cortos que SYS-7: decisión del propietario |
| S-PHRASE-DUP ×29 | varios | CSV | sospecha | Repetición de frase en 12 s: casi siempre didáctica; criterio de entrenador |
| Laboratorio | preset closeout | — | defecto de herramienta | La etiqueta de distancia del motor sale girada desde la cámara del 020: el preset la desactiva por defecto (como el máster) |
| Laboratorio | 038 `05-tandem` | — | detectado por el validador | El plano solo cubre el primer segundo de la jugada (cámara lenta); el preset se aplica al plano `10-m3-good` |

## 4. Candidatos y ubicaciones
No hay másteres candidatos nuevos (ningún render de vídeo completo esta noche). Entregables:
- Basketball IQ V02: artefacto privado https://claude.ai/artifact/5pXxXoPGn3gVYgTJ5icGZS (actualizado) · archivo
  `E2A_LEARN/E2A_LEARN_DEVELOPMENT/BASKETBALL_IQ/E2A_Learn_Basketball_IQ_V02.html`.
- Plataforma V01: artefacto privado https://claude.ai/artifact/66cCB6WU38zwUHbgf5Qpg4 · archivo
  `E2A_LEARN/E2A_LEARN_DEVELOPMENT/PLATAFORMA/E2A_Learn_Platform_Prototype_V01.html`.
- Recursos: `E2A_LEARN/E2A_LEARN_DEVELOPMENT/RECURSOS_PILOTO/` (11 lecciones .md/.json/.svg, hojas de diagramas).
- Laboratorio visual: `E2A_LEARN/E2A_LEARN_DEVELOPMENT/LAB_VISUAL/` (antes/después de drop, blitz, help, closeout, transition).
- Informes QA: `docs/e2a-learn/qa/E2AL-NNN.md` + `_ALL_FINDINGS.csv`.

## 5. Scripts y tests (comandos y resultados reales de esta noche)
| Comando | Resultado |
|---|---|
| `python3 -m unittest template/learn/tools/tests/test_learn_qa.py` | 29 tests OK |
| `python3 template/learn/tools/learn_qa.py <props> --episode E2AL-NNN --min-sev warn --md ... --csv ...` (×60) | 0 fallos; 146 warn+ |
| `python3 template/learn/tools/learn_qa.py <props> --mp4 004.mp4` | 004 V6: 0 hallazgos FILE (-14,9 LUFS, TP -1,7, 464,83 s) |
| `python3 -I docs/e2a-learn/pilot-resources/build.py` | 11 lecciones, 33 ejercicios, 55 preguntas, 4 notas de revisión, 0 errores |
| `python3 -I docs/e2a-learn/pilot-resources/test_build.py` | 8 tests OK |
| `python3 -I interactive/learn-iq/build_scenarios.py --props-dir <props> --selftest` | 15 preguntas, 14 jugadas, respuestas invertidas no detectadas: ninguna |
| Playwright IQ (escritorio 1280×900, 15 preguntas; móvil 390×844) | 0 errores de consola, niveles 5/7/3, overlay en cada fallo, sin scroll horizontal |
| `python3 -I interactive/learn-platform/build.py` | 60 episodios, 11 con lección, 656 capítulos, 15 enlaces IQ, 249 KB |
| `python3 -I interactive/learn-platform/test_build.py` | 7 tests OK |
| Playwright plataforma (escritorio + móvil) | búsqueda, filtros, estado vacío, lección, progreso persistente, rutas, IQ, reset: OK; 0 errores |
| `python3 template/learn/tools/tests/test_teach_overlays.py` | 8 tests OK |
| `python3 template/learn/lib/teach_overlays.py <props> <shot> <preset> roles... --out x.json` | 5 presets válidos en 004, 007, 020, 038 |
| `npx tsx template/learn/tools/stills_multi.mts jobs.json` | 10 + 3 fotogramas antes/después (≈90 s por foto con swangle) |

Umbrales: documentados en `template/learn/QA_SCANNER.md` (TH y FILE_TH) y en el código de cada validador.

## 6. Recuentos de recursos
11 lecciones · 33 ejercicios (11 por etapa) con 33 diagramas SVG · 55 preguntas · 656 capítulos con timecode (60 másteres) ·
4 puntos debatibles marcados · 15 preguntas IQ (L1 5, L2 7, L3 3) · 5 presets visuales.

## 7. IQ y plataforma: cómo probarlos
- **IQ:** abrir el artefacto. Elegir nivel arriba, Play, la jugada se para en el momento de la lectura, elegir con el ratón o
  las teclas 1-3. Si se falla, 2 s de "lo que pasaría" (hipotético, no simulado) y luego la jugada real. R = repetir, N = siguiente.
- **Plataforma:** abrir el artefacto. Catálogo → buscar "drop" o filtrar por tema / nivel / "With lesson pack" → abrir
  E2AL-004 → marcar capítulos y responder preguntas → "My progress" muestra el avance; "Learning paths" ordena por nivel.
  El vídeo es un PLACEHOLDER marcado: los másteres son privados y no se incrustan.

## 8. Ramas, SHAs y cambios sin sincronizar
- `e2a-tiktok-media` · `claude/project-thread-yavgx0`: c44000b (QC V2), 6f6ad40 (recursos v2), a6985f8 (IQ V02),
  c004b13 (plataforma V01), 8bd62c3 (QC V2.1) + commit final del laboratorio y de este informe (ver `git log`). Sin PR.
- `e2a-ai-knowledge-hub` · `claude/project-thread-yavgx0`: PR #60 abierta, sin fusionar (estado + este informe).
- `e2a-learn-masters`: **sin cambios** (60 másteres intactos, 0 PR).
- No sincronizado a ningún repo: los fotogramas de máster (antes/después) solo están en la carpeta privada del proyecto,
  porque el repo de medios es público.

## 9. Aprobaciones pendientes del propietario
1. L-P0-004-3SEC: ¿preparo una candidata V7 de 004 (O5 sale al dunker spot tras el roll + re-render del segmento) o se acepta?
2. Las 6 escuchas P1: 056 (C-056-2), 054 (C-054-2), 055 (C-055-2), 024 (0:14), 026 (corte V2), 009 (C-009-4).
3. A-DROPOUT aplazados (≈20 vídeos): corregir sin créditos o mantener aplazado.
4. SYS-7 en los 55 rótulos cortos (re-render de vídeo).
5. Revisión de entrenador: 11 lecciones, 15 preguntas IQ, 5 presets visuales.
6. Fusión de la PR #60 del Knowledge Hub.

## 10. Riesgos
- Las lecciones e IQ se basan en la narración de los másteres; un entrenador no ha revisado diagramas ni nombres de ejercicios.
- La consecuencia de error del IQ es una ilustración, no una simulación: está rotulada así en pantalla.
- El preset closeout depende de una etiqueta del motor que se ve girada desde algunas cámaras (desactivada por defecto).
- La rama de medios acumula trabajo sin PR: si otra sesión parte de una rama anterior, no lo verá.

## 11. Consumo y tiempo
- ElevenLabs: 0 créditos. Gasto: 0 €. Descarga LFS: ninguna nueva esta noche (004 V6 ya estaba descargado).
- Renders: solo fotogramas sueltos (≈13), sin vídeo completo. Tiempo de sesión: no medible con precisión desde aquí.

## 12. NEXT_ACTION y 5 siguientes tareas
**NEXT_ACTION:** decisión del propietario sobre L-P0-004-3SEC y las 6 escuchas P1.
1. L-RES-BATCH3: siguiente lote de 5–10 lecciones (p. ej. 005, 012, 013, 021, 041) con el mismo validador.
2. L-VIS-LAB: clips cortos antes/después (no solo fotogramas) de drop y help, y aplicar los presets a la candidata de 004 si se aprueba.
3. L-QC-TOOL: paso 3D opcional en `learn_qa.py` (lanzar `motion_audit33`/`ball_contact_audit`) para los 23 A-ACCEL y 19 T-ARROW-ROUTE.
4. L-IQ-MORE: switch, X-out y defensa de transición completa (buscar jugadas limpias o generar nuevas validadas).
5. L-PROMO: storyboards de un tráiler y clips demo del IQ, sin publicar.
