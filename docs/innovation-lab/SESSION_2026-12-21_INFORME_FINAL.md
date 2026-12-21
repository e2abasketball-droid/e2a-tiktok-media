# E2A Innovation Lab — Sesión 2 (10 h autónomas): informe ejecutivo final

Fecha: 21 dic 2026, 23:05Z (00:05 Madrid) → ~05:00Z. Rama: `claude/project-thread-r27ykq` (repo de medios, sin fusionar a producción).
Galería privada: https://claude.ai/artifact/Bj5vVgqwzFn6NjwGTZXWcA (solo el propietario). Archivos originales: `/mnt/project-files/E2A_INNOVATION_LAB/SHOWROOM/S2/`.

Clasificación usada: **VA** validado automáticamente · **RH** listo para revisión humana · **PF** prototipo funcional · **EX** experimento · **BL** bloqueado · **NR** no recomendado.

## 1. Resumen ejecutivo
- El motor ya produce un **episodio 3D completo "error → rebobinado a la decisión → lectura correcta"** (THE LAST MAN, 22,3 s) con jugadas que pasan todas las validaciones y 0 errores de QC (RH).
- **Tu frase de ejemplo** se convierte en jugada con ramas, pasa las 5 fases de pb2v en todas las ramas y sale un vídeo candidato renderizado (VA).
- Prioridad absoluta (animación): giros imposibles corregidos, posesión del balón fotograma a fotograma, arco de tiro con gravedad real (opt-in), rebotes simulados que acaban en posesión, 15 jugadas que rompían el render v33 desbloqueadas.
- Herramientas completas y reutilizables: **pipeline idea → candidato** (sin publicar), **flujo comercial de cliente** (petición → identidad → vídeo → página → presupuesto) para clubes ficticios, **puntuación automática de vídeo** por tipo y por tramos.
- 36 equipos en 7 oleadas; 880 pruebas Python + 8 suites JS pasan; TypeScript 0 errores. 0 publicaciones, 0 fusiones, 0 contactos, 0 € gastados. **429 créditos de ElevenLabs** (5 tomas cortas de estilo, pedidas en P4).

## 2. Estado recuperado al inicio
Sesión 1 completa (head 91e13245): motor VI, MG 1, fábrica, decision_sim v3, white-label, Learn lab, QC qc2, Showroom S1. No se rehízo nada: cada equipo extendió lo existente (brief común `COMMON_BRIEF.md`, worktrees `lab/*`, un integrador, renders serializados con `flock`).

## 3. Equipos y oleadas
| Oleada | Equipos (rama `lab/*`) |
|---|---|
| 1 | bbintel, vis3, mg2, motion6, audio2, studio3, learnlab, qa3 |
| 2 | formatsA, formatsB, real3d, research9, exp11, bbfix, vis3int |
| 3 | motionfix, vis3polish, shotarc, formatsfix, pipeline10, chrono33 |
| 4 | ownerfix, v33guard, lmpair, qascore |
| 5 | audio5, learn5, studio5, demo3d |
| 6 | right3d, formatskin, qaspan, rebchain |
| 7 | rebclip, qcfix, format2skin |
Heads integrados: 463a6e35 → a0477e08 → f44ffc75 → 9e45d0e9 → 844be596 → 244f010f → final (ver §13).

## 4. P1 Motor visual de nueva generación
- **vis3** (capas de espacio/superioridad calculadas de posiciones reales) + `shot.vis3` en Tactical3D, presupuesto compartido ≤ 2 overlays, paridad de píxel probada (VA).
- **vis3polish**: fundido entre capas (`xfade`), tiempo mínimo de superioridad (`supHold`), etiquetas cercanas (`nearLabels`), carrera de carga corregida en 4 galerías. Caída en el corte 78–90 % → 16–21 %; parpadeos de superioridad 2 → 0 (VA; nearLabels PF).
- **MG2**: 29 componentes (PF). La regresión del valor por defecto de TwoReadsIntro se deshizo (78/78 fotogramas idénticos al original) y el hueco azul de 1 fotograma en 81,2 s se corrigió (VA).
- **Clip de demostración del motor** (12,3 s) y **episodio Last Man** (22,3 s): `SHOWROOM/S2/B_demo3d/`, `B_right3d/` (RH).

## 5. P2 Inteligencia de baloncesto
- `text2play` (texto → jugada), `branches` (motor de ramas), `situations.json` con 34 situaciones documentadas (`bbintel/SITUATION_LIBRARY.md`) (VA/RH).
- Atacantes y defensores que esquivan (`avoid_offense`, `def_avoid`), sin ruptura de tableros anteriores (VA).
- Frase del propietario: PASS fases 1–5 en DROP, SWITCH, BLITZ; candidato renderizado `SHOWROOM/S2/A_ownerfix/` (VA). Pendiente entrenador: X2 espera y persigue en DROP; el texto aún dice "pasa por encima".
- Par limpio Last Man `lab-lm-wrong-v4` / `lab-lm-right-v4`: idéntico hasta 2,429 s, todas las puertas en verde (VA).

## 6. P3 Animación y realismo (prioridad absoluta)
- Máquina de estados de movimiento + defensa reactiva (`motion/states.py`, `defense_react.py`) (PF).
- Suite de posesión del balón (dribbling, cambio de mano, pase, recepción, tiro, bandeja, rebote, cambio de posesión): 18/18 (VA).
- **turn_budget**: giros en parado 1.716°/s → ~520°/s; desbloquea `lab-s2-zoom-tb`, `lab-s2-wing-pnr-drop-tb`, `hammer-b-rim-ss-tb` (VA).
- **SCREEN_NOT_SET** 19 → 0 con jugadas `-ss` nuevas (VA; salidas "en vuelo" RH).
- **Guard de motion33** (pase de mano): 15 jugadas desbloqueadas, 33/33 idénticas (VA). 14 copias `lab-s2-*-v33c` con 0 ERROR (RH).
- **Arco con gravedad** `shotArc:'gravity'` opt-in, 649 jugadas idénticas sin el flag (VA; adopción = decisión tuya).
- **Rebotes**: bake analítico/Rapier → cadena hasta la recepción → posesión. Jugadas `zone32d-c-rebchain-off` y `-def-lj` + 2 clips (RH). `zone32d-c-rebchain-def` (oleada 6) **NR**: X5 se sentaba en el suelo; corregido en `-def-lj`.
- **Unreal**: solo análisis (radar S2); BL aquí (necesita tu PC; permisos de plugins tuyos; regla MetaLab NoAI respetada).

## 7. P4 Audio
- 5 estilos de narración dirigidos; **5 tomas reales de Nathaniel** (eleven_v4, 1 por estilo, 429 créditos, flujo 72ytn3rSRBJYRzJEe5zS). Procesadas a −14,4 LUFS / −1,5 dBTP (VA).
- Hallazgo: con eleven_v4 las etiquetas cambian tono y pausas, no el tempo. Táctica ≈ curiosidad (solo tono), táctica ≈ educativa (solo tempo). El documental es el más distinto. Informe `audio/styles_demo/STYLES_REPORT.md`.
- 3 mezclas adaptativas con música de la biblioteca E2A, puerta de audio PASS (RH: falta escucha). Comparativa MP3/MP4 en `SHOWROOM/S2/D_audio_styles/`.
- Separación clara: lo automático está medido; la escucha humana y el STT real (Scribe) siguen pendientes antes de usar cualquier toma en un vídeo.

## 8. P5 Formatos A–G
| Formato | Estado | Vídeo |
|---|---|---|
| A IQ "What would you do?" | RH | `P5_formats/A_iq_..._v2.mp4`, `F_formatskin/e2a_iq.mp4` |
| B Wrong vs Right | RH | `F_lmpair/wr_lastman_v4.mp4`, `F_formatskin/e2a_wr.mp4` |
| C Real Footage to 3D | BL (metraje real); calibración VA con placa sintética | `P5_real3d/` (privado) |
| D Inside the Player's Mind | RH | `P5_formats/E2A_LAB_FORMAT_MIND_*.mp4` |
| E One Play Three Outcomes | RH | `F_formatskin/e2a_three.mp4` |
| F The Hidden Detail | RH | `P5_formats/..._DETAIL_..._v2.mp4` |
| G European Basketball Explained | PF | `P5_formats/..._EURO_..._v2.mp4` |
Detector automático de colisiones de texto y zonas seguras en ambos constructores (VA). 6 portadas (RH).

## 9. P6 Creative Studio
- Club Identity Generator + 3 clubes ficticios (Velmora, Kestrel Bay, Talvero) con lenguaje visual completo (RH).
- Tactical Video Generator = `studio/client_flow.py` sobre el pipeline, con `skin` en FormatReel y Format2 (salida E2A idéntica en md5, 38/38) y control de fugas de paleta E2A (VA).
- Commercial Showcase (página por club) y Production Cost Estimator con datos MEDIDOS vs SUPUESTOS etiquetados línea a línea (PF). Siempre "Demo con marca ficticia"; ningún contacto.

## 10. P7 Learn
- 81 ítems visuales (51 + 30 nuevos), todas las respuestas derivadas de datos; 35 marcados COACH_REVIEW (VA/RH).
- Certificados Foundation / Intermediate / Advanced, autocorregidos, sellados "DEMO – NO VÁLIDO" (VA; nunca oficiales). Pool Advanced aún fino (8 ítems propios).
- Playbook interactivo offline: 31 jugadas, vista de ramas y alternador error/acierto de Last Man (PF). Ningún máster de Learn tocado.

## 11. P8 QA y puntuación automática
- `video_score.py` con pesos 25/20/15/15/10/10/5, perfiles por tipo de vídeo (N/A justificado), normalización por minuto, tramos declarados (`spans.py`) y ficheros `.spans.json` junto a cada render (VA).
- 36 vídeos puntuados (`SHOWROOM/S2/H_qascore/SCORES.md`). Referencias al 100 % de peso cubierto: Last Man V003 81,8 · V002 74,8 · Point Guard V003 64,7. Las demos cubren 20–75 de 90 puntos aplicables: no comparables directamente.
- Parpadeo del anillo del atacante 3 (Last Man): causa raíz documentada en S1 (`stableOverlays`); V003 limpia, V002 aún marca LOCAL_BLINK.
- Informe de qc-floor-flicker corregido (contaba solo 50 fotogramas para el fin del tramo) sin cambiar aprobado/suspenso.

## 12. P9 Investigación, P10 Automatización, P11 Experimental
- **P9** radar de 30 tecnologías con licencia, coste y prueba real (`research/S2_TECH_RADAR.md`): Rapier sí (rebotes offline), cannon-es NR, IK propio se queda (CCD NR), ByteTrack mejor rastreador (EX), Blender bpy solo offline.
- **P10** `tools/lab/pipeline/run.py`: idea → jugada → puertas → guion + estimación de voz → edición → render → QC → paquete candidato con checklist humano. Reanudable, versionado, compara versiones, falla con motivo. Nunca publica (PF; pruebas VA).
- **P11** cronofotografía con jugadores v33 y portadas (RH), árbol de decisiones 3D con cámara corregida (VA geometría), terreno de presión (EX), pistas de balonmano/fútbol sala (EX).

## 13. Pruebas, recursos y ramas
- Integración final (head tras oleada 7): pytest 880 pasan, 7 omitidas; 8 suites JS rc 0; scripts de rebote ALL PASS / 41/41; tsc 0. Fallo preexistente no relacionado: `test_narrator.py::test_params_one_take_and_tags_only_on_change`.
- Recursos: 429 créditos ElevenLabs; 0 €; sin servicios nuevos; sin PC Ramon (solo autorizado para Learn).
- Ficheros de motor tocados (todos opt-in o solo-crash, con paridad): `t3d/Tactical3D.tsx`, `tactical/play.ts`, `t3d/realism-v3-3/motion33.ts`; `scripts/qc-floor-flicker.py` solo añade campos.

## 14. Decisiones para el propietario (recomendación en negrita)
1. Arco de tiro con gravedad en producción: **probarlo en el próximo reel** / mantener el actual.
2. Cámara cenital girada (−20 a −35°) para jugadores más grandes: **solo en planos de detalle; explicación con canasta arriba**.
3. Escuchar la comparativa de estilos y las 3 mezclas; elegir estilo por tipo de contenido.
4. Revisión de entrenador: 35 ítems Learn, lecturas Last Man v4, frase del dueño (X2), help_out, gortat2-a-seal (help late).
5. Parche `useLogo` en Tactical3D (`qa/USELOGO_RACE_PROPOSAL.md`): **aplicar** (riesgo bajo, carrera real medida).
6. Grabación con cámara fija ≥ 4 m + autorización de imagen para desbloquear Real Footage to 3D.
7. Fusión de la rama del laboratorio y del PR #59 del Knowledge Hub: siguen sin fusionar.
