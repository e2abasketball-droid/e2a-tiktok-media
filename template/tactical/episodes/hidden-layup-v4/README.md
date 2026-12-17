# The Hidden Layup V4: two reads (BLOB box, screen the screener)

Owner brief 2026-11-29 11:37 UTC. NOT published. V3 untouched.

* Read 1 play: `tactical/plays/hidden-layup-v3.json`; read 2 play: `tactical/plays/hidden-layup-v4-b.json`
  (`tactical/specs/_gen-hidden-layup-v4.py`, branch of the V3 play from owner 3.05 s).
* Edit: `tactical/episodes/_gen-hidden-layup-v4.py`; voice fit `_voice-hidden-layup-v4.py`; `script.json`.
* Validation: `validation/` (both reads, qc-video, flicker, motion). Docs: `docs/01..03`.

Rebuild (from template/): run the two spec generators, dump frames with `scripts/dump-play-frames.mts`, validate with
`../tools/hidden_layup_validate.py` (read 2 uses `tactical/hidden-layup/e2a_hidden_layup_v4_b.json`), then the voice
script, `../tools/narrator.py process ...`, `_gen-hidden-layup-v4.py --out props.json`, render Tactical3DV2 muted and mux
`public/hidden-layup-v4/mix.wav`. Render one Remotion job at a time.
