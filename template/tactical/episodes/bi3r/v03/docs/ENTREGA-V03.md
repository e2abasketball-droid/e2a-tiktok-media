# E2A_BASELINE_INBOUND_THREE_READS — FINAL V03 (master quality pass)

Estado: **ENTREGADO, NO PUBLICADO** (6 dic 2026). V01 y V02 intactos.
Rama `claude/project-thread-bx228g` (fuentes V03 aisladas: `_gen-bi3r3.py`, plays `bi3r3-r1/2/3`, `tools/bi3r3_validate.py`, `episodes/_gen-bi3r3.py`, `episodes/bi3r/v03/`).

## 1. Defectos encontrados (V02)
- **Bloqueo 2 (jugador 5):** llegaba esprintando (~4.3 m/s) y frenaba en seco → zancada bloqueada de 1.11 m, pelvis a 0.42 m = estocada/sentadilla exagerada (rodilla 135°).
- **Bloqueo 1 (jugador 4):** carrera de 0.5 s hasta el bloqueo → apertura 0.78 m, pelvis 0.74 m.
- **Orientación:** ambos bloqueadores miraban a X1 en vez de a la trayectoria del cortador; la cadera giraba hasta ~1 rad con los pies plantados (piernas torcidas).
- **Lectura 3:** 5 salía del bloqueo a los 3.72 s con 21 m/s² de aceleración (arranque instantáneo, sin reconocer el cambio).
- **Corrección de un informe anterior:** el informe de V02 decía "flexión de rodilla normal en los 10 jugadores"; no era cierto, el 135° del jugador 5 era la estocada del bloqueo 2. Lo corregimos aquí.

## 2. Arreglo de cada bloqueo
| | V02 | V03 |
|---|---|---|
| Bloqueo 1 (4) | pelvis 0.74 m, pies 0.78 m, gira con X1 | llegada desacelerada (0.95→1.70 s, curva suave), pelvis 0.91 m, rodillas 65/67°, pies 0.51 m (hombros 0.47), orientación fija perpendicular a la ruta de 1 |
| Bloqueo 2 (5) | pelvis 0.42 m, rodilla 135°, sprint+frenazo | caminar/trote decelerado 2.20→3.05 s, pelvis 0.95 m, rodillas 60/67°, pies 0.54 m, orientación fija |
- Ambos bloqueos quedan **fijos antes del contacto** (postura completa ~0.3 s antes de que llegue X1), sin moverse durante el contacto, brazos pegados al cuerpo (manos a ~0.35 m del torso), torso erguido (inclinación 12–14°).
- Salida natural: el 4 sale con paso suavizado (3.30→4.10 s); el 5 en lectura 2 baja con paso suavizado (antes era una estocada de rodilla 163°).

## 3. Defensores
- X1 frena de 5.5 a 1.1 m/s en el bloqueo 1, rodea y hace paso de recuperación; en el bloqueo 2 frena de 5.3 a 3.1 m/s y rodea.
- Lectura 3: X1 se recoloca más atrás para que el pase al 5 sea real ("5 OPEN" validado); X3 retrasado 0.25 s para coherencia.
- Validador: 0 fallos. Avisos aceptados: re-aceleración de recuperación de X1 (25.4 m/s², bajo el límite de 30).

## 4. Pivote y continuación del 5 (lectura 3)
Secuencia verificada en datos de pose: bloqueo mantenido hasta 3.90 s (antes 3.72) → el pecho gira hacia el aro (≈3.5–3.8 s) → transferencia de peso (inclinación 14°→27°, primer pie se levanta) → aceleración progresiva (perfil cúbico, pico 28.9 m/s² en lugar de 33–36) → continuación → pase (4.43) → recepción (4.85) → finalización. La congelación "DEFENSIVE SWITCH" cae justo en el momento de la salida. Sin teletransporte.

## 5. Otras correcciones
- Final nuevo (anexo 19:28Z): recap de 3 cortes reales de animación 3D (BASKET CUT → STAGGERED THREE → SWITCH & DIVE, 0.8 s cada uno, con un acento sutil), sobre "Don't force the first option."; último plano termina en "Read what the defense gives you." con "READ THE DEFENSE." y logo E2A 2026 pequeño. El último fotograma coincide con la posición del primer fotograma del hook → **bucle limpio**.
- Se eliminaron los paneles congelados del recap y la cola musical de V02.

## 6. Cambios de timing
- 0–39.19 s: idéntico a V02 (mismo guion, misma toma de voz, mismos subtítulos y cámaras).
- Pausa antes de "Don't force…" acortada (1.23 s) y entre las dos frases finales (0.25 s).
- **Duración: 48.44 s → 43.77 s** (−4.7 s). Termina 0.45 s después de la última palabra.

## 7. Clips de preview
A (bloqueo 1) + B (bloqueo 2) = fotogramas 615–786; C (cambio y continuación) = 960–1158. Revisados fotograma a fotograma antes del render final.

## 8. Validación post-render
- 1080×1920, 30 fps, 1313 fotogramas, 43.77 s, audio y vídeo con la misma duración (sin deriva).
- Loudness −14.7 LUFS, TP −1.4 dBTP (estándar −14 ±1, TP ≤ −1). Sin sonido de bote.
- qc-video PASS. 2 avisos revisados y son intencionados (igual que V02): destello de "FREEZE" en el hook (2.0 s) y corte "REWIND" al empezar la lectura 2 (15.8 s).
- 0 fotogramas negros; escaneo de luminancia del suelo sin caídas de un fotograma.
- Validador de jugada: 0 fallos (velocidad, aceleración, solapes ≥ 0.5 m, saque fuera hasta soltar, regla de 5 s, un solo balón).
- Trial: zoom 5 % + grade + EQ, SSIM 0.61 vs máster, −15.0 LUFS, TP −1.5.

## 9. Limitaciones
- X5 tiene un salto de pelvis en el instante 0.57 s de la jugada (lecturas 2 y 3) porque su carrera se partió en dos segmentos; ocurre **fuera de pantalla** (las tomas empiezan después) y no se ve.
- O2 tiene un salto de un fotograma al empezar el corte, igual que en V02, tapado por el corte de plano.
- Postura de bloqueo: el motor no tiene contacto físico real; el "contacto contenido" es proximidad + frenado del defensor, no colisión simulada.
- Pliegue conocido del renderizador: pantalón visible bajo el borde de la camiseta en primeros planos bajos.
- La toma de voz se reutiliza (0 créditos nuevos de ElevenLabs).

## 10. Archivos
- `E2A_BASELINE_INBOUND_THREE_READS_FINAL_V03.mp4` — 43.77 s, 1080×1920, 30 fps.
- `E2A_BASELINE_INBOUND_THREE_READS_TRIAL_V03.mp4` — variante para trial reel (no publicada).
- `E2A_BASELINE_INBOUND_THREE_READS_V03_en.srt`, `cover-V03.jpg` (fotograma real), `qc-contact-sheet-V03.png`, `V03_screens-switch_frames.png`.

Nada publicado ni programado. Publicación solo con orden explícita.
