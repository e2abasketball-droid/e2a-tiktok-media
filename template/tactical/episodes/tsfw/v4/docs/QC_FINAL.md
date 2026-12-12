# QC final — Two screens V00–V03 (12 dic 2026)

Herramientas: `scripts/qc-video.py`, `scripts/qc-floor-flicker.py`, ffmpeg `ebur128` + `blackdetect`,
`tools/audio/e2a_audio_gate.py`, validadores de jugada (`_gen-tsfw3.py`), hojas de contacto a 1 fps.

| | V00 Original Corrected | V01 Offensive Advantage | V02 Make The Right Read | V03 Defensive Dilemma |
|---|---|---|---|---|
| Duración | 36.97 s | 26.66 s | 28.20 s | 27.08 s |
| Formato | 1080×1920, 30 fps, H.264 + AAC | igual | igual | igual |
| Loudness integrado | −14.7 LUFS | −14.1 LUFS | −14.1 LUFS | −14.1 LUFS |
| True peak | −1.9 dBTP | −2.0 | −2.1 | −2.1 |
| qc-video | PASS | PASS | PASS | PASS (aviso: 1 transitorio) |
| Fotogramas negros | 0 | 0 | 0 | 0 |
| Parpadeos del suelo (blinks/dips) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Puerta de audio (Sound Design v1) | toma original, sin cambios de voz | WARN (solo guía de densidad) | PASS | WARN (falso aviso G5b, sin impactos fuertes) |
| Voz | toma original lIJLJ5PN5tZhcHOqUYYT | toma nueva wf3VuZc8 (sha sin cambios tras mezcla) | klR1Ny5X | KmOZFLY6 |
| Bote de balón | ninguno | ninguno | ninguno | ninguno |
| Subtítulos | blancos mínimos (estándar E2A) | igual | igual | igual |
| CTA | DM ‘CONTENT’ original reaplicado (audio bit a bit) | Which one are you taking? | How many reads did you get right? | How would you defend this? |

Jugada (las cuatro usan la misma): validadores corte 44/44, triple 39/39, dentro 44/44 PASS.

## Revisiones visuales hechas
- Rótulos bajo las pestañas de lecturas (y 340) en los cuatro vídeos; sin solapes.
- V01: cámara del CTA ya no queda detrás del tablero; sin pestañas sobre el aro en el final.
- V02: rótulo fijo "YOU = #1" estable en los 3 primeros segundos (la etiqueta flotante cambiaba de lado).
- V03: cámaras en diagonal desde el fondo (yaw ~145/215); a 180° el tablero tapaba la acción.
- Comparación de primeros fotogramas: `first_frames_V01-V03.jpg` (0 s y 1.5 s de cada versión).

## Avisos conocidos (no bloquean)
- El "gold jitter" alto en el CTA de V02/V03 es el propio recuadro del CTA entrando sobre un movimiento de cámara, no un parpadeo del suelo (blinks 0).
- Logotipo central de la pista visto en espejo desde ciertos ángulos (motor, ya presente en el original).
- **Escucha humana pendiente** (H1) en los cuatro másteres.
