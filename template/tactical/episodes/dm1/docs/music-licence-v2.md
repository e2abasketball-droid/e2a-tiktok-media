# Music source and licence — Defensive Masterclass Part 1 V2 (score redesign, 2026-12-02)

- Track: original E2A score, synthesised from scratch with numpy by `tools/audio/dm_masterclass_score.py` (E2A
  repository; instruments shared with `darktech_states.py` / `darkshuffle_states.py`). Deterministic (fixed seed):
  `python3 tools/audio/dm_masterclass_score.py --plan template/tactical/episodes/dm1/music-plan-v2.json --out music-v2.wav`.
  No samples, no third-party recordings, no AI music service, no stock library, no credits spent.
- Identity: 136 BPM, D Phrygian (D–Eb–Bb–C), one reese bass voice, one 6-note motif (D Eb D C Bb C).
- Structure (`music-plan-v2.json`, every section restarts the 16th grid on its narration cue):
  | time (s) | section | what happens |
  |---|---|---|
  | 0–4.75 | hook | aggressive dark UK garage / breakbeat from frame 0: 2-step kick, tight clap, ghost snares, swung hats, wobbling reese, motif lead |
  | 4.75–5.03 | transition | kick and clap drop out; pad + filtered hat texture continue into "Number one" (no whoosh, no impact) |
  | 5.03–42.74 | calm | deep / minimal garage: soft round kick always inside hats + rim, deep sub, warm pad, sparse delayed plucks; density rises fix by fix |
  | 42.74–48.64 | halftime | restrained half-time under the Fix 4 slow motion: no kick, sub drone, soft clap on 3 |
  | 48.64–72.90 | calm | Fix 4 right / Fix 5 / closing 1v1, slightly denser |
  | 72.90–75.42 | tension | "But can you actually take the ball?": the opening motif returns, filter opening, dark reese, no kick |
  | 75.42–78.80 | outro | "Follow E2A for Part Two": full kit back exactly on the word, motif on top, controlled (no drop, no riser), final chord + 0.6 s tail |
- Mix: `scripts/voice-dynamics.py --preserve --mix-lufs -14 --music-gain -3` with the ORIGINAL Nathaniel take
  (`public/dm1/voice.wav`, not regenerated, not stretched, not pitch-shifted) → `public/dm1/mix-v2.wav`:
  −14.6 LUFS integrated, −1.5 dBTP, LRA 4.4 LU. Music alone: hook −24.3 LUFS, calm −31.1, half-time −30.0, tension −29.4, outro −25.9 (contrast kept, no overcompression).
- Owner rules: no ball-bounce sound (no isolated kick anywhere), no crowd, no arbitrary whooshes or impacts. Voice + music only.
- Licence: original work created for E2A; owned by E2A; commercial use on all platforms OK.
