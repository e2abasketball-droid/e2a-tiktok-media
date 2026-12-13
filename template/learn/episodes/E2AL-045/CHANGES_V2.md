# E2AL-045 V2 — corrections from the QA audit (owner prompts 13 Dec 2026)

Same Nathaniel take and the same final mix as V1 (the V1 master's AAC track is stream-copied: audio bit-identical).
Audited master: V1 sha256 e0debd94…, 10,722 frames. Base: claude/project-thread-mgxks2 ea4fd0a2 (= malgd2 d15e600 + the
shared SYS pieces of E2AL-017 V2) + validate.py / srt.py / pass_apex.mts from E2AL-025 V2 (wh260s).

| Id | Finding | Fix |
|---|---|---|
| C-045-1 | 3 s in 09-m4-bad | Annulled by the audit (false positive). No action. |
| C-045-2 S-HIGHPASS | Long passes 7.14 m (m_early), 5.60 m (m_safety / 07-high) | longpick `steal arc 4.4 → 3.6`; m_safety `lob arc 4.4 → 4.0` (3.6 made the 16 m pass 15.3 m/s > 14); m_early `lob arc 4.2 → 4.0` and O5 now catches at (−2.2, 9.8) instead of (−2.6, 5.0) (with the capped flight the old 21 m pass was 20 m/s), X5 still behind the play (back to (0.5, 14.2), turns 0.75 s after the release) so "the safety is not home" holds (open ≥ 2.5 m). Rendered apex (learn/tools/pass_apex.mts, motion33 ballV33): V1 max 7.14 m → V2 max **3.38 m** (`learn/qc/E2AL-045-V2/`). The long pass still goes over the press. |
| C-045-3 SYS-11 | Captions cite other videos by code | sub-lines 'The 1-3-1 Zone Defense' (×2) and 'The 1-3-1 Half-Court Trap'. |
| C-045-4 SYS-10 | 'CENTRE' on screen | 'CENTER' in every caption / pin / floor text; SRT spelled 'center' (the voice is unchanged). |
| C-045-5 A-DROPOUT | "Then" in the intro | Deferred by the owner. |
| C-045-6 SYS-9 | Inbound just off the left edge (00-press, 07-last, 10-live1) | new `C_PRESS_IN` camera (same rig, y up to 30.0) holds the inbound in all three shots before moving on. |
| C-045-6 SYS-7 | Unnarrated caption in 10-replay2 + short captions | Same reading-time pass as 017/025 (words / 3.3 + 0.6 s). 14 captions shortened (e.g. '8-SECOND VIOLATION' without the second line, 'NOT THE ZONE' / 'NOT THE TRAP' + the video titles). 0 short captions left. SYS-3 caption_cover moved 2 captions to the top. |

Validation: validate.py 137/137; validate_press131 84/91 (7 expected fails inside the mistake plays, 0 real, same as V1);
test-play 263/263; ballhandling 0; ballgrip 0; ball_contact 0 CONTACT / 0 INTERCEPT (6 NEAR = lobs over the trap);
spacing 1 (m_recover O1-O5, already in V1). Duration and cuts identical to V1 (357.454 s).
