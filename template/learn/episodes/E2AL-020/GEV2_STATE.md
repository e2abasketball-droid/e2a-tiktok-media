# E2AL-020 · rehecho con Graphics Engine V2.1 (estado de trabajo)

Pedido del propietario (23 dic 2026 23:38Z): rehacer E2A LEARN 1–30 con los gráficos nuevos, desde su última versión.
Lectura aplicada: misma lección, misma toma de voz, misma táctica y correcciones; solo cambia la imagen. No se regenera voz.

## Base
- Última versión: V4 (= imagen V3 + relleno de música en 0:07.28). Máster en e2a-learn-masters `e2al-020/…_master_V4.mp4` y en la carpeta del proyecto `E2A_LEARN/E2AL-020_ATTACKING_CLOSEOUTS/V4/`.
- Código de V3: esta rama parte de `claude/project-thread-3q1iiv` d0fcf97. Props del episodio: `e2al020.props.json` (31 planos, 12 jugadas e2al20-*, 9955 fotogramas a 30 fps, 331.83 s).
- Audio: el del máster V4 sin tocar. Plan: render solo de imagen y `ffmpeg -c:a copy` del AAC del V4 (bit a bit). WAV de referencia para el puente: `mix.v4.wav` sha256 592408fc… (-14.4 LUFS, TP -1.9).

## Puente y motor
- Puente final del hilo 001: rama `claude/project-thread-76rupw` (cadee60c+, motor V3 congelado b1vo7c e1632b5a). Esta rama = ese puente + los archivos del episodio (merge fbb30513).
- Aportes del 020 al puente (ya dentro): ov3 shotWindow, ov3 closeout con id/t0/t1/late/label (metros del track), pins.

## Render (24 dic)
- `python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-020/e2al020.props.json --out /tmp/e2al20g/v3 --mix /tmp/e2al20g/mix.v4.wav` (cuerpos ~4 min) y `/tmp/e2al20g/v3/run.sh` (≈30 fotogramas/min en 4 núcleos, reanudable: los fotogramas quedan en video.mp4.frames).
- Cuerpos V3: 7 jugadas con 0 errores de balón; ex2/ex3/m-noextra/ex5/fake con 1–4 (el motor re-cronometra tiros/bandejas físicamente imposibles); 0–5 fotogramas de cuerpos solapados por jugada.
- Colores de la serie (decisión del puente): ataque blanco con oro, defensa azul marino.

## Pendiente
1. Terminar render, mux con `-c:a copy` del AAC del V4, QC (9955 fotogramas, −14.4 LUFS, sincronía), hoja V4 vs V5.
2. Máster V5 en rama propia de e2a-learn-masters + PR. No sustituir ni borrar el V4. No publicar.

## Entrega (24 dic ~07:50Z)
- Máster V5: 9.955 fr, 331,83 s, audio V4 bit a bit, −14,4 LUFS, TP −1,9, flash PASS.
- sha256 2e2d61442776c301538394d66bd35e144045e4b8bb30984c1003243b1c30daff (verificado tras descargar de GitHub).
- e2a-learn-masters rama claude/project-thread-gyww65, PR #9 → claude/project-thread-gjv0re. La V4 se queda hasta que el dueño apruebe. No publicado.
