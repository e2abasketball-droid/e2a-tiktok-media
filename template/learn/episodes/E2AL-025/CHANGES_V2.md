# E2AL-025 V2 — corrections from the QA audit (owner brief 13 Dec 2026)

Same Nathaniel take and the same final mix as V1 (the V1 master's AAC track is stream-copied: audio bit-identical).
Audited master: V1 sha256 43dbad2a…. Base: claude/project-thread-mgxks2 ea4fd0a2 (= malgd2 d15e600 + the shared SYS pieces
of E2AL-017 V2: validate.py 3-sec + pass apex checks, playkit pass cap, caption_cover.py, caption bottom 112 / pos top,
bold sub-line, srt.py limits).

| Id | Finding | Fix |
|---|---|---|
| C-025-1 S-HIGHPASS | Long passes 5.33 m (06-flat, 12-m3-bad), 3.89 m (overcommit), 3.0–3.7 m elsewhere | flat-bad `arc 4.6 → 4.0` + O5 catches at y 8.4 (was 6.2) so the pass is 16.9 m: apex ≤ 4.0 m AND ball ≤ 14 m/s (with arc 3.8 the shorter flight made it 15.6 m/s); his drive to the empty rim at game speed (`layup v_gather=4.0`, gather 2.75 s after the catch). long `arc 4.6 → 3.8`; overcommit-bad `4.0 → 3.4`; back / middle / middle-bad lob flights capped by the shared SYS-2 cap (author arc ≤ 4.0 m full court). Rendered apex (learn/tools/pass_apex.mts, motion33 ballV33): V1 max 5.34 m → V2 max **3.39 m** (`learn/qc/E2AL-025-V2/`). The flat-line mistake still reads: X4/X5 react 0.35–0.4 s after the release, O5 is behind both. |
| C-025-2 SYS-11 | Captions cite other videos by code | 'THE 1-2-1-1 DIAMOND PRESS', 'THE 2-2-1 FULL-COURT PRESS'. No voice change. |
| C-025-3 S-READ (SYS-7) | short captions / panels | Same reading-time pass as 017 (words/3.3 + 0.6 s). Hook caption 'THE GOAL: CONTROL, NOT A STEAL' (was 10 tokens in 3.46 s); 'Who has the basket?' bullet shown on 'who' (0.6 s earlier) so it lasts 1.8 s before chapter 3. 0 short captions / panels left. |
| C-025-3 S-SRT (SYS-6) | SRT limits | shared srt.py + new orphan-tail rule (a 1–2 word cue that cannot last 1 s takes the last words of the previous cue of the same line; 017 SRT regenerates byte-identical). 99 cues, 0 violations. |
| C-025-3 S-CONTRAST / S-PANEL (SYS-5 / SYS-4) | sub-line contrast, legend vs caption | shared E2ALearn.tsx (sub 700, caption bottom 112). SYS-3: caption_cover found 0 captions over the ball / carrier. |
| C-025-3 V-OUTLET-OFFSCREEN | 02-second: inbounder + ball just off the left edge ~3.3 s | the anti-freeze drift of 02-second now pulls out (×1.06, like 02-first) instead of pushing in: O4 in frame for the whole shot (projection check). |
| SYS-1 (found by the new check) | e2al25-reverse: O5 4.4 s in the lane in the 3-2 fallback | O5 settles at the high post above the free-throw line (−0.6, 6.1) instead of (−0.6, 5.4). |

Shared fix: `validate.py` three-seconds check, full court: only the restricted area of the basket the offense attacks counts
(the inbounder behind the own baseline was a false positive in all 15 plays; art. 26 does not apply in the backcourt).

Validation: validate.py 150/150; validate_press122 103/115 (12 expected fails, all inside the 5 mistake plays, same as V1);
test-play 264/264; ballhandling 0; ballgrip 0; ball_contact 0 CONTACT / 0 INTERCEPT (10 NEAR = lobs over the trap);
spacing 1 accepted (forward: the stop being taught).

Render QC: freezedetect flagged 11-over (259.3–263.0 s, slow ball-over-half-court shot) → added to DRIFT (slow push-in);
only chunk 7650–8099 re-rendered. Final: 10,546 frames, audio = V1 AAC stream copy (sha of the audio stream identical),
−14.9 LUFS, LRA 3.4, peak −2.2 dBFS; 0 black, 0 silence; freezes only the comparison table card and the outro (as V1).
