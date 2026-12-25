# E2AL-047 V2 — corrections from the QA audit (owner brief 13 Dec 2026)

Same Nathaniel take (no new voice): duration (410.672 s) and every cut identical to V1, so the final master stream-copies
the V1 AAC track (bit-identical audio). Audited master: V1 sha256 15194220…4300e. Branch from mgxks2 ea4fd0a2 (E2AL-017 V2
shared SYS pieces: playkit pass cap, validate.py 3-sec + apex, caption_cover, srt.py, E2ALearn caption bottom 112 / bold sub-line).

| Id | Finding | Fix |
|---|---|---|
| C-047-1 | S-3SEC: O2 3.04 s in 06-sdrive (03:08.1) | It was the drive, but V1's route stopped at (0.45, 5.2) INSIDE the lane and the layup approach restarted from rest (O2 crawled 0.2 m/0.5 s in the paint). Now the route stops just above the lane at (0.4, 6.3) and the drive goes straight to the rim with running speed (`layup(v_gather=4.0)`): zone entry → layup 3.13 s → 1.78 s. Layup 0.55 s earlier in play time (the edit remaps it; 06-sdrive plays a bit slower). |
| SYS-1 (new check) | e2al47-iverson: O4 4.76 s at the right elbow (1.9, 5.85) = inside the restricted area (validate.py tolerance) | Elbow screener at (1.95, 6.15), just above the lane: 0 s. |
| C-047-2 | A-DROPOUT "handoff." in the intro | DEFERRED by the owner (no change). |
| C-047-3 | 3.30 m pass | SYS-2 pass cap (playkit.pass_tmax) regenerates e2al47-kick (O2→O3 overhead caught 0.38 s earlier). Captions / unspoken items: SYS-7 below. |

Checks (26 plays): validate.py 280/280 (3-sec max 2.30 s mpredet), validate_dho 465/465, test-play on the 3 changed plays all
pass, ball_contact 0 CONTACT (5 NEAR, same as V1), ballgrip / ballhandling / spacing identical to V1 (spacing CLOSE O2-O5 =
giver/receiver of the DHO, accepted in V1).

## Systemic rules
| SYS | Result for 047 |
|---|---|
| SYS-1 three seconds | 0 fails (2 fixed above) |
| SYS-2 pass apex | kick regenerated; 0 passes above the cap |
| SYS-3 caption covers action | caption_cover in the generator: 0 captions cover the ball / carrier (none moved to the top) |
| SYS-4/5 | shared E2ALearn.tsx (caption bottom 112, sub-line 700 22px) |
| SYS-6 SRT | srt.py: 93 cues, 2 cues lengthened to 1.0 s |
| SYS-7 reading time | generator block (as 017); 2 captions shortened ("CLOSE ENOUGH TO TAKE IT · NEVER ON TOP", "BOTH HANDS ON IT · THEN LET GO"); intro bullet "How to keep it legal" → "How to stay legal" shown at "and" so it can be read before chapter 1 |
