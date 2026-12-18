# E2A Studio V3 — Voces y música

## Narración (Nathaniel, continuidad de marca)
Voz 9rR45HW0vcBmpCbkc4m9 · eleven_v4 · sin ajustes de voz · etiquetas de dirección por frase · flow ElevenLabs "E2A Studio V3 narration" (NodBOtD9yf2cQZhYqsXF).
Por petición del brief se generaron **dos interpretaciones por guion** (generations_count 2): 1.662 créditos en total. **No regenerar.**

| Toma | Duración | Generación | Lectura medida | Elegida |
|---|---|---|---|---|
| A1 | 28.92 s | wvir8d1MQLWJgUsTJmf8 | Pausas más amplias; cierre CTA descendente (−19 semitonos): suena a final | **Sí (A)** |
| A2 | 28.29 s | KE44ZXX57S7WMMb8F9I5 | Más rápida; CTA queda más plano | Alternativa |
| B1 | 27.64 s | s15HEPdf2U9J96Ql42wx | Correcta; enumeración más pegada | Alternativa |
| B2 | 27.72 s | LLnchbWlE6spRGfcTJSe | Respiración natural tras "the training,"; más cálida | **Sí (B)** |
| C1 | 25.97 s | gigPFQFd9ZkATEpeZ1se | Hook con menos rango | Alternativa |
| C2 | 25.39 s | enKaUdBpap47PKXKy9jn | Hook con más rango tonal; CTA descendente | **Sí (C)** |

Transcripción local (whisper small.en) de las 6 tomas: texto completo correcto; "DM us" se transcribe "DMS" (normal en STT, se oye "D-M us").
**La elección se hizo midiendo tono, pausas y ritmo; no puedo escuchar.** Las 6 tomas van en `03_AUDIO/voice_takes/` para que el dueño las compare. Cambiar de toma = volver a montar (gen_v3.py `TAKES`), sin gastar créditos.

La voz se coloca en bloques cortados en silencios medidos (nunca dentro de una palabra, sin estirar). 1–2 "respiraciones visuales" por versión dejan sonar la música.

## Música: E2A_Hammer_Action_Music.wav (exacta, sin modificar salvo EQ/nivel)
- 70.889 s, 44.1 kHz. Entrada en el segundo 1.15 de la fuente (candidato del brief).
- Tempo medido ≈148 BPM; frases de 2 compases cada 3.24 s → marcas de montaje en 3.27, 6.51, 9.75, 12.99, 16.23, 19.47, 22.71, 25.95, 29.19, 32.43 s.
- La pista tiene 4 cortes de 0.1 s justo antes de un tiempo fuerte (fuente 7.58, 14.08, 20.55, 30.3): se usan como acentos de corte.
- La pista acaba de golpe (70.89 s, recortada de un tema más largo): los finales usan un tiempo fuerte + fundido corto.
- Mezcla: EQ −2.5 dB a 2.5 kHz (deja sitio a la voz), ducking por sidechain (ataque 80 ms, release 350 ms). Voz 16–17 dB por encima de la música durante el habla; la música recupera 11–13 dB en los huecos.

## Sonoridad (medida, no escuchada)
| Versión | Full Mix | Sin música |
|---|---|---|
| A | −14.6 LUFS / TP −2.0 dBTP | −15.0 / −2.0 |
| B | −14.5 / −2.0 | −15.0 / −2.1 |
| C | −14.6 / −2.0 | −15.0 / −2.0 |
Objetivo del brief: −14 a −16 LUFS, ≤ −1 dBTP (estándar E2A −14 ±1). Sin botes de balón, sin whooshes.
