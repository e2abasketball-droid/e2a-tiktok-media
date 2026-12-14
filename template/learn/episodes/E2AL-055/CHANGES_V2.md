# E2AL-055 V2 — audit corrections (13-14 Dec 2026)

Audited master: V1 (sha256 d9d472eb…, 10,787 frames). Base: media branch claude/project-thread-zefx9f (SYS-1..7 systemic
tools: playkit SYS-2 pass cap, pass_apex.mts, three_sec_audit.py, srt.py limits).

## C-055-1 · P2 · S-HIGHPASS
- Plays regenerated with the SYS-2 cap (playkit.pass_tmax: the flight is capped at the authorised apex, never lengthened).
- p2 pass ahead O4→O3: arc 3.2 → 3.4 (cap 3.4 keeps it ≤ 14 m/s): rendered apex **4.44 → 2.77 m** (10-live2, 10-replay2b).
- The throw-ins (O4→O1 / O4→O2, V1 3.60–3.63 m) now peak at 2.36–2.39 m and land 0.5 s earlier; p3 lob 3.13 → 2.70 m.
  Episode max apex **2.77 m** (pass_apex.mts, 48 passes, 0 above 3.4 m).
- Knock-on fixes of the earlier throw-in: c1-active X1 react 0.9 → 1.2, c4-rev-dia / p1 X1 react 0.9 → 0.6 (X1/X3 crossed),
  m-force steal flight 0.27 → 0.15 s (X1 is 1.2 m away).
- Validators: test-play 418/418, validate 219/220 (only p3 O5 "three seconds" while the ball is still in the backcourt,
  already in V1), validate_inb 133/133, validate_pb 0 fail, press 0 real fails, 2-2-1 36/36, man 82/83 (V1 81/83).

## C-055-2 · P3 · S-XREF (SYS-11)
- Voice: "In E2A Learn six, eleven and nineteen," REMOVED from the same Nathaniel take (no new voice, 0 credits).
  _voice.py DROP: take 10.652–13.874 s (cut at the line-1 pause and at the quietest point of the silence before "we";
  −85 dB at the join). "we" re-cased "We". curve.json line 2 updated. Duration 359.88 → 356.36 s, audio chain re-run
  (_audio.sh: music regenerated for the new length, mix −14.8 LUFS).
- Screen: the caption 'E2AL-006 DIAMOND · E2AL-011 2-2-1 · E2AL-019 MAN-TO-MAN' is replaced by the key-point panel
  "We broke three presses" with the three titles (one per item, ≤ 42 characters): Breaking a 1-2-1-1 Diamond Press ·
  Breaking a 2-2-1 Full-Court Press · Breaking Man-to-Man Full-Court Pressure. (Three titles do not fit one caption.)
