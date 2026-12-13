# E2AL-040 V2 — corrections from the QA audit (owner prompts, 13 Dec 2026)

Same Nathaniel take and the same V1 mix (no new voice, 0 credits). Audited master: V1 sha256 22caade2…e9fb, 10,768 frames.
Base: claude/project-thread-mgxks2 @ ea4fd0a2 (d15e600 + the shared SYS fixes of E2AL-017 V2: playkit pass cap, validate.py
3-sec + apex, caption_cover, srt.py, E2ALearn caption bottom 112). The audit folder `/mnt/project-files/e2a-learn-qa/` was not
available: findings taken from the owner's prompt.

| Id | Finding | Fix |
|---|---|---|
| C-040-1 S-3SEC | O5 at the high post (0, 5.35): 12-g3 5.87 s, 05-weak 4.35 s, 08-hp 3.77 s | Flash ends at (0, 6.05) (SYS-1 high post) in `rotations`, `hp`, `hp(baseline)`=g3. `offswitch`/g2 O5 start (-2.6, 1.2) sat on the 2.60 zone line (validator 9.6 s / 7.4 s): moved to (-2.75, 1.2). validate.py 3-sec: 0 fails on 25 plays. |
| C-040-2 S-HIGHPASS | overhead passes 5.40 m (p_kick, p_swing, skips, lob) | playkit `pass_tmax()` cap (SYS-2, 3.4 m half court) through `pass_tri` → `Play.pass_`: catches up to 0.78 s earlier (skip), every apex ≤ cap (validate.py apex check PASS). Edit anchors absorb the new marks. |
| C-040-3 SYS-7 S-READ | short captions / panels | reading-time pass (words/3.3 + 0.6 s) in the generator; 3 captions shortened ("EVERYONE MOVES ON THE PASS", "BALL SCREEN BETWEEN THEM: CHASERS SWITCH", "CHASERS BOX OUT THEIR OWN MEN"); panel items "3 · Targets" on "then the targets" and "The other three don't" on "and the other". 0 short items left. |
| SYS-3 | caption over the action | `caption_cover.place_captions()`: 1 caption moved to the top (04:51, Mistake #7). It waits for the MISTAKE stamp to lift (new rule in the generator) and reads "NO SWITCH CALL". |
| SYS-6 | SRT | shared srt.py limits: 96 cues (orphan tails merged). |

Checks (25 plays): validate_tri 477/480 (3 = taught mistakes m-gamble / m-screen), test-play 436/436, ball_contact 0
CONTACT/INTERCEPT, ballgrip 0, ballhandling 0. Reports in `learn/qc/E2AL-040-V2/`.
Edit: duration 358.933 s and every cut identical to V1, so the V1 AAC track is muxed back by stream copy (bit-identical audio).
Render: `W=/tmp/e2al40v2/chunks CONC=4 bash learn/episodes/E2AL-040/_render.sh` (needs a silent `public/e2al040/mix.final.wav`
placeholder, gitignored), then concat + `-map 1:a -c copy` from the V1 master.
