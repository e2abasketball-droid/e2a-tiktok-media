# E2AL-023 V2: corrections from the QA audit (owner brief 13 Dec 2026)

Same Nathaniel take and the same final mix as V1 (the V1 master's AAC track is copied into V2, not re-encoded). Audited master: V1 sha256 715a2154…
Base: claude/project-thread-mgxks2 (E2AL-017 V2: shared SYS-1..7,10 pieces on top of malgd2 d15e600).

| Id | Finding | Fix |
|---|---|---|
| C-023-1 S-3SEC | hipost O5 5.28 s, screen O5 3.82 s (validator on V1 plays); m-purpose O3 4.04 s | hipost: flash up the lane line to (0.2, 6.05) (on the FT line), glow moved there. screen: spot (1.9, 1.32) → (2.75, 1.3), outside the lane line, still on O4's baseline path. m-purpose: the purposeless cut ends at (2.75, 2.95), next to the post outside the lane (the mistake is the crowd, not 3 s). SET122 O5 (3.05, 1.95) was already outside: matchup.py unchanged. Validator 3-sec check: 0 fails in 15 plays. |
| C-023-2 S-HIGHPASS | overload skip apex 3.26 m | Shared pass cap (playkit pass_tmax): skip flight 1.15 → 0.88 s (apex ≤ 3.2 m). Also caps hipost O3→O5 and id-zone entry. Release times unchanged; the shot / reads after the catch keep their V1 times (anchored on release + V1 flight). |
| C-023-3 SYS-10 | 'metres' | On screen 'KEEP 4–5 METERS APART', '4–5 meters apart'; SRT 'meters' (voice not regenerated). |
| C-023-4 S-READ | 7 captions + 1 panel too short (V1 props) | SYS-7 hold in the generator + 4 shorter texts ('OPEN GAPS ON THE WINGS', 'ZONE: GUARDS SPACE', 'he follows', 'ALWAYS FOLLOWS'), 'One on the block' 0.1 s earlier: 0 short captions/panels. No 'FIX:' cards exist in 023; the CORRECT EXECUTION captions are 3.1–5.0 s. |
| C-023-4 S-CONTRAST / S-PANEL / S-SRT | | Shared E2ALearn.tsx (sub-line 700, caption bottom 112), SYS-3 caption_cover (9 captions moved to the top), srt.py limits (94 cues). |
| V-OUTLET-OFFSCREEN | O1 cut at the bottom in 07-screen | 07-screen uses CAM_BASE_OUT (baseline region extended to y 9.4): O1 in frame. |
| V-SILENCE | | No action (owner 13 Dec). |

Basketball checks (V2 plays): validate.py 155/155 (incl. 3-sec and pass apex), validate_man 172/172, matchup_audit 69/69 (2 taught),
test-play all pass except e2al23-m-static O2 'open' 1.05 m (unchanged mistake play, contested by design), ball_contact 0 CONTACT/INTERCEPT,
ballgrip 0, ballhandling 0. Duration unchanged 359.533 s; chapter cuts identical to V1.
