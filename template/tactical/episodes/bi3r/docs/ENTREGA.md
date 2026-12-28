# E2A_BASELINE_INBOUND_THREE_READS: entrega V01 (6 dic 2026). NO publicado, nada programado.

## Archivos
- `E2A_BASELINE_INBOUND_THREE_READS_FINAL_V01.mp4`: Reel principal. 30,85 s, 1080×1920, 9:16, 30 fps, H.264 + AAC 48 kHz, −14,5 LUFS, true peak −1,4 dBTP.
- `E2A_BASELINE_INBOUND_THREE_READS_TRIAL_V01.mp4`: versión para trial reel (misma toma de voz; zoom 3 %, grade, EQ de voz, re-encode; SSIM 0,58), −14,6 LUFS, TP −1,5.
- `E2A_BASELINE_INBOUND_THREE_READS_FINAL_V01_en.srt`: subtítulos en inglés (los mismos van quemados en el vídeo, blanco + palabra activa en dorado).
- `cover.jpg` (miniatura: lectura 3, el defensor del 5 cambia, el 5 libre, aro) y `cover-trial.jpg`.
- `social-package.md`: títulos YouTube, descripción, caption IG, hashtags, comentario fijado, título TikTok.
- `tactical-breakdown.md`: numeración, posiciones, las tres lecturas, reglas, validación.
- `qc-contact-sheet.png`: hoja de control del MP4 final.

## Guion final (Nathaniel, eleven_v4, 1 toma, 687 créditos; flow ElevenLabs NSvfuIhSXNsimqkTgwV4, nunca regenerar)
Think you've stopped this baseline inbound? Watch the third read. / Here's how it works. / First, the two cuts to the rim. If he's open, it's a quick pass and an easy layup. / Take that away, and the four and five set staggered screens. The one comes off for an open three. / But if the five's defender switches out to stop the shooter... the five dives straight to the rim. Nobody's left to stop him. / Three options. Same inbound. Which one is your defense giving up?
Único cambio respecto al brief: añadida la frase "Nobody's left to stop him." para que la causa del pase al 5 se diga en voz.

## Estructura (s)
0,0 hook (lectura 3 en marcha, congelado justo antes de que llegue el pase al 5: 3 WAYS TO SCORE / ONE INBOUND) · 3,6 formación (INBOUNDER, CUTTER) · 4,9 READ 1 BASKET CUT → LAYUP · 10,8 READ 2 STAGGERED SCREENS → OPEN THREE · 17,6 READ 3 DEFENSE SWITCHES (congelado 1,6 s, flecha roja, carril de pase) → BIG DIVES → OPEN FINISH · 25,2 recap 1-2-3 (CUT → LAYUP, STAGGER → THREE, SWITCH → BIG DIVE) · 27,6 diagrama ONE INBOUND / THREE READS + logo 2026.
Duración: 30,85 s (por debajo del minuto pedido; la voz natural ocupa 26,5 s y se añadieron pausas en las finalizaciones y en el cambio defensivo).

## Numeración (fija en todo el vídeo, como en la referencia)
3 saca de fondo (fuera del campo en todas las lecturas) · 2 primer cortador · 4 y 5 bloqueos escalonados (4 primero, 5 segundo) · 1 tirador · 5 continúa al aro tras el cambio. Defensa individual, X# defiende a O#.

## Control de calidad (hecho de verdad)
- Validador táctico `tools/bi3r_validate.py` (dumps del motor a 120 fps): PASS, 0 fallos, 3 avisos (aceleraciones 24,6–25,4 m/s² en contactos de bloqueo; límite 30). Saque dentro de 5 s (último pase 4,27 s), el sacador nunca entra, bloqueos legales y parados, prefijos compartidos entre lecturas ≤ 0,4 cm. Los gráficos (CAUGHT, OPEN, SWITCH…) solo aparecen mientras el validador dice que son ciertos.
- `qc-video.py` sobre el MP4: PASS (técnico + audio). 1 aviso "transient" a 14,6 s: revisado fotograma a fotograma, es el cambio de bloque de subtítulo, no hay salto de imagen.
- `qc-floor-flicker.py`: 923 fotogramas, 0 malos, 0 parpadeos. Suelo completo en todos los planos, sin suelo negro.
- Revisión visual: borrador completo a media resolución en hojas densas por lectura (hook, corte, bloqueos, tiro, cambio, continuación, finalizaciones, recap). Corregido tras el borrador: hook más cerca, aro visible en el triple, colas a cámara lenta sustituidas por congelados, diagrama más grande.
- Audio: voz Nathaniel + música cine-10 (E2A, ElevenLabs Music) + acentos propios E2A (impacto, whoosh, swish, tick, whip). Sin botes ni chirridos. Escucha en altavoz de móvil: NO realizada (solo medición).

## Límites conocidos
- La grabación de 10,5 s del brief no llegó; se usó la referencia del 4 dic (mismo tablero @playfiveout).
- Atribución al Real Madrid no verificada: no se nombra ningún club.
- Defecto ya conocido del renderizador: en primeros planos bajos el pantalón asoma por el bajo de la camiseta.
- Los jugadores en el plano general táctico se ven pequeños en móvil (el ancho de 9:16 obliga a alejar la cámara para ver a los diez).
- Ya está publicado en IG/TikTok el vídeo del 4 dic sobre la misma jugada.

## Proyecto editable
Repo e2a-tiktok-media, rama `claude/project-thread-bx228g`: `template/tactical/specs/_gen-bi3r.py`, `template/tactical/plays/bi3r-r*.json`, `tools/bi3r_validate.py`, `template/tactical/episodes/_gen-bi3r.py`, `template/tactical/episodes/bi3r/` (voz, mezcla, SRT, props, docs), `template/public/bi3r/`.
Render: `cd template && npx remotion render src/index.ts Tactical3DV2 out.mp4 --props=tactical/episodes/bi3r/props-master.json --gl=swangle --browser-executable=<headless shell> --concurrency=2`, luego audio `public/bi3r/mix.wav`.
