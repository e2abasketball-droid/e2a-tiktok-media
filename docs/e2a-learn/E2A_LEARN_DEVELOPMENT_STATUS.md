# E2A_LEARN_DEVELOPMENT_STATUS

Documento central de control y reanudación del **Master Prompt "E2A Learn Autonomous Development & Quality Control" V001**
(propietario, 19 dic 2026). Se actualiza al cerrar cada lote. Solo se marca "hecho" con evidencia verificable.

- Última actualización: **2026-12-19 · checkpoint CP-03 (lote 3: fase 6, simulador Basketball IQ)**
- Copias: repo de medios `e2a-tiktok-media`, rama `claude/project-thread-yavgx0`, carpeta `docs/e2a-learn/` ·
  Knowledge Hub (PR, rama `claude/project-thread-yavgx0`) · carpeta del proyecto `E2A_LEARN/E2A_LEARN_DEVELOPMENT/`.
- Reglas que se mantienen: nada publicado, nada fusionado sin el propietario, ningún máster aprobado borrado,
  0 créditos de ElevenLabs usados, 0 € de gasto. **E2AL-056 V2: audio intacto hasta la escucha C-056-2.**

## 1. Estado por fase

| Fase | Trabajo | Estado | Evidencia |
|---|---|---|---|
| 1 | Inventario y auditoría de masterclasses | **HECHO (lote 1)** | `E2A_LEARN_REGISTRY.md/.csv/.json` |
| 2 | Detección automática de errores | **HECHO v1** (validado en 60 + 60 props) | `template/learn/tools/learn_qa.py`, `template/learn/QA_SCANNER.md`, `qa/E2AL-NNN.md` |
| 3 | Corrección de audio y animación verificados | BLOQUEADA por decisiones del propietario (ver §4) | — |
| 4 | Biblioteca de componentes visuales | PENDIENTE | — |
| 5 | Ejercicios y recursos educativos (5 pilotos) | **HECHO v1 (5 pilotos), pendiente revisión de entrenador** | `pilot-resources/out/` |
| 6 | Simulador Basketball IQ (5 situaciones) | **HECHO v1 (7 preguntas), pendiente revisión de entrenador** | `interactive/learn-iq/`, artefacto privado |
| 7 | Prototipo de plataforma | PENDIENTE | — |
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

## 4. Decisiones pendientes del propietario
1. Escuchas P1: 056 (C-056-2), 054 (C-054-2), 024 (0:14), 026 (corte V2), 055 (C-055-2), 009 (C-009-4).
2. Los A-DROPOUT aplazados (≈20 vídeos): ¿se corrigen en la Fase 3 (sin créditos, empalme desde la toma original) o siguen aplazados?
3. ¿Se aplica SYS-7 (rótulos) a los vídeos que aún no lo tienen (55 rótulos en ~20 vídeos)? Requiere re-render del vídeo (no del audio).

## 5. Ramas y archivos
- `e2a-tiktok-media` · `claude/project-thread-yavgx0` (desde `41dscu` 3f12334, E2AL-007 V4): `template/learn/tools/learn_qa.py`,
  `template/learn/QA_SCANNER.md`, `docs/e2a-learn/` (este documento, registro, `qa/`, `tools/build_registry.py`,
  `pilot-resources/`), `interactive/learn-iq/`.
- `e2a-ai-knowledge-hub` · `claude/project-thread-yavgx0`: copia de este documento y del registro (PR sin fusionar).
- Carpeta del proyecto: `E2A_LEARN/E2A_LEARN_DEVELOPMENT/` (copia de todo + informes QA).
- No se ha tocado ningún máster, ninguna rama de episodio ni `e2a-learn-masters`.

## 6. Próximas acciones (orden)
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
