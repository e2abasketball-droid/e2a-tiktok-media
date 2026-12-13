# E2AL-036 V2 — corrections from the QA audit (owner brief 13 Dec 2026)

Audited master: V1 sha256 b20b8869… (10,765 frames). Base: media branch claude/project-thread-mgxks2 (= malgd2 d15e600 +
the shared SYS-1..7,10 work of the E2AL-017 V2 thread: validate.py 3-sec + pass apex checks, playkit pass cap,
caption_cover.py, caption bottom 112 / pos top, bold sub-line, srt.py limits). Same Nathaniel take, no new voice.

| Id | Finding | Fix |
|---|---|---|
| C-036-1 P1 S-3SEC | Bigs in the lane 3.7–6.4 s (entry set O4/O5 0.05–0.25 m inside, standing still; 01-lines O4 y 5.40) | `learn/lib/hctrap.py` (only 036 uses it): HC_SET / HC_ENTRY bigs at x = ±2.75 (= playkit L/R_BLOCK), SPOTS_HC FT (0, 6.05), R_ELBOW (2.75, 6.0). plays.py: O131 O4 (-0.9, 6.05), c1-corner O4 (-0.6, 6.05) / O5 -2.75, c1-half O4 adjust (2.8, 4.8). Side effects fixed: m1-corner trapper X5 arrive 1.3 → 1.45 s (legal-and-closed), m5-outlet O4 flash waypoint (2.25, 7.2) (accel 22.3 → < 22). 3-second check: 0 fails in 26 plays, max 2.40 s (counted conservatively from t = 0, also in the backcourt). |
| C-036-2 P2 S-HIGHPASS | c6-cross lob 4.17 m (06-cross, 09-m6-bad) | Shared playkit pass cap (017 branch): rendered apex 2.72 m (`learn/tools/pass_apex.mts`, from the 001 V4 branch). All 29 passes ≤ 3.4 m. c6-cross / c8-reverse / g3-corner durations change slightly; the edit is anchored to marks. |
| C-036-3 P3 S-XREF | E2AL-035 cited by number (chapter 8 sub, caption sub, legend, voice) | Chapter sub "The 1-3-1 Half-Court Trap, from the offense"; caption sub "The 1-3-1 Half-Court Trap"; legend without "(E2AL-035)". Voice: `_voice.py` REMOVE = line 36 words 0–3 ("In E2A Learn thirty-five,") cut at the quietest 20 ms of the measured silences (take 210.197–212.681 s, 2.484 s); +0.35 s pause after line 35; fitted word "The" capitalised; curve.json line 36 text updated. New mix 356.715 s, −14.9 LUFS, TP −1.5. |
| C-036-4 P4 | S-CONTRAST, S-READ, V-LABEL-COVER 02-creep 01:04.9 | SYS-5 via the shared caption style. SYS-7 reading-time pass in the generator + 6 ch9 captions shortened, ch9 captions 0.1–0.2 s earlier. SYS-3 caption_cover in the generator (ch10 possession 3 caption shortened + starts after the trap). 02-creep: root cause `W(9, 'His')` matched "his" (case-insensitive), so PUSHES TO THE SIDELINE overlapped LEAVES HIS MAN and CREEPS TO THE BALL never showed; same bug fixed in W(6,'The'), W(9,'You'), W(23,'The'), W(29,'The'). |

Validators (26 plays): validate.py 260/260, validate_hct 0 fail, validate_trap131 10/10, test-play 337/337,
ball_contact 0 CONTACT/INTERCEPT, ballhandling 0, ballgrip 0, pass_apex max 2.72 m.
