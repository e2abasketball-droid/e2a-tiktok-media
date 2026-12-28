# E2AL-011 · rehacer con Graphics Engine V2.1/V3 — estado

Hilo: "Rehacer Learn 011: romper presión 2-2-1" (23 dic 2026). Rama: claude/project-thread-6uzjb8 (desde main).
Fuente de V4/V5: rama de medios claude/project-thread-mumuzd 351e529f, `template/learn/episodes/E2AL-011/`.
Aquí hay una copia de `e2al011.props.json` y `e2al011.meta.json` de esa rama (sin cambios).

## Qué se reutiliza (no cambia)
- Lección, tácticas y correcciones de V4/V5. 27 jugadas, 69 planos, 13 capítulos (meta), 369.837 s.
- Audio: pista del máster V5 (`/mnt/project-files/E2A_LEARN/E2AL-011_BREAKING_221_PRESS/V5/E2AL-011_breaking-221-press_master_V5.mp4`,
  48 kHz mono, −14.9 LUFS, TP −1.2). Extraer: `ffmpeg -i <V5.mp4> -vn -c:a pcm_s24le /tmp/e2al11/mix_v5.wav`. La voz NUNCA se regenera.
  V5 = vídeo de V4 copiado bit a bit + hueco de música en 0:05.48 rellenado.

## Motor
- Puente 16:9 del hilo Learn 001: `python3 tools/gev2/learn/bridge.py <props.json> --mix <mix.wav> --out <dir>`, rama 76rupw (base ea4muq 15b62b8c). Pendiente de commit.
- Pista completa: falta segunda canasta en y=26.425 (hoy solo 1.575: face.ts RIM, cam/stage HOOP, red en Arena) y quitar el clamp 0..14 de uBody (Court.tsx).
  Jugadores hasta y=28.8 (sacador). Lo hace el hilo 005 como opt-in; el puente lo absorbe. Avisado al hilo 001 (23 dic 23:58Z).
- V3 del motor: congelación prevista ~05:00Z del 24 dic; render largo sobre V3 si está y es mejor.

## Pendiente
1. Commit del puente + pista completa → prueba corta (00-intro, p1).
2. Render completo en la nube → QC (−14 LUFS ±1, subtítulos blancos, sin bote, outro de V4).
3. Máster a e2a-learn-masters rama claude/project-thread-6uzjb8 (sustituye V5 en el mismo PR) → PR para el dueño. Sin publicar.

## 24 dic ~00:50Z
- Puente 76rupw fusionado en esta rama (88d0fa46) + arreglo propio 461b9e40 (lienzo del suelo a pista completa). Bridge completo OK (27 jugadas).
- Hoja de toda la película (--step 30 --force; el lint de reels marca FAIL "replay" en planos de repetición/errores de Learn: es la convención de Learn, no un fallo) revisada: 69 planos OK.
- Render: /tmp/e011full/run.sh --force (≈1.6 s/fotograma, 11.094 fotogramas ≈ 5 h). Se espera a la V3 del motor (~05:00Z) para no renderizar dos veces.

## 24 dic ~08:35Z — ENTREGADO (sin publicar)
- Render completo sobre V3 (rama con puente cadee60c + V3 b1vo7c). Máster V6 en e2a-learn-masters PR #12 (sustituye V5), sha256 47155f9c…a1ef verificado con clon nuevo.
- Audio: pista AAC de V5 copiada (`ffmpeg -i video.mp4 -i V5.mp4 -map 0:v -map 1:a -c copy`).
- Unión 3789 con 48.7 dB PSNR (aviso del exportador por cortes de tramos; invisible).

## V7 (28 Dec 2026): owner corrections, DELIVERED, UNPUBLISHED
- Code and props at commit 78610f50 (plus STT clip 5d3df0bc). Bridge output /tmp/e011V7 (container only).
- Master: e2a-learn-masters PR #79 merged into claude/project-thread-gjv0re (V6 removed). sha256 04486047…1dee8a, 11,607 frames, 386.90 s, −14.9 LUFS, true peak −1.6 dBTP on the MP4.
- STT (Scribe, 247 cr) on lines 12, 21 and 59 and the last 10 s matches the script.
- QC in /mnt/project-files/E2A_LEARN/E2AL-011_BREAKING_221_PRESS/V7/QC_V7.md.
