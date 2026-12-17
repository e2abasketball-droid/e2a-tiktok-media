# TRIPLE IMPACT V2 — Informe de la causa de los cortes de narración (V1)

Fecha: 10 dic 2026. Herramienta: `tools/e2a_narration_validator.py` (E2A Continuous Narration Validator), análisis de señal.
**Escucha perceptiva humana: PENDIENTE.** Todo lo que sigue sale de mediciones, no de escucha.

## 1. Recorrido del audio V1 (verificado en el código)
1. ElevenLabs Nathaniel `eleven_v4`, UNA toma por versión (sin fragmentar). Prompt antiguo (`tools/narrator.py`, modo "lines"):
   cada frase en su propio párrafo (`\n\n`, 11 saltos) y una etiqueta de dirección por frase.
2. `tactical/episodes/ti/_voice-ti.py`: para llegar a 40 s **insertaba silencio** (tabla `PAUSES`) al final de 10–11 frases:
   A +5,35 s, B +8,9 s, C +6,2 s. El relleno era el suelo de la propia toma (≈ −87 dB, casi silencio digital).
3. `_audio-ti.sh` → `e2a_music.py`: ducking de la música 8 dB que **subía la música en cada pausa ≥ 0,45 s** (release 300 ms).
4. Remotion: un único `<Audio>` raíz (Tactical3D.tsx), fuera de cualquier `Sequence`. Sin concatenación.

## 2. Medición en tres etapas (silencio medido, no huecos del alineador)
| Versión | Toma original (raw) | Voz procesada | Master vs mezcla (render) |
|---|---|---|---|
| A | PASS · pausas 2,00 s | FAIL · 2 LONG · pausas 6,44 s | PASS · lag 0 ms · SNR residual 36,4 dB · misma duración |
| B | PASS · pausas 1,49 s | FAIL · 8 LONG · pausas 10,34 s | PASS · lag 0 ms · SNR 34,2 dB |
| C | PASS · pausas 1,53 s | FAIL · 4 LONG · pausas 7,48 s | PASS · lag 0 ms · SNR 34,4 dB |

## 3. Causas A–F
| Causa | Veredicto | Evidencia |
|---|---|---|
| A Generación fragmentada | **Descartada** | una sola toma por versión |
| B Padding por escena | **CAUSA PRINCIPAL** (en forma de pausas insertadas para encajar 40 s) | raw PASS → procesada FAIL; las ventanas del propietario coinciden con las pausas insertadas (tabla §4) |
| C Sequences de Remotion | **Descartada** | un `<Audio>` raíz; master = mezcla (SNR > 34 dB, lag 0) |
| D Procesado/ducking agresivo | **Agrava** | la música subía 8 dB en cada pausa ≥ 0,45 s → la pausa sonaba a "caída" |
| E Concatenación | **Descartada** | un solo archivo de voz, sin cortes |
| F Pausas en la generación | **Sin silencios anómalos en la toma** (raw PASS); **riesgo estructural de entonación** | la toma V1 no tiene pausas largas, pero el prompt con un párrafo + etiqueta por frase hace que cada frase arranque como una frase nueva (efecto de entonación, no medible como silencio; pendiente de escucha). Otros vídeos E2A (1-3-1 explained +9,1 s, etc.) usaban la misma inserción de pausas |

## 4. Ventanas candidatas del propietario (mapeadas sobre la voz V1)
"Hueco en la toma" = la misma frontera de palabras medida en la toma original; "insertado" = lo que añadió `_voice-ti.py`.

### Version A (V1 master, 40 s)

| Owner window | Measured gap in V1 voice | Text | Gap in the raw take | Inserted by the fit step | Type | Cause | Render vs mix | V2 fix | Status |
|---|---|---|---|---|---|---|---|---|---|
| 1.85-2.05 | 0.10 s at 2.01 s | and / everything | 0.10 s | 0.00 s | micro | source | identical (SNR > 34 dB) | kept | OK |
| 3.45-4.20 | 0.71 s at 3.41 s | changes. / In | 0.45 s | 0.26 s | natural (sentence end) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 7.20-7.90 | 0.61 s at 7.35 s | together. / Two | 0.31 s | 0.30 s | natural (sentence end) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 8.70-9.05 | 0.13 s at 8.90 s | top. / Three | 0.13 s | 0.00 s | natural (sentence end) | natural pause in the source | identical (SNR > 34 dB) | kept | OK |
| 10.45-10.80 | 0.25 s at 10.58 s | basket. / That's | 0.25 s | 0.00 s | natural (sentence end) | natural pause in the source | identical (SNR > 34 dB) | kept | OK |
| 12.10-13.00 | 0.47 s at 12.26 s | two-three. / Against | 0.31 s | 0.16 s | natural (sentence end) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 18.10-19.45 | 1.24 s at 18.29 s | inside. / But | 0.23 s | 1.01 s | artificial (too long) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 21.85-22.90 | 0.58 s at 22.09 s | outside? / Move | 0.25 s | 0.33 s | natural (sentence end) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 26.10-27.05 | 0.97 s at 25.81 s | rest. / Now | 0.20 s | 0.77 s | artificial (too long) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 28.55-29.60 | 0.57 s at 28.94 s | three-two. / More | 0.02 s | 0.55 s | natural (sentence end) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 32.75-33.85 | 0.58 s at 33.05 s | attention. / Same | 0.18 s | 0.40 s | natural (sentence end) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 35.05-35.60 | 0.23 s at 35.37 s | players. / Different | 0.00 s | 0.23 s | natural (sentence end) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 36.70-37.50 | 0.23 s at 37.14 s | priorities. / Which | 0.04 s | 0.19 s | natural (sentence end) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |

### Version B (V1 master, 40 s)

| Owner window | Measured gap in V1 voice | Text | Gap in the raw take | Inserted by the fit step | Type | Cause | Render vs mix | V2 fix | Status |
|---|---|---|---|---|---|---|---|---|---|
| 1.30-2.30 | 0.94 s at 1.37 s | scoring. / What | 0.15 s | 0.79 s | artificial (too long) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 3.40-4.45 | 0.99 s at 3.39 s | change? / In | 0.42 s | 0.57 s | artificial (too long) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 7.60-8.20 | 0.53 s at 7.73 s | together. / If | 0.23 s | 0.30 s | natural (sentence end) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 12.45-13.25 | 0.60 s at 12.68 s | rim. / That's | 0.20 s | 0.40 s | natural (sentence end) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 14.25-15.05 | 0.47 s at 14.44 s | two-three. / More | 0.15 s | 0.32 s | natural (sentence end) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 17.35-19.15 | 1.65 s at 17.54 s | drive. / Now | 0.26 s | 1.39 s | artificial (too long) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 21.25-22.45 | 1.17 s at 21.34 s | problems. / Try | 0.17 s | 1.00 s | artificial (too long) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 23.45-23.75 | 0.01 s at 23.75 s | three-two. / Three | 0.03 s | 0.00 s | natural (sentence end) | natural pause in the source | identical (SNR > 34 dB) | kept | OK |
| 25.90-27.35 | 1.28 s at 26.10 s | basket. / You | 0.19 s | 1.09 s | artificial (too long) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 30.40-31.90 | 1.17 s at 30.52 s | corners. / Different | 0.19 s | 0.98 s | artificial (too long) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 33.05-33.85 | 0.77 s at 33.02 s | opponents. / Different | 0.00 s | 0.77 s | artificial (too long) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 35.05-35.85 | 0.77 s at 34.96 s | priorities. / Which | 0.09 s | 0.68 s | artificial (too long) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |

### Version C (V1 master, 40 s)

| Owner window | Measured gap in V1 voice | Text | Gap in the raw take | Inserted by the fit step | Type | Cause | Render vs mix | V2 fix | Status |
|---|---|---|---|---|---|---|---|---|---|
| 2.35-3.00 | 0.63 s at 2.29 s | this? / Because | 0.35 s | 0.28 s | natural (sentence end) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 5.60-6.50 | 0.79 s at 5.79 s | priority. / In | 0.29 s | 0.50 s | artificial (too long) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 9.65-10.35 | 0.54 s at 9.85 s | together. / A | 0.24 s | 0.30 s | natural (sentence end) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 14.10-15.10 | 0.82 s at 14.31 s | basket. / That | 0.22 s | 0.60 s | artificial (too long) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 18.60-20.40 | 1.52 s at 18.91 s | rim. / But | 0.22 s | 1.30 s | artificial (too long) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 21.85-22.05 | none | (inside a word) | none | 0 | dip in energy, not a pause | low-energy consonant | identical | none | not an error |
| 23.25-24.25 | 0.57 s at 23.58 s | changes. / A | 0.05 s | 0.52 s | natural (sentence end) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 27.95-28.35 | 0.59 s at 28.17 s | basket. / More | 0.21 s | 0.38 s | natural (sentence end) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |
| 32.15-33.75 | 0.98 s at 32.65 s | attention. / Same | 0.00 s | 0.98 s | artificial (too long) | B: silence inserted by _voice-ti.py to reach 40 s; D: music ducking rose 8 dB in it | identical (SNR > 34 dB) | continuous take; no inserted silence; gentler ducking | FIXED in V2 |

## 5. Conclusión
Los cortes **no** venían de Remotion ni de la concatenación. Venían de (1) el silencio insertado en el montaje para estirar la
voz hasta 40 s y (2) el ducking que subía la música dentro de esos silencios. Además, (3) el prompt frase a frase es un riesgo de
entonación (cada frase arranca de nuevo). La toma V1 era técnicamente limpia, pero estaba escrita para leerse frase a frase y no
encajaba con los guiones nuevos del propietario, así que la V2 genera una toma continua nueva por versión, con un solo párrafo, y
deja de insertar silencio.
