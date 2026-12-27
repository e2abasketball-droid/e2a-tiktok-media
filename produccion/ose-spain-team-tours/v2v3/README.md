# Proyecto editable V002 / V003 (E2A × OSE Spain Team Tours)

Medios de origen (NO están en el repo, que es público): tomas de voz y clips privados del proyecto. Las salidas se entregan en la carpeta privada del proyecto.

1. Voces: `scripts/vchain.py` + `scripts/vrun.py` → `voice/rest/*.wav` (informe en `audio/voces_restauradas/restoration_report.json`).
2. Música: `scripts/music_edit.py` → `music_edit.wav` + `music_markers.json` (inicio en 3,442 s del archivo; empalme 38,36 → 45,27 s en el 34,918 del reel; fundido de 0,6 s).
3. Etalonaje: `edit/grade2.py edit/gradeplan.json` → LUTs en `grade/` (las `_lift` levantan solo la cara de los fundadores).
4. Montaje: `edit/tl2.py` (V002) / `edit/tl3.py` (V003, rampas + match cut) → `edit/build2.py` / `edit/build3.py` (segmentos + concatenación; lip sync = desfase 0).
5. V003, textos integrados: `v3/run_fx.py v3/fx_cfg.json` (seguimiento con `v3/v3fx.py`, homografía del suelo con `v3/floorfit.py`) → `fx_<plano>.mp4`, que `build3.py` usa automáticamente.
6. Subtítulos y títulos: `edit/cues2.py` (V002) / `edit/cues3.py` (V003) → `cues_*.json`; render con Remotion (`remotion/src/v2/`, composición `V2`):
   `npx remotion render src/index.ts V2 out.mp4 --props='{"cuesFile":"v2/cues_V3.json","pic":"v2/pic_V3.mp4"}' --gl=swangle --muted`
7. Mezcla: `edit/mix2.py <carpeta>` (bus de voz congelado, automatización manual de la música, recorte de medios bajo la voz, SFX de la librería E2A, limitador true peak −1,3 dBTP, −14 LUFS).
8. Máster: H.264 crf 17, BT.709, AAC 320 kb/s 48 kHz, 38,0 s.
