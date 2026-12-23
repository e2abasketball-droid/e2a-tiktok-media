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
