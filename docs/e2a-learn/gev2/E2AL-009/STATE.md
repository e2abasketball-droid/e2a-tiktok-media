# E2AL-009 · remake con Graphics Engine (V2.1 / V3) — estado

Hilo «Rehacer Learn 009: ayudas y rotaciones» (23 dic 2026). Petición del dueño: rehacer Learn 1–30 con los gráficos nuevos, partiendo de la última versión.

## Base (verificado)
- Última versión = **V7** (21 dic): vídeo V6 copiado bit a bit + arreglo de audio (hueco de música 0:10.40). Máster en `e2a-learn-masters` `e2al-009/..._master_V7.mp4`, sha256 `116d1e30251881277efeeda0319391b93b3f62316e7bb85819be8f07c81acd6c` (= copia en la carpeta del proyecto `E2A_LEARN/E2AL-009_HELP_DEFENSE_ROTATIONS/V7/`).
- Código del vídeo = rama media `claude/project-thread-3kyk5w` 38a7a636 (esta rama parte de ahí). Props: `template/learn/episodes/E2AL-009/e2al009.props.json` (65 planos, 26 jugadas `e2al9-*`, 132 elementos de capa Learn, 11 capítulos). `noSubtitles: true` como en V6 (SRT aparte).
- Audio = pista AAC mono 48 kHz del máster V7, extraída a WAV sin tocar: `ffmpeg -i <V7.mp4> -vn -c:a pcm_s16le mix_V7.wav` (sha256 wav d63471da…). **Voz no se regenera** (toma Nathaniel V6 2,847 cr).
- Mapa de capítulos/planos y tipos de overlay: `MAPA.md`.

## Puente
- Hilo de Learn 001 construye `tools/gev2/learn/bridge.py <props.json> --mix <mix.wav> --out <dir>` en rama media `claude/project-thread-76rupw` (base ea4muq 15b62b8c). Lee el mismo props/jugadas/remap/cámaras. Doc: `/mnt/project-files/E2A_LEARN/BRIDGE_GEV2.md`. Pendiente de commit.

## Siguiente
1. Con el commit del puente: render de prueba corto (capítulos 4 y 8: stunt/low man y X-out) y comparar con V7.
2. Si V3 del motor está congelado (~05:00 UTC 24 dic) y es mejor, render completo con V3 (una sola vez), en la nube.
3. QC: −14 LUFS ±1, TP ≤ −1, sin bote, sin pantalla partida, ayudas según regla del dueño (low man, stunt+recover, X-out).
4. Máster nuevo → rama propia de `e2a-learn-masters` + PR (no borrar el V7). Nada publicado.

## Rama media de este hilo
`claude/e2al009-gev2-1766534000` (la rama asignada `claude/project-thread-kpaecj` contiene main y choca con 3kyk5w).

## V9 (28 Dec 2026) — DELIVERED, unpublished
- Owner 9-point brief 28 Dec 05:14Z. Branch claude/e2al009-v9-1766900000 (plays.py, _v9_audio.py, _gen V9 flag, props.v9, frozen e2al9-v8-pos1 / v8-base-rot).
- Render /home/user/e009v9 (bridge 2ff7309e, ~2 s/frame, ~10 h). Master audio re-encoded with `-aac_tns 0`: the default AAC encoder (TNS) made a +0.4 dBTP spike at 5:28 from a -3.2 dBTP wav.
- Master: e2a-learn-masters PR #78 merged (9689b9d6), e2al-009/..._master_V9.mp4, sha256 cc1021df…, 497.03 s, -14.8 LUFS, -2.8 dBTP. V8 removed (owner standing OK 28 Dec 08:49Z).
- STT (Scribe) of the new lines and the last 10 s: word for word.

## V10 (29 Dec 2026) — possession 3 low man (owner 29 Dec 19:36Z)
- pnr_tag(extra=True) only (e2al9-pos3): ball to the left wing -> X2 (far corner) becomes the low man; X1 (far 45) sinks; ball to the left corner -> X2 on the rim line (0.6, 2.25), X1 in help (1.35, 5.05), higher than the low man. 11-p3-slow: ring + pin NEW LOW MAN on X2, ring on X1 (env E2AL009_V10=1, props.v10).
- Render: ONLY 11-p3-game + 11-p3-slow as a piece (582 frames, film frames 13753-14334), new pos3 anim copied INTO the bundle (bundle/public/gev2/anim: the bundle keeps its own copy of the bodies). Middle GOP 13715-14334 re-encoded with the exporter's x264 settings, rest of V9 stream-copied (segment muxer at keyframes 13715/14335 + concat). Frames outside are bit-identical to V9.
- WARNING: a changed play changes every frame signature (plays are embedded in the edit): running the exporter on the full film directory deletes ALL frames (happened here; V9 frames lost, V9 MP4 kept).
