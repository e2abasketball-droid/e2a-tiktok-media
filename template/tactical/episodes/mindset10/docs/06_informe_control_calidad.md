# EP10 · Informe de control de calidad (20 dic 2026)

**Máster:** `E2A_Mindset_EP10_Respect_Your_Coach.mp4` · 1080×1920 · 30 fps · H.264 + AAC 256k · 59,20 s · md5 d65950425588f34f2cc3ad41b44c3300
**Trial:** `E2A_Mindset_EP10_Respect_Your_Coach_TRIAL.mp4` (zoom 3 %, grade/sharpen, EQ de voz, misma toma) · SSIM 0,52 (< 0,95 ✓)

| Punto | Resultado | Cómo se comprobó |
|---|---|---|
| Precisión de la enseñanza | ✓ | La corrección ("hundirse antes del pase, rotar con el balón en el aire") es la regla de la X-Out del repo; la pregunta del jugador es constructiva y la respuesta es correcta |
| Coherencia táctica / animación | ✓ 29/29 | `learn/lib/validate_man.py` sobre ep10-fail, ep10-listen y xout2 (rangos, velocidades, aceleraciones, solapes, cadena del balón, geometría del pase, defensa activa). Ayuda del low man establecida antes de la recogida |
| Jugadores reales sin conductas negativas | ✓ | El error y la excusa los hace un personaje genérico (#3 azul); Duncan y Popovich solo aparecen en fotos reales |
| Exactitud del ejemplo profesional | ✓ | Ver `03_fuentes_caso_real.md` (ESPN 12 jul 2016, Fox Sports jul 2016, TPR). Cita en pantalla literal ("coach him critically") |
| Derechos de las fotos | ✓ con atribución | 4 fotos CC BY-SA 2.0 de Wikimedia Commons, crédito en pantalla en cada una y en el caption (`04_registro_fotos_licencias.md`) |
| Voz: una toma continua, sin cortes ni silencios añadidos | ✓ | Toma de 57,39 s colocada entera con +0,12 s; `narrator.py check` OK (Nathaniel, eleven_v4) |
| **STT real del máster** (Scribe sobre el audio subido del MP4) | ✓ | 146 palabras, idéntico al guion, sin repeticiones ni reinicios; última palabra "advantage." a 57,3 s. Audio QC: `media/qc/mindset10/` en la rama |
| Sincronía voz–subtítulos | ✓ | Subtítulos generados de la alineación de la toma; STT real confirma el desfase de +0,12 s (p. ej. "Tim" 41,18 s STT vs 41,20 s subtítulo) |
| Volumen / música | ✓ | Máster −14,2 LUFS, pico real −1,9 dBTP, LRA 2,2. Voz 15,2 dB sobre la música en banda de móvil (objetivo 12–18). Trial −14,6 LUFS / −1,5 dBTP |
| Efectos de sonido | ✓ ninguno | Sin SFX ni bote de balón; solo voz + música de la serie |
| Legibilidad de textos | ✓ (corregido) | Stills a tamaño móvil. En la primera versión los rótulos sobre las fotos no se leían: se oscureció la mitad inferior de las fotos y se bajaron los rótulos. Créditos de foto pequeños (16 px) pero presentes |
| Errores visuales de render | ✓ | `qc-floor-flicker.py`: 0 frames en blanco/teselados en los planos 3D. Marca 60 frames "oscuros" entre 47,2 y 49,2 s: es la foto de Popovich (pabellón oscuro), revisada a mano, no es un fallo |
| Hook | ✓ | Frase del brief en el segundo 0, sobre el triple abierto ya en el aire |
| Cierre | ✓ | Frase del brief + rótulo + logo E2A 2026 |

**Pendiente humano:** escucha completa con auriculares y en móvil (las mediciones no sustituyen la escucha).

**Créditos usados:** voz 443 (una toma) + STT real del máster 326. Sin generación de música (pista de la serie reutilizada).

**Fuente editable:** rama `claude/project-thread-f8yzp2` del repo e2a-tiktok-media, carpeta `template/tactical/episodes/mindset10/`
(jugadas, edición, generadores de planos 3D, montaje y audio, `final.sh`). Carpeta `source/` aquí: props del montaje, props de
los planos 3D, planos 3D renderizados, toma de voz original, alineación, mezcla final y especificación de audio.
