# E2A Innovation Lab: informe de la sesión autónoma (20 dic 2026)

Inicio: 20 dic 18:08 UTC (19:08 Madrid). Cierre de este informe: ~22:00 UTC (23:00 Madrid), ~3 h 50 min reales.
Rama: `claude/project-thread-r27ykq` de `e2a-tiktok-media`, commit final **423b3ccb** (empujado, NO fusionado a ninguna rama de producción).
Showroom privado (solo visible para el propietario): https://claude.ai/artifact/VyPva5ddojE7hhqwwLifZm
Carpeta privada: `/mnt/project-files/E2A_INNOVATION_LAB/SHOWROOM/` (originales a resolución completa).

## 1. Resumen
- 22 equipos especializados en 4 oleadas (A 9, B 4, C 5, D 4), cada uno en su worktree y rama `lab/*`, integrados por un único integrador y con una cola única de renders (`flock /tmp/lab/render.lock`).
- 45 commits, 206 archivos, todo opt-in: con las marcas apagadas el motor da el mismo resultado (comprobado píxel a píxel en Tactical3D y por sha en rig.ts).
- Pruebas: **431 pytest pasan** + 19 + 19 + 6 pruebas JS + test-stable-marker; `tsc --noEmit` 0 errores. Único fallo: `test_narrator::test_params_one_take_and_tags_only_on_change`, anterior al Lab.
- Gasto: **0 créditos ElevenLabs, 0 €**, ninguna generación de pago, nada publicado, ningún máster ni jugada aprobada modificada, ninguna tarea programada tocada.

## 2. Estado inicial vs final (12 proyectos)
| # | Proyecto | Al empezar | Al terminar | Madurez |
|---|---|---|---|---|
| 1 | Animación | motor V3.3, sin control de aceleraciones | Motion V5 (errores de aceleración 34→21, giro 19→4, 0 nuevos) + `feasible.py`/`lint_play.py` para generadores; 3 jugadas v3 con 0 errores QC2 | Piloto interno; reglas R1–R6 = PROPUESTA |
| 2 | Física del balón | validador básico | Ball State V2 (10 estados), pasos FIBA con pies V3.3, 21 fixtures; 3 defectos reales encontrados y reparados con ids nuevos | Piloto interno |
| 3 | Visual Intelligence 2.0 | prototipo de capas | 13 conceptos (incl. coberturas PnR, rotaciones, espaciado), máx. 2 capas, etiquetas sin solapar, dentro de Tactical3D (`shot.vi`) | Piloto interno; umbrales a revisar por entrenador |
| 4 | Estabilidad de overlays | aro parpadeante sin causa | causa raíz demostrada (clave por índice × historial de pestañas de render), `episode.stableOverlays`, detector y auditoría | Listo; aplicar a másteres = decisión del propietario |
| 5 | Cine | cámaras a mano | Smart Camera, planificador de cortes (jugadores 30–70 % más grandes), modo 16:9, Lighting Lab | Piloto interno |
| 6 | Motion Graphics | biblioteca de edición | 26 componentes nuevos sin duplicados, galería 70 s | Elegir cuáles van a producción |
| 7 | Narración y audio | mezcla manual | plantillas de dirección (8), smart duck, ranking de mezclas | Falta escucha humana |
| 8 | Fábrica de vídeo | pasos manuales | ficha + 12 puertas, portada Anton, SRT sincronizado, MG, benchmark de render; 3 producciones medidas | Piloto interno (mudo) |
| 9 | Playbook a vídeo | editor de pizarra | fases 1–5 de punta a punta (pizarra→candidato en 178 s sin colas) | Prototipo limitado |
| 10 | Client Studio | 2 marcas de prueba | Brand Engine v2, alta de marcas con controles, 5 marcas ficticias, 4 vídeos de 14,1 s, dosier A4 por marca | Demo comercial interna |
| 11 | QC V2 | QC por capturas | qc2 con clases demostrable/heurístico/humano, 40 regresiones + 13 controles; falso positivo de bote corregido (73→1) sin quitar avisos | Piloto interno |
| 12 | Investigación | — | pose (no viable con móvil en mano), motion matching (parar hasta tener capturas), simulador de decisiones (v1 7/10), benchmark de render | Investigación |

## 3. Resultados técnicos clave (medidos)
- **Parpadeo del aro (The Last Man):** V001 faltaba el aro de O3 en 26/370 frames; V002 126/326 en el gancho y 7 frames del aro coral de X3. Con la corrección, frames idénticos bit a bit a un render limpio.
- **Doble bote en The Last Man:** pausa de 0,04 s (0,62–0,66 s) que viene del generador original: `plays_lm.py`/`plays_lm2.py`, `t_go = 0.66` tras `dribble(...0.62)`. Corrección propuesta: `t_go = 0.62`. Afecta a los 4 archivos de la rama b40wnr (no tocados).
- **Pasos de O5 en horns-rp-b-stay:** reales (pie plantado que se levanta y vuelve a apoyar a 0,32 m). Reparado en `horns-rp-b-stay-v2/v3`.
- **Cámara:** las cámaras a mano dejan sujetos clave fuera de zona segura un 17–85 % de los frames; Smart Camera 0 %. El tamaño solo mejora cortando: horns 10,4→14,2 %, ddtr 12,2→20,5 %, chicago 14,3→22,5 % del alto.
- **Render:** concurrencia 1/2/3 igual de rápida en este contenedor (~1 s/frame en un clip VILab3D); `--gl=angle` = swangle; frames PNG igual de rápidos y MP4 un 47 % más pequeño.
- **Fábrica:** P1 prep 31,6 s / render 604,7 s; P2 22,0 s / 160,4 s (V2: 19,6 s / 185,6 s con carga); P3 12,9 s / 94,0 s. Todas pararon primero en la validación.
- **Audio:** el ranking automático de las mezclas de Last Man coincide con la elección del propietario (−6 dB primero). Point Guard: margen voz/música 12,9→19,1 dB.
- **Client Studio:** QC de marca PASS en las 7 marcas; Talvero falla el nuevo control (naranja demasiado cerca del rojo de error).

## 4. Recursos
- Tiempo real: ~3 h 50 min hasta este informe.
- Créditos externos: 0 (verificable: ninguna llamada de generación en la sesión). Coste: 0 €.
- Renders 3D (todos mudos, bajo la cola): 4 vídeos de marca (14,1 s), 3 candidatos de la fábrica (4,6–6 s) + P2 V2 con MG, candidato Playbook (5,96 s), clips de integración (3,6 s y 4 s), clip de cortes (3,8 s), clip hedge (2,4 s), clips antes/después de animación (2,7 s), galería MG (70,2 s, 2D), más capturas.

## 5. Top 10 mejoras
1. Causa raíz y corrección del parpadeo de overlays (afecta a todos los reels con aros que empiezan tras rutas).
2. Ball State V2 + pasos FIBA con pies reales: encontró 3 errores que el validador antiguo daba por buenos.
3. qc2 unificado con batería de regresión de errores pasados.
4. Planificador de cortes: jugadores más grandes sin salir de zona segura.
5. Visual Intelligence 2.0 dentro del motor con límite de 2 capas y etiquetas estables.
6. Linter de animación para generadores (dice qué mover y cuánto antes).
7. Fábrica de vídeo con puertas en orden, portada Anton y SRT sincronizado con la toma real.
8. Client Studio: alta de marca con controles y 5 demos ficticias listas para enseñar.
9. Playbook a vídeo de punta a punta con errores que señalan la flecha de la pizarra.
10. Smart duck de audio (pendiente de escucha).

## 6. Qué incorporar pronto vs qué sigue en investigación
- **Incorporar pronto (con tu OK):** `stableOverlays` en los próximos reels; corrección del doble bote en el generador de Last Man; qc2 + Ball State V2 como puerta antes de renderizar; linter de animación; planificador de cortes en el próximo reel táctico; portadas Anton de la fábrica.
- **Necesita prueba con un reel real:** VI 2.0 en producción, fábrica con voz real, smart duck.
- **Investigación:** simulador de decisiones (v2 no supera a v1), Playbook a vídeo en dos lecturas, motion matching (faltan capturas), pose desde vídeo (necesita cámara fija elevada).

## 7. Decisiones del propietario
1. ¿Aplicar `stableOverlays` y re-renderizar las placas de The Last Man (V003 ya corrigió el aro de otra forma)?
2. ¿Corregir el doble bote en el generador de Last Man (`t_go = 0.62`)?
3. Reglas de animación R1–R6 para generadores (`docs/innovation-lab/animation/GENERATOR_RULES.md`).
4. Límite del pase de bolsillo (pocket pass).
5. Escuchar las mezclas A/C de Last Man y Point Guard (en el Showroom).
6. Revisión de entrenador: umbrales VI, coberturas que no coinciden con el título de la jugada, RTD-001 (empate), lecturas del Playbook.
7. Render por defecto de la fábrica a PNG y concurrencia 1.
8. Accent de Talvero (demo B) y si añadir tipos "liga"/"colegio" a las marcas.
9. Fusionar la PR #59 del Knowledge Hub (estado del Lab).
10. Las hojas de pose con caras siguen privadas hasta la autorización de imagen del jugador.

## 8. Limitaciones conocidas
- Velocidades medidas en una CPU compartida por varios equipos.
- Límites de movimiento y umbrales VI son estimaciones, no calibrados con jugadores reales.
- Candidatos de vídeo sin voz (regla: no generar voz sin aprobación).
- X2 en lab-lm sigue con una línea de pase a 0,51 m de X2 (también en el original).
- El aro LOW MAN desaparece de golpe al pasar a RECOVER (la etiqueta sí se funde).

## 9. Ola E (después del informe, ~22:05–22:45 UTC)
- **integ3:** `shot.vi.ringFade` (opt-in): los aros de rol y de ventana de tiro se funden en 0,25 s; 0 desapariciones bruscas en el demo (antes 1 en el frame 49). Paridad píxel a píxel sin la marca. `cut_planner --vi-subjects`: los defensores que nombran las capas VI pasan del 96,0 % al 100 % dentro de la zona segura, a cambio de una cámara ~15 % más lejos (jugadores 8,66 % → 8,14 % de alto).
- **genrules:** `E2A_GO_FEASIBLE=1` en `learn/lib/playkit.py` y en `_gen-horns-roll-pop.py` (sin la marca, salida byte-idéntica en 42 archivos); escribe ids nuevos `-gf`. Errores qc2: horns a 6→0, horns b 4→0, e2al5-broken-good 1→0. La fábrica ahora pasa el linter dentro de la validación: **p2v2-low-man-split ya no pasa** (16 picos conocidos de lab-lm-right/wrong); se arregla usando lab-lm-right-v3 o con una excepción escrita, decisión humana. e2al5-deny-good-gf no es usable (distancia de trampa 1,66 m).
- **pb2v2:** modo `--two-reads`: planteamiento común + "IF X3 SINKS → A" + "IF X3 FOLLOWS → B" con la misma cámara, 11,7 s, PASS en 372 s. Las pizarras se reabren en el editor; la exportación del propio editor pasa las fases 1–4. Límite: el importador del editor rompe pizarras escritas a mano (arreglo de una línea en `court.js` propuesto, no aplicado).
- Pruebas al cierre de la Ola E: **454 pytest pasan** (+1 fallo previo del narrador), JS 21+19+6, tsc 0.

## 10. Ola F de pulido (~22:20–22:45 UTC)
- **polishvi:** puerta de cobertura en `overlay_flicker` (saltos falsos por píxeles al fundirse: 2–3 → 0; desapariciones reales se siguen detectando); `ringFade` también para aros de bloqueo y esquinas; `shot.vi.avoidPlayers` (opt-in): las etiquetas evitan los cuerpos ("S TO CONTEST" ya no tapa a un jugador). Paridad md5 sin marcas.
- **polishmg:** las tarjetas MG ya no muestran el título del clip detrás (plano limpio del mismo 3D, o desenfoque como alternativa); tipos de marca `league` y `school` (QC idéntico para las marcas existentes); **Talvero V2** (`DEMO_P10_B_ACADEMY_V2`, ámbar #B86E00) pasa el control de rojo; la original se conserva. Ojo: todo ámbar queda cerca del dorado E2A.
- **decision2:** 16 casos nuevos congelados antes de ajustar; **v3 es el nuevo default** porque iguala o supera a v1 en los 3 conjuntos (7/10, 6/12, 7/16 frente a 7/10, 4/12, 6/16). Coincide con las 3 respuestas de Read the Defense; RTD-001 sigue ajustada (margen 0,083). La tabla de valores necesita revisión de entrenador.
- Pruebas al cierre: **470 pytest pasan** (+1 fallo previo del narrador), JS 21+22+6, tsc 0.
