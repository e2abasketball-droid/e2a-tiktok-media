# BOX ELEVATOR V3: entrega (6 dic 2026)

**Estado: NO publicado.** La V2 sigue intacta en `../V2/`.

## Archivos
- `E2A_Box_Elevator_Two_Options_V3_9x16_master.mp4`: 1080×1920, 30 fps, 36,5 s, −14,8 LUFS, pico −1,7 dBTP.
- `E2A_Box_Elevator_Two_Options_V3_540p_preview.mp4`, `..._cover.jpg`, `..._V3.en.srt`.
- `previews/camera_test_A_B_C_vs_V3.mp4`: prueba de tres cámaras (A = V2, B = +15 %, C = +25 % y más alta) frente a la cámara V3 en Elevator + primera finalización (cada panel en su propio tiempo).
- `previews/V2_vs_V3_side_by_side.mp4`, `previews/V3_contact_sheet.jpg`.
- `docs/ERRORS_REPORT_V3.md`, `docs/COMPONENTS_V3.md`, `docs/SILENT_TEST_V3.md`, `docs/FRAMING_CHECK_V3.txt`.

## Cámaras: por qué la V3
Abrir la cámara de forma uniforme (B y C) no resuelve el problema: O2 sigue fuera ~75 fotogramas y el aro sigue cortado o fuera en la primera finalización. La V3 encuadra por jugadores proyectados: 0 fotogramas con jugadores fuera o cortados en Elevator, corte, opción 1 y opción 2, y aro dentro durante el tiro.

## Voz y audio
Cero créditos: re-corte de la toma V2 de Nathaniel (hook "Two screens. One defender."). Música original sin botes, silenciada hasta la primera palabra.

## Proyecto editable (rama `claude/project-thread-ovsgl7` de e2a-tiktok-media, carpeta `template/`)
- Jugadas: `tactical/specs/_gen-box-elevator-v3.py` → `tactical/plays/bxe3-a-trail.json`, `bxe3-b-switch.json` (test-play 56/56, validador 29/29).
- Edición: `tactical/episodes/_gen-box-elevator-v3-reel.py` (`--req-out` escribe los requisitos de encuadre).
- Voz y audio: `tactical/episodes/box-elevator-v3/_voice-bxe3.py`, `_audio-bxe3.sh`.
- Validador de encuadre: `scripts/tactical_framing.py check`.
- Render: 1080p en bloques de ≤390 fotogramas, `--muted`, y mux con `public/box-elevator-v3/mix.final.wav`.
