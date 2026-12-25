# E2AL-047 V3 = V2 redrawn on Graphics Engine V3 (Learn bridge) — 25 Dec 2026

Owner 25 Dec 00:48Z: remake Learn 031-060 with the new graphics, fixing errors. Base = V2 (media 36h4ju 4f36a628).

- Voice/mix: same Nathaniel take. mix.final.wav rebuilt from tracked voice.wav + music.mp3 with the V2 chain (voice-dynamics report
  identical to V2's voice-dynamics.json), -14.4 LUFS before AAC. Master audio = _final.sh AAC chain (lowpass, +0.8 dB, 4x limiter).
- Fix 1 (tactical): corner spacers stood with their toes on the corner 3-pt line (sx +-6.75 / 6.7; line at 6.6). OFF0 corners in
  learn/lib/dho.py and plays.py combo_pin O4 / combo_iverson O1 -> +-6.95. Regenerated with V2 plays.py (36h4ju): only O3/O4/O1
  tracks change; validate 280/280, validate_dho 465/465, test-play 429/429. Props regenerated with _gen-e2al047.py: shots and
  learn identical to V2, only plays differ.
- Fix 2 (bridge): 64 shot.screen 'screen' marks were skipped -> cherry-picked 3f500601 (060). Lint FAIL "learnPins never appears"
  (pin window starts at the end of shot 66) -> cherry-picked c6e27125 (056).
- Render: python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-047/e2al047.props.json --out /tmp/e047b
  --mix template/public/e2al047/mix.final.wav ; /tmp/e047b/run.sh --frames /tmp/e047b/frames
- Known, not changed: intro "handoff." ends into digital silence (A-DROPOUT, deferred by the owner on 13 Dec; music covers it).
