# ENTREGA · E2A BOX SCREEN THE SCREENER V3 (Total Basketball Realism Overhaul) · 11 Dec 2026

**NO publicado, nada programado.** V1 y V2 intactas.

| archivo | qué es |
|---|---|
| `E2A_Box_Screen_The_Screener_V3_9x16_master.mp4` | master 1080×1920, 30 fps, 29,3 s, −14,1 LUFS, TP −2,1 dBTP |
| `E2A_Box_Screen_The_Screener_V3_9x16_preview_no_graphics.mp4` | la misma edición sin gráficos, títulos ni subtítulos (con audio) |
| `tests/TEST03…TEST10_*.mp4` | tests aislados sin gráficos ni subtítulos: primer pase, O4 parado, mano a mano completo, primer plano del mano a mano, salida en bote + parada, X1, pantalla decisiva, pase final + finalización (cenital + lateral + repetición a media velocidad) |
| `E2A_Box_Screen_The_Screener_V3.srt` | subtítulos blancos (23 frases, tiempos reales Scribe) |
| `E2A_Box_Screen_The_Screener_V3_narration.mp3` | narración aislada (toma V2 reutilizada, 0 créditos) |
| `E2A_Box_Screen_The_Screener_V3_cover.png` | portada |
| `00-GUION-FINAL.md` | guion final |
| `qc/contact_sheet.jpg`, `qc/master_last10s.mp3` | hoja de contactos; extracto usado para el STT de los últimos 10 s |

Informes (rama `claude/project-thread-cwbq5h`, `template/tactical/episodes/bsts/v3/docs/`): 01 causas verificadas, 02 correcciones,
03 V2 vs V3, 04 QC, 05 mejoras permanentes, + suite de regresión V2/V3, Ball Control V2/V3, gates, validador, gate de audio.
Estándares nuevos: `produccion/E2A_BASKETBALL_ACTION_CONTRACTS.md`, `produccion/E2A_SUBTITLE_STANDARD.md`.
Proyecto editable: `template/tactical/specs/_gen-bsts-v3.py` (jugada) y `template/tactical/episodes/bsts/v3/` (edición, audio, render, QC, SRT, portada, tests).

Pendiente del propietario: revisión y **escucha humana** (Claude analiza la señal, no escucha). Si se publica: falta la versión trial (regla 3).
