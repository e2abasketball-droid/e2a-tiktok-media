# E2AL-049 V2 — corrections from the QA audit (prompts C-049-1..5, 13 Dec 2026)

Same Nathaniel take (never regenerated, 0 credits). Audited master: V1 sha256 5d8383c4…99e2b3, 10,790 frames.
Base: claude/project-thread-mgxks2 ea4fd0a2 (shared SYS pieces of E2AL-017 V2: playkit pass cap, validate.py 3-sec + apex,
caption_cover.py, caption bottom 112 / pos top, srt.py limits) + validate.py / srt.py of E2AL-025 V2 (3-sec full court counts
only the attacked basket; SRT orphan-tail merge) + learn/tools/pass_apex.mts (E2AL-001 V4).

| Id | Finding | Fix |
|---|---|---|
| C-049-1 S-HIGHPASS (P2) | m-long steal 4.02 m, c6-diag lob 4.02 m | Plays regenerated under the shared SYS-2 cap (every lob / chest flight capped). m-long `arc 3.6 → 3.85` (the audit's 3.2 made, with the capped flight, a 16.9 m/s ball and failed test-play; 3.85 = 14 m/s, X5 still reads it), c6-diag `arc 3.1 → 3.5` (3.1 gave 14.5 m/s). The capped chest passes of c8 (forward) and `finish_3v2` (three_two) are released 0.22 / 0.06 s later so the catches keep the V1 times (lane open, 2 v 1 claim). Rendered apex (pass_apex.mts): V1 max **4.02 m** (2 above 4 m) → V2 max **3.20 m** (0). |
| C-049-2 V-OUTLET-OFFSCREEN (P3) | 04-where / 04-behind / 04-scan: trapped ball handler off the left edge while the pins show NO PASSING LANE | New camera `C_SEAMW = fc_cam((-6.0, 7.6, 12.0, 26.0), pitch 50)` on the three shots (+ the start of 04-face): ball handler (x −4.6, y 24.4), both trappers, the closed lane and the seam receiver in frame together (SYS-9, stills checked). |
| C-049-3 S-XREF (P3) | Titles and voice cite E2AL-045 by number | Pin 'THE 1-3-1 THREE-QUARTER PRESS'; chapter 1 sub 'The offense view of the 1-3-1 three-quarter press'; caption 'THE 1-3-1 THREE-QUARTER COURT PRESS'. Voice: `_v2_voice_cut.py` silences "In E2A Learn forty-five," (17.12–19.26 s) in the fitted voice and drops those words (SRT); the line now reads "We built this press. Now we break it." Timing unchanged (gap 2.2 s < 2.9 s), so cuts and music are V1's. |
| C-049-4 US spelling (P4) | CENTRE, offence | 'CENTER' (caption, chapter 5 title), 'offense'; SRT word 'centre' → 'center'. |
| C-049-5 A-DROPOUT | — | Deferred by the owner. |
| SYS-7 (generator pass, as 017) | 4 captions shorter than words/3.3 + 0.6 s | 'ONE FRONT, THREE ACROSS, ONE DEEP'; rules captions '8 SECONDS TO THE FRONTCOURT', 'THE CENTER LINE IS BACKCOURT', 'FRONTCOURT = BOTH FEET AND THE BALL' (FIBA Art. 28 sub kept once). 0 short captions left. |
| SYS-3 | caption over the ball | caption_cover: 1 caption moved to the top (164.98 s); 0 cover the action. |

Audio: the V1 master's audio is kept; only 17.06–19.30 s is replaced by the rebuilt mix of that window (same take, same
music, voice silenced). The rebuilt chain (`_audio.sh` + the `_finish.sh` filters) nulls against the V1 master at −57 dB
outside the window, so the splice is seamless (40 ms crossfades).

Validation: validate.py 220/220 (3-sec now 0 false positives); validate_pb 154/164, 0 fail; validate_press131 6 expected
fails (mistake plays), 0 real; test-play 443/443; ballhandling 0; ball_contact 0 CONTACT / 0 INTERCEPT (4 NEAR); spacing 0;
ballgrip 1 SNAP (X5 catching the m-long interception at a run, mistake clip).
