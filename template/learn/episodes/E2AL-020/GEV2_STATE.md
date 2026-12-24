# E2AL-020 · rehecho con Graphics Engine V2.1 (estado de trabajo)

Pedido del propietario (23 dic 2026 23:38Z): rehacer E2A LEARN 1–30 con los gráficos nuevos, desde su última versión.
Lectura aplicada: misma lección, misma toma de voz, misma táctica y correcciones; solo cambia la imagen. No se regenera voz.

## Base
- Última versión: V4 (= imagen V3 + relleno de música en 0:07.28). Máster en e2a-learn-masters `e2al-020/…_master_V4.mp4` y en la carpeta del proyecto `E2A_LEARN/E2AL-020_ATTACKING_CLOSEOUTS/V4/`.
- Código de V3: esta rama parte de `claude/project-thread-3q1iiv` d0fcf97. Props del episodio: `e2al020.props.json` (31 planos, 12 jugadas e2al20-*, 9955 fotogramas a 30 fps, 331.83 s).
- Audio: el del máster V4 sin tocar. Plan: render solo de imagen y `ffmpeg -c:a copy` del AAC del V4 (bit a bit). WAV de referencia para el puente: `mix.v4.wav` sha256 592408fc… (-14.4 LUFS, TP -1.9).

## Puente
- Hilo de Learn 001: `tools/gev2/learn/bridge.py <props.json> --mix <mix.wav> --out <dir>`, rama `claude/project-thread-76rupw` (base ea4muq 15b62b8). Lee el mismo props (jugadas, remap, cámaras, ov3, learn[]). Esperando el commit que funcione.

## Pendiente
1. Prueba corta con el puente (un capítulo) y QC visual.
2. Render completo en la nube (en V3 del motor si se congela y es mejor).
3. Mux con el audio del V4, QC (loudness, duración 9955 fotogramas, sincronía), máster V5 a rama propia de e2a-learn-masters + PR. No sustituir ni borrar el V4. No publicar.
