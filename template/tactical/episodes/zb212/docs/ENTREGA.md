# E2A 2-1-2 ZONE BREAKER — Weak-side Pin & Skip (3 reels) — ENTREGA

**Estado: SIN PUBLICAR. Nada programado en Metricool.** Revisión del propietario pendiente.
Fecha: 10 dic 2026. Rama media `claude/project-thread-d1dmmy`.

## Las tres versiones (misma jugada, mismo resultado validado)
| Carpeta | Uso | Gancho (voz) | Portada | Duración | LUFS / pico |
|---|---|---|---|---|---|
| A_Aggressive_Zone_Killer | Reel normal | "STOP passing around the zone! Attack behind it." | DESTROY THE 2-1-2 | 27.0 s | −14.0 / −2.1 dBFS |
| B_Impossible_Decision | Trial 1 | "ONE screen! TWO ways to score!" (payoff primero) | ONE SCREEN. TWO OPTIONS. | 28.5 s | −14.0 / −2.2 dBFS |
| C_Hidden_Weakness | Trial 2 | "The two-one-two zone has a blind spot. Attack it!" | THE ZONE'S BLIND SPOT | 28.7 s | −14.1 / −2.2 dBFS |

Cada carpeta: master 1080×1920 30 fps, portada PNG, SRT, guion (JSON), voz procesada (MP3), gancho 3 s (540p), hoja de contactos, informe de audio.

## Control de calidad
- Jugada: `zb212_validate.py` 61/61, `test-play` triple 28/28 + interior 31/31. Las dos lecturas tienen defensa real (cierre tardío de X4 / ayuda tardía).
- Voz: una toma continua de Nathaniel por versión (A 25.7 s, B 27.1 s, C 27.3 s); Scribe real: todas las palabras dichas, sin repeticiones; gancho +5.4 / +9.2 / +2.7 semitonos sobre la mediana. Sin silencios insertados.
- Últimos 10 s de cada master transcritos con Scribe: termina en la frase final, nada detrás (PASS ×3).
- Vídeo: 0 fotogramas negros, 0 parpadeo de suelo; master = mezcla (SNR 36.6 / 33.8 / 34.4 dB).
- Sonido (Sound Design v1, diseño distinto por versión): gate A PASS, B WARN (dos acentos de opción a 0.26 s), C PASS. Sin bote de balón.
- +3 / +2 solo tras entrar el balón. CTA "FOLLOW FOR MORE EUROPEAN BASKETBALL" solo visual. Sin logo, fundido ni silencio al inicio.

## Límites conocidos
- Más cortos que los 33–40 s del brief (velocidad natural elegida por el propietario; relleno prohibido).
- Jugadores pequeños en planos abiertos/cenitales (B plano de bloqueo + skip algo abierto).
- Falta escucha humana con auriculares y móvil.

## Créditos ElevenLabs
3 tomas + Scribe 1,248 cr; pruebas finales Scribe 3 × 55 cr. Nunca regenerar las tomas (IDs en docs/TAKES.md).

## Docs
`docs/01_TACTICAL_VALIDATION.md`, `02_VERSIONS_HOOKS_SOUND.md`, `03_TRACKING_TABLE.csv` (24 h / 72 h / 7 d), `E2A_ZONE_OFFENCE_VIRAL_DNA.md`, `TAKES.md`.
