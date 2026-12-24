# E2AL-021 V2 — corrections from the QA audit (owner brief 13 Dec 2026)

Same Nathaniel take (no new voice, 0 credits): the V2 master reuses the V1 master's audio stream byte for byte
(V1 sha256 f5d75e22…, −14.4 LUFS, TP −1.8). Duration and every cut unchanged (335.981 s).
Built on claude/project-thread-mgxks2 (d15e600 + E2AL-017 V2 shared SYS rules, ea4fd0a2).

| Id | Finding | Fix |
|---|---|---|
| C-021-1 S-3SEC | O4 3.18 s in the lane, 08-switch 03:22.7 | `switch()`: bounce drop pass at `sd − 0.7` (was `sd − 0.3`): pass 0.4 s earlier, layup 0.4 s earlier. validate.py three-seconds O4 2.70 → 2.30 s; raw lane time to the layup release −0.40 s. Claim 'screener seals' still 0.99 m open. |
| C-021-2 S-HIGHPASS | Hammer pass apex (3.33 m flagged in 10-m3-bad) | V3.3 ignores `ev.arc` (pure ballistic, apex = 2.25 + g·T²/8). Hammer passes now declare arc 3.2 and the SYS-2 cap (playkit.pass_tmax) shortens any longer flight: base/deep/pnr/m-early/m-timing 0.95 → 0.88 s (3.36 → 3.20 m), m-nohelp (10-m3-bad) 1.20 → 0.88 s (4.02 → 3.20 m), m-force steal 1.00 → 0.88 s (3.48 → 3.20 m); m-short 0.85 s unchanged (3.14 m); m-telegraph steal arc 3.0 (0.80 → 0.78 s, 3.03 → 2.99 m). Author arcs 2.5–2.7 were never rendered; using them as the cap would need 0.6 s / 16+ m/s Hammer passes (fails the ball-speed check). The edit is anchored to play marks, so cuts follow the earlier catches. |
| C-021-3 V-OUTLET-OFFSCREEN | 05-screen / 06-fade: the baseline drive leaves frame right during 'THE KEY: TIMING' | 05-screen holds the baseline-half camera (CAM_LOW: drive + weak side) until the caption ends, then moves to the screen close-up; 06-fade uses CAM_LOW instead of CAM_WEAK. Stills checked: driver, helper, screener and fading shooter in one frame. |
| C-021-4 S-CONTRAST / S-PANEL / S-READ / S-SRT | P4 | Shared rules from the 017 branch (caption bottom 112 vs legend, bold 700 sub-line, srt.py limits, caption_cover SYS-3: 0 captions moved). SYS-7 reading-time pass added to the generator: 3 items held longer ('BETWEEN THE HELPER AND THE CORNER' 1.99 → 2.42 s, panels 'In the corner' and 'The Hammer pass'). SRT regenerated with srt.py. |
| A-DROPOUT | — | Deferred by the owner (remind later). |
| V-SILENCE | — | No action (owner 13 Dec). |

Checks on the V2 plays: validate.py 126/126 (incl. three seconds + pass apex), validate_man 156/156, ballhandling 0,
ball_contact 0 CONTACT/INTERCEPT (2 NEAR, overhead passes above the defenders), ballgrip 0, test-play 172/180 (same 8
intended fails as V1: missed-shot 2D speed samples and contested shots in the mistake clips), spacing 1 CROWD (intended,
Mistake #2, unchanged).
