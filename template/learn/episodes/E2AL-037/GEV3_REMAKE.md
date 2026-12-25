# E2AL-037 V3 remake on Graphics Engine V3 (25 Dec 2026)

Base: 76rupw 2323892a (Learn bridge) + V2 episode (coajw3) + LearnLayer long-name hunk (bf55d722) + floorText plate (aa90ccef).
Props post-passes (no plays.py regen): O3 corner 6.65 -> 6.95; layup catches moved onto the first plant (anticip/help/horns/pnr);
power dribble after the post catch (switch/game3); 08-1a pin X2 dy -95; floor words GAP at (3.0,7.0), HIPS THROUGH at (1.3,7.0).
Voice: line 5 spliced from the same take (voice.wav is gitignored): orig 40.335-41.18 <- take 165.152-166.17 ("along the baseline,"),
4 ms fades, 0.173 s removed from the silence at 42.95; fit.words/curve/script updated; then voice-dynamics + limiter as _audio.sh (no music regen).
Render: bridge.py e2al037.props.json --out /tmp/e37 --mix public/e2al037/mix.final.wav; /tmp/e37/run.sh (418 min); final mux by hand with the
_final.sh audio chain. Master sha256 15bbfecc…15e0b0, masters PR #39.
