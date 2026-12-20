# E2AL-017 V3 — option added: wing-corner exchange with an indirect screen (owner brief 20 Dec 2026)

Owner (thread "Ampliar bloqueo indirecto del Learn 017"): at 3:32 (chapter 7, ball-side wing into the helper's blind
spot) KEEP the original explanation and ADD an extra offensive option: the wing starts down, the corner comes up and sets
an indirect screen, the wing runs off it to the corner, the screener opens to the wing; they exchange spots, corner and
wing stay filled. Explain: harder to follow, separation, spacing kept, new receiving options. Option, not a rule.

## What changed
- Everything of V2 is unchanged (same V1 take, same plays, same shots). The new section sits between the end of chapter 7
  ("...every reaction depends on the defense.") and chapter 8; chapters 8-12 are shifted by +49.08 s. Duration 414.08 -> 463.16 s.
- Play `e2al17-exch` (plays.py `exchange()`, screenkit.OSPlay): legal stationary screen O4 on X2 (t_set 1.44, contact 3.10,
  closest 0.69 m), O2 passes the screener's outside shoulder (closest O2-O4 1.26 m, never touching), X2 a physical body
  (route around the screener, slowed by the screen, never through it), O4 opens to the wing after the screen, O1 drives the
  right gap, kick-out to the corner: separation 2.6 m at the catch, 1.8+ m at the release. Final spots O2 right corner
  (6.75, 1.35), O4 right wing (4.95, 6.75). Checks: validate_man 15/15, test-play 18/18, ballhandling 0, spacing 0,
  ball contact 0, ballgrip 0. The other 13 plays are byte-identical.
- Voice: ONE new Nathaniel take for the insert only (eleven_v4, 1 generation, no voice settings; flow gjlBeuOz0zqhbfR5iGVw,
  node e5dap55RGLKnbMKcWKAw, generation kpfPDiLKwqdT3zvegu6E, 363 cr, 38.5 s) = public/e2al017/take-v3-insert.mp3,
  script-v3-insert.json (lines 100-106), words e2al017-v3-insert.words.json. Never regenerate. _voice.py inserts it unchanged
  in the pause after line 30 (cuts only inside measured silences, same rule as V1).
- Edit (_gen): shots 07x-option, 07x-screen, 07x-swap, 07x-spots, 07x-replay (slow motion), 07x-targets, 07x-sum; badge
  OPTION · NOT A RULE, screen indicator, routes, CAUGHT ON THE SCREEN pin, live separation, passing lanes to both targets,
  summary panel "Ball-side wing: two options".
- Audio: _audio.sh re-run (curve.json gets the 7 insert lines), mix -14.9 LUFS like V2.
