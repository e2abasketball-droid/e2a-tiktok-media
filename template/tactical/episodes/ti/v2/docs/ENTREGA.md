# E2A TRIPLE IMPACT V2 — ENTREGA (10 dic 2026)

**Estado: SIN PUBLICAR y sin programar.** La V1 se conserva intacta en la carpeta superior.

## Masters (1080×1920, 30 fps, −14 LUFS)
| Versión | Archivo | Duración |
|---|---|---|
| A · Transformation (Reel normal) | `A_TRANSFORMATION_V2_NORMAL/E2A_Zone_Comparison_A_Transformation_V2_NORMAL_9x16_master.mp4` | 32,9 s |
| B · Coaching Challenge (Trial 1) | `B_COACHING_CHALLENGE_V2_TRIAL/E2A_Zone_Comparison_B_Coaching_Challenge_V2_TRIAL_9x16_master.mp4` | 40,3 s |
| C · Basketball Experiment (Trial 2) | `C_BASKETBALL_EXPERIMENT_V2_TRIAL/E2A_Zone_Comparison_C_Basketball_Experiment_V2_TRIAL_9x16_master.mp4` | 34,5 s |

Cada carpeta contiene: master, preview completa 540p, primeros 3 s, primeros 5 s, portada, SRT sincronizado, hoja de contactos,
`audio/` (voz aislada procesada + toma original de ElevenLabs) y `script/` (guion final y JSON de la toma).

## Qué se arregló
- **Causa de los cortes (V1):** el montaje insertaba silencio al final de las frases para llegar a 40 s (A +5,35 s, B +8,9 s, C +6,2 s), y el ducking subía la
  música 8 dB dentro de cada pausa. No era Remotion ni la concatenación (el master es idéntico a la mezcla). Detalle con todos tus timestamps: `docs/AUDIO_ROOT_CAUSE.md`.
- **V2:** una toma continua nueva por versión (un párrafo, sin pausas insertadas), ducking suave y validador automático en tres etapas. Comparación: `docs/waveforms/`.
- **Visual:** cámara móvil (jugadores más grandes en A y B, del +27 % al +105 %), canasta arriba, conteo 2 / 3 nuevo, mapa de responsabilidad individual, fusión de cobertura,
  ventana de penetración real, trazas de rotación, C sin tablas. `docs/VISUAL_V1_VS_V2.md` y `docs/previews/V1_vs_V2_*.jpg`.
- **Permanente en el pipeline E2A:** AUDIO SYSTEM V2 y VISUAL SYSTEM V2 (CLAUDE.md, docs 05/06/07/08, `tools/narrator.py`, `tools/e2a_narration_validator.py`). Ver `docs/COMPONENTS_V2.md`.

## Créditos
Tres tomas nuevas de Nathaniel (eleven_v4): A 332, B 362, C 347 = **1.041 créditos**. No se regenera nada más.

## Atención
- A (32,9 s) y C (34,5 s) quedan por debajo de 38–42 s: las tomas continuas leen tu guion así, y estirarlas con silencio era la causa del problema.
  Si las quieres de 38 s, lo limpio es alargar el guion unas 10–12 palabras (toma nueva, solo con tu OK).
- B: un hueco de 0,19 s en "defenders | higher" que generó ElevenLabs. La música lo cubre, pero hay que escucharlo.
- **Escucha humana pendiente** en las tres versiones (no puedo escuchar). Test de principiante: no había ninguna persona disponible; hay una evaluación interna con sus límites.
  Lista completa: `docs/HUMAN_REVIEW_PENDING.md`.

## QC
`docs/QC_REPORT.md` (loudness, true peak, negros 0, parpadeo 0, encuadre 0 avisos, audio del master = mezcla, jugadas 116/116) y `docs/MOBILE_TEST.md`.
Composiciones editables: generadores `template/tactical/episodes/ti/v2/_gen-tiv2-{a,b,c}.py` (rama `claude/project-thread-hhxwyf`) y props en `docs/compositions/`.
