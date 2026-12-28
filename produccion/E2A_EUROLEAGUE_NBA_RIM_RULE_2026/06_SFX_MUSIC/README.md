# Sound
- Voice: Nathaniel (9rR45HW0vcBmpCbkc4m9, eleven_v4), ONE take, 521 credits, flow k2fcnh9sxgha68YSl83y,
  generation b12XviKmrCV1PtY4tuVm. Raw take: template/public/rimrule/take-raw.mp3 (copy in the project folder
  tactical-studio/E2A_EUROLEAGUE_NBA_RIM_RULE_2026/05_AUDIO/). Never regenerate: re-edits reuse it.
  Pauses widened only inside the take's own silences (tactical/episodes/rimrule/_voice-rimrule.py).
- SFX: ORIGINAL, synthesised in-repo (tactical/episodes/rimrule/_sfx-rimrule.py → public/sfx/rimrule/): hook_hit,
  rim_ting (rim contact), tick, whoosh, rewind, touch (fingertip tap), confirm (legal chime), shimmer (cylinder),
  alarm_low, neg_hit (interference), transition, split_hit. No dribble/floor-bounce sounds.
- Music: E2A cinematic library cine-10 (hybrid, 126 bpm), offset 12.41 s, ducked -4 dB under the voice, subtle
  (same library and licence status as the tracks already used in published E2A reels).
- Mix: tactical/episodes/rimrule/_audio-rimrule.sh → voice-dynamics --preserve --mix-lufs -14 → -2 dBFS guard.
  Measured on the mix: -14.7 LUFS integrated, true peak -1.8 dBTP (target -14 ±1 LU, TP ≤ -1).
