"""E2A Learn -> vertical reels (V004 workstream 10).

Turns the 60 long E2A Learn masterclasses (16:9) into independent 25-45 s 9:16 reels: ONE tactical idea, strong hook,
the master's VALIDATED play reused with a mobile-first camera, continuous Nathaniel narration, word-timed captions,
max 2 tactical overlays, complete close. Nothing here publishes or schedules anything.

Modules
  masters    load master props (/tmp/learnreg/props_cur/NNN.json) -> chapters, shots, words, play events
  segments   self-contained concept segment detector + scoring + dedupe/selection
  hooks      rule/template hook proposals with variety + constraint checks
  script     reel script adaptation + length / tag / support checks (tools/narrator.py prompt rules)
  subtitles  caption blocks + SRT from narration words (TTS alignment or STT)
  vertical   9:16 Tactical3D episode props from a reel plan (mobile-first camera, reused overlays, end card)
  qc         loudness / silence / duration / no-bounce / caption timing checks + QC.md
CLI: python3 -m tools.learn_reels --help  (run from the repo root)
"""
