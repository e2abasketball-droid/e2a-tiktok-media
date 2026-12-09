# ENTREGA — E2A Basketball: The 1-3-1 Zone Explained (9:16, 50.6 s)

Brief del propietario: 8 dic 2026 23:17Z. **No publicado.** Rama `claude/project-thread-w32vha` (base difcbo a8c55bd).

## Dónde están
La carpeta del proyecto está llena (10 GB): solo admite archivos pequeños. Los vídeos e imágenes están en el repo de medios,
rama `claude/project-thread-w32vha`, carpeta `media/manual/the-1-3-1-zone-explained-2026-12-08*`. En la carpeta del proyecto: SRT y documentos.

## Entregables
| # | Entregable | Archivo |
|---|---|---|
| 1 | Master | `E2A_The_1_3_1_Zone_Explained_9x16_master.mp4` (1080x1920, 30 fps, 50.63 s, -14.0 LUFS, TP -1.4) |
| 2 | Preview completo | `E2A_131_full_preview_540p.mp4` |
| 3 | 2 previews de hook | `E2A_131_hookA_preview.mp4` (hook A, 5.3 s) · `E2A_131_hookB_preview.mp4` (hook B, 4.0 s) |
| 4 | Reconstrucción táctica 2D | `E2A_131_2D_reconstruction.mp4` + `E2A_131_2D_sheet.png` |
| 5 | Mapa de responsabilidades | `E2A_131_responsibility_map.png` |
| 6 | Guion final (inglés) | `FINAL_SCRIPT.md` |
| 7 | Narración final | `public/z131x/nathaniel-z131x-take-raw.mp3` (toma) + `mix.final.wav` (regenerable con `_audio-z131x.sh`) |
| 8 | SRT | `E2A_The_1_3_1_Zone_Explained.srt` (30 subtítulos, tiempos reales) |
| 9 | Miniatura vertical | `E2A_The_1_3_1_Zone_Explained_cover.png` |
| 10 | Proyecto editable | `tactical/specs/_gen-z131x.py`, `tactical/episodes/_gen-z131x-reel.py`, `tactical/episodes/z131x/`, `src/t3d/resp3d.tsx` |
| 11 | Informe QC | `QC_REPORT.md` |
| 12 | Mejoras reutilizables | `REUSABLE_COMPONENTS.md` + `REFERENCE_ANALYSIS.md` |
| + | Variante trial (regla del propietario) | `E2A_The_1_3_1_Zone_Explained_9x16_trial.mp4` (misma toma, SSIM 0.64) |

## Reproducir (desde template/)
```
python3 tactical/specs/_gen-z131x.py                 # 4 jugadas + estados
python3 tools/z131x_validate.py                      # 29/29
bash tactical/episodes/z131x/_audio-z131x.sh          # voz + música -> public/z131x/mix.final.wav, props /tmp/z131x/props.json
bash tactical/episodes/z23/_render.sh /tmp/z131x/props.json c1.mp4 1 0 379   # (4 bloques; unir con el filtro concat)
python3 tactical/episodes/z131x/_srt-z131x.py out.srt
```

## Créditos ElevenLabs
Una toma continua de Nathaniel (1,124 cr) + transcripción Scribe (242 cr). No regenerar nunca.
