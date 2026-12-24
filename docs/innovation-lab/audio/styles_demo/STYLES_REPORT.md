# 5 estilos de narración — tomas REALES medidas (Lab S2, ola 5, `audio5`, 21 dic 2026)

**0 llamadas a ElevenLabs, 0 créditos, nada publicado.** Entrada: las 5 tomas reales de Nathaniel (`eleven_v4`, 1 toma por
estilo, mismo guion de 20-21 palabras; `SOURCE.md`, 429 créditos ya gastados). Claude no puede escuchar: todo lo de abajo
son mediciones. La escucha humana sigue pendiente para todo.

## 0. Aviso importante sobre los tiempos de palabra
Las tomas llegaron **sin** alineación TTS ni Scribe guardada. Como no se podía llamar a ningún servicio, los tiempos de
palabra salen de una herramienta nueva, `tools/lab/audio/script_align.py`: alineación del guion CONOCIDO sobre la energía
del audio (programación dinámica; 0 créditos). **No es alineación TTS ni STT** y no demuestra qué se dijo (la regla 8 de
STT real sigue vigente). Validada contra la alineación TTS real de 8 tomas del corpus: error mediano de inicio de palabra
50-100 ms (55-75 % de las palabras a ≤ 100 ms; p90 170-260 ms); sesgo constante ≈ −40 ms (el inicio acústico va antes que
la alineación de ElevenLabs). Point Guard V002 falla (2 s) porque su JSON es una línea de tiempo de edición, no la toma
(ya se sabía). Suficiente para subtítulos por frases y para medir ritmo y pausas; **poco fiable para métricas de UNA palabra
dentro de una frase continua** (énfasis en "LOW": duración y nivel ±1 palabra).

## 1. Tabla de métricas (`style_compare.py`; tomas en bruto)

| Estilo | Dur s | WPM | Objetivo WPM | WPM artic. | Pausa punto (s) | Pausas % | F0 med Hz | F0 std st | F0 p10-p90 st | Contraste palabras dB | "LOW" nivel vs toma dB | "LOW" F0 st | LUFS bruto |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tactical_authority | 8.00 | 164.5 | 160-180 OK | 188 | 0.27 | 12 | 146 | 3.8 | 10.2 | 5.8 | +4.3 (1.ª) | +0.5 | −23.1 |
| curiosity_suspense | 7.44 | 167.1 | 165-205 OK (borde) | 183 | 0.25 | 9 | 159 | 4.6 | 12.4 | 5.6 | +5.5 (1.ª) | **+4.0** | −23.1 |
| documentary_storytelling | 8.08 | 162.2 | 125-155 **FUERA (+7)** | 194 | **0.47** | 16 | **130** | 4.2 | 11.9 | **9.5** | +3.8 | +2.5 | −24.6 |
| high_energy_social | 7.52 | 166.4 | 175-205 **FUERA (−9)** | 172 | 0.21 | **4** | **196** | 3.8 | 10.1 | 4.9 | +5.0 (1.ª) | +1.8 | −21.8 |
| educational_clarity | 8.88 | **146.9** | 140-165 OK | 171 | 0.39 | 14 | 138 | 3.9 | 10.7 | 7.4 | +3.9 (1.ª) | −1.0 | −23.9 |

Contorno de energía por frase (dB vs la frase más fuerte; detalle en `takes/style_compare.json`): en las 5 tomas la frase más
fuerte es "Watch the LOW man" (o el cierre en documental, plano: 0 / −0.4 / 0 dB). Curiosity tiene el contorno más marcado
(−3.7 → 0 dB y +4.6 st de tono en el giro), educational el cierre que más cae (−3.9 dB, −2.1 st).
Objetivos de pausa: documental y educational dentro; tactical (0.27 s vs 0.30-0.45) y curiosity (0.25 vs 0.30-0.45) algo cortos.

## 2. ¿Se distinguen los estilos? (honesto)
Umbrales conservadores (`style_compare.py`: ritmo ≥ 6 %, tono medio ≥ 1 st, rango ≥ 1.5 st, pausas …); un par necesita ≥ 3
rasgos por encima. Los 10 pares pasan, **pero dos pares solo por los pelos y en una sola dimensión perceptiva**:
- **tactical_authority vs curiosity_suspense: 3 rasgos, los tres de tono (media, rango, desviación).** Mismo ritmo
  (164 vs 167 WPM), pausas parecidas. Lo que los separa es la melodía: curiosity sube +4 st en "LOW" y tiene más rango.
  Si el oyente no percibe esa subida, **suenan casi igual**.
- **tactical_authority vs educational_clarity: 3 rasgos, los tres de tempo (WPM, WPM artic., pausa de punto).** Mismo
  registro y rango de tono. Educational es la misma voz, 11 % más lenta, con pausas más largas.
- **high_energy_social NO es más rápido**: 166 WPM, igual que tactical/curiosity, y fuera de su objetivo (175-205). Se
  distingue por el **registro agudo** (196 Hz, +5.6 st sobre tactical), menos pausas (4 %) y LUFS bruto +1.3 LU. Es "más
  alto de tono", no "más rápido".
- **documentary_storytelling NO es más lento en WPM** (162, fuera de 125-155): su diferencia es grave (130 Hz), pausas de
  punto largas (0.47 s) y mayor contraste entre palabras (9.5 dB). Es el estilo más distinto del resto.
- Conclusión: con `eleven_v4` las etiquetas de dirección **mueven el registro de tono y las pausas, casi no el ritmo**
  (4 de 5 tomas entre 162 y 167 WPM). Para un ritmo distinto hay que cambiar el TEXTO (frases más cortas/largas), no la etiqueta.

## 3. Procesado estándar (por toma)
`voice-dynamics.py --preserve` (curva por frase desde la hoja del estilo, solo sube) → ganancia fija a −14 LUFS + limitador
de pico solo si hace falta (`audio_qc2.master`). Resultado: las 5 a **−14.4/−14.5 LUFS, TP −1.5 dBTP** (dentro de ±1 LU).
`audio_detectors.py`: **5/5 PASS** (sin cortes, sin clipping, sin silencios > 1.5 s, 147-167 WPM). `e2a_narration_validator.py`
raw + processed: **5/5 PASS** (4 pausas NATURAL + 1-3 MICRO, 0 INTERRUPT). Ojo: AV_DESYNC y el validador usan las mismas
palabras estimadas por energía → son parcialmente circulares; no sustituyen a STT.

## 4. Demo de música adaptativa (3 estilos)
Pista de la biblioteca cinemática E2A (`music/cinematic/`, síntesis propia, sin botes), desplazada para que su *drop*
caiga en "Watch the LOW man"; `adaptive_mix.py` (ducking, preset de energía por estilo, corte en compás con el bpm de la
pista); 1 evento de la E2A Sound Design Library; master −14 LUFS.

| Estilo | Pista | Preset | Evento SFX | Mix LUFS / TP | Audio gate | Detectores |
|---|---|---|---|---|---|---|
| tactical_authority | cine-05 (hybrid 128) | −3 dB, margen 18 dB, 1 acento | OPTION_ACCENT en "LOW" | −14.2 / −1.5 | PASS (G15 INFO, H1 PENDIENTE) | WARN: margen med. 18.4 dB, 2 ventanas < 12 dB |
| curiosity_suspense | cine-03 (tension 130) | −3 dB, margen 18, build low-pass hacia el giro | PASS_REVEAL (riser) resolviendo en "Watch" | −14.2 / −1.5 | PASS | WARN: 16.6 dB, 2 ventanas |
| documentary_storytelling | cine-04 (emotional 115) | −4 dB, margen 20, sin acentos | MUSICAL_RESOLUTION en la última palabra | −14.2 / −1.5 | PASS | WARN: 18.6 dB, 2 ventanas |

Las ventanas < 12 dB caen en pausas (subida de música intencionada) o en la cola de la última palabra: decisión humana.

## 5. Pack de comparación
`STYLES_COMPARISON.mp3` (5 tomas procesadas, 1 s entre ellas, orden en `STYLES_COMPARISON_ORDER.txt`, −14.8 LUFS) y
`STYLES_COMPARISON.mp4` (1080x1920, 44.5 s, ffmpeg drawtext, sin Remotion): fondo navy #0B1C3D, nombre del estilo + cifras,
subtítulos blancos mínimos por frases desde las palabras **estimadas** (no TTS, no STT). La tipografía del título es Inter
Black (no hay TTF de Anton en el contenedor, solo woff2).

## 6. Pendiente de ESCUCHA HUMANA
1. ¿Se oye la diferencia tactical vs curiosity (solo tono) y tactical vs educational (solo tempo)? Prueba ciega con el MP3.
2. ¿"High energy" suena enérgico o solo agudo/tenso? ¿"Documentary" suena cálido o lento-plano (cierre plano)?
3. El énfasis en "LOW" en cada toma (las cifras de una sola palabra son de baja confianza).
4. Las 3 mezclas: ¿la música tapa en las 2 ventanas marcadas? ¿el riser/acento aporta o sobra? Sin botes de balón.
5. Timbre/artefactos de `eleven_v4` (clics, respiraciones, reinicios): ninguna métrica los ve; y STT real antes de usar
   cualquiera de estas tomas en un vídeo (regla 8).

## 7. Recomendación por tipo de contenido (provisional hasta la escucha)
- **Táctico Chicago / breakdown**: `tactical_authority` (dentro de objetivo, caída firme, énfasis en la palabra clave sin
  exagerar). Música: cine-05 o similar, margen 18 dB.
- **IQ / "¿qué harías?" / hook de reel**: `curiosity_suspense` — es el que mejor marca el giro (+4 st en "LOW"). Si la
  escucha dice que suena igual que tactical, reforzar con texto (pregunta + frase corta), no con más etiquetas.
- **Social de alta energía**: `high_energy_social` solo si el agudo gusta; NO da más velocidad. Para ritmo rápido,
  escribir frases más cortas.
- **Historia / perfil / reflexivo**: `documentary_storytelling` (el más distinto: grave, pausas largas). Vigilar que el
  cierre no quede plano.
- **E2A Learn / curso**: `educational_clarity` (el único realmente más lento, pausas dentro de objetivo).

Reproducir: `python3 tools/lab/audio/styles_pack.py all --manifest docs/innovation-lab/audio/styles_demo/takes/manifest.json
--out <showroom>/ --work /tmp/lab/audio5 --compare docs/innovation-lab/audio/styles_demo/takes/style_compare.json`
