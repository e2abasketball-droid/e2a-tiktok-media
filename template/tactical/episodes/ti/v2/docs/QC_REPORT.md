# TRIPLE IMPACT V2 — QC report (medido, 10 dic 2026)

| Check | A | B | C |
|---|---|---|---|
| Formato | 1080×1920, 30 fps, 987 fr, 32,90 s | 1080×1920, 30 fps, 1.208 fr, 40,27 s | 1080×1920, 30 fps, 1.035 fr, 34,50 s |
| Loudness integrado / true peak / LRA | −14,1 LUFS / −2,1 dBFS / 2,5 LU | −14,1 / −1,8 / 1,6 | −14,2 / −2,1 / 2,0 |
| Fotogramas negros (blackdetect) | 0 | 0 | 0 |
| Parpadeo del suelo (qc-floor-flicker) | 0 malos | 0 malos | 0 malos |
| Encuadre (tactical_framing.check) | 0 avisos | 0 avisos | 0 avisos |
| Audio master vs mezcla (lag / ganancia / SNR residual / peor palabra) | 0 ms / 0.999 / 38.0 dB / 28.2 dB | 0 ms / 0.998 / 34.6 dB / 27.6 dB | 0 ms / 0.998 / 36.3 dB / 27.5 dB |
| Validador de narración, voz procesada | PASS (pausas 0,58 s) | 1 aviso: 0,19 s "defenders \| higher" (silencio digital de la toma) | PASS (0,54 s) |
| Validador, toma original | PASS | 3 huecos digitales de 0,14–0,18 s dentro de frase (generados por ElevenLabs) | PASS |
| Duración 38–42 s | NO (32,9 s, sin relleno a propósito) | Sí | NO (34,5 s) |
| Sonido de bote / zapatillas | ninguno añadido; músicas de V1 | ídem | ídem |
| Jugadas | las mismas jugadas validadas de V1 (ti_validate 116/116), sin cambios | | |
| Escucha perceptiva humana | **PENDIENTE** | **PENDIENTE** | **PENDIENTE** |

Validador = `tools/e2a_narration_validator.py`; JSON en `docs/qc/`. El master conserva la mezcla al 100 % (lag 0, SNR > 34 dB): el render no añade cortes.
