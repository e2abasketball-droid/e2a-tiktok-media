# E2A — "Nonstop 3v2 → 2v1" · V001 (26 dic 2026) · SIN PUBLICAR

Recreación 100 % en gráficos 3D (Graphics Engine gev2 V3, formato Coaching Lab) del reel de referencia
de Instagram DhYitply1pz (pizarra 2D, solo texto). Guion nuevo en inglés, narrado por Nathaniel.

## Archivos
| Archivo | Qué es |
|---|---|
| E2A_NONSTOP_V001_MASTER.mp4 | Reel principal 35,6 s, 1080×1920, 30 fps, 18 planos |
| E2A_NONSTOP_V001_TRIAL.mp4 | Trial reel 38,7 s: gancho distinto ("You shoot it? Then you sprint back. Alone."), cámaras giradas, equipaciones invertidas, otro montaje y música; MISMA toma de voz |
| E2A_NONSTOP_V001_COVER.jpg | Portada 1080×1920 |
| *_MASTER.srt / *_TRIAL.srt | Subtítulos |

## El ejercicio (regla de la referencia)
3 contra 2 con un tiro y sin rebote ofensivo → **quien tira vuelve esprintando solo** → los dos defensores atacan 2 contra 1 →
los otros dos atacantes se quedan a defender → entran los tres siguientes. Ojo: en Coaching Lab 001 (sin publicar) vuelve el
pasador; aquí vuelve el tirador, como en la referencia.

## Mejoras de guion frente a la referencia
Gancho en 2 s ("This transition drill never stops"), reglas en frases cortas, el giro explicado con imagen ("No admiring the shot"),
beneficio ("Everyone attacks, defends and sprints. No lines. No rest.") y CTA de guardar.

## QC
- Jugadas validadas antes del render: `tools/nonstop_validate.py` 11/11 PASS (tirador 7,2 m/s, compromiso del defensor antes del pase, #5 libre 4,8 m…); `cl001v2_validate.py` 27/27.
- Audio: −14 LUFS integrado, true peak −2,2 dBTP, sin sonido de bote, SFX de la librería E2A, `e2a_audio_gate` PASS (master y trial). Falta tu escucha humana.
- STT real (Scribe) de los últimos 10 s del master = guion exacto, sin restos del gancho del trial.
- 0 parpadeos / 0 saltos de luma. Máx. 2 gráficos, títulos fuera de jugadores, subtítulos blancos mínimos.

## Créditos ElevenLabs
Voz 319,5 cr (1 toma, no regenerar) · STT 55 cr master + 55 cr trial. SSIM trial vs master 0,56 (muy distinto: otro gancho, cámaras, equipaciones y montaje).

## Código
Repo media, rama `claude/project-thread-dxchta`, carpeta `template/tactical/episodes/coachinglab/nonstop/`.
