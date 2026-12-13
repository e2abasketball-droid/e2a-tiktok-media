# E2AL-026 V2 — corrections from the QA audit (owner brief 13 Dec 2026)

Audited master: V1 sha256 2fbc9ad5…, 11,573 frames. Same Nathaniel take (no new voice). Base malgd2 d15e6009 + 017 SYS
branch (mgxks2 ea4fd0a2) + 005 V4 full-court lob cap (6qxd3s bfd875f6).

| Id | Finding | Fix |
|---|---|---|
| C-026-1 S-HIGHPASS (P2) | 4.19 / 3.73 / 3.29 m passes | Shared SYS-2 caps (playkit.pass_tmax + fullcourt.lob, flight capped, never lengthened). c7-diag lob arc 3.1 → 3.6 (with 3.1 the capped pass flew 15.1 m/s, test-play fail). Model apex now: c7-diag 3.60, p1 O3>O2 3.40, m4-long steal 3.40, c9-trapped 3.35; chest passes ≤ 2.40. Catches arrive earlier, the later events follow the catch (plays 0.0–0.4 s shorter); the edit is anchored to marks, no new freezes. |
| C-026-2 S-XREF (P3) | quotes E2AL-025 by number | Voice: "In E2A Learn twenty-five," removed from the take (`_voice.py` DROP, 2.04 s, cut in the silence before "In" and the breath before "we", 5 ms fades); caption 'THE 1-2-2 FULL-COURT PRESS' while "We built the 1-2-2 press" plays; chapter 1 subtitle 'The offense view'. Everything after 00:13 is 2.04 s earlier; duration 383.81 s. |
| C-026-2 SYS-10 | 'offence' on screen | 'The offense view'; 0 British forms on screen. |
| C-026-3 (P4) | pins 'OPTION 2' + 'OPEN' on O2 read 'C OPEN 2' | 'OPTION 2' until "open", then one pin 'OPTION 2 · OPEN'. 0 overlapping pins on the same player in the episode. |
| SYS-7 | 3 captions short of reading time | 'ONE FRONT, TWO MIDDLE, TWO DEEP', 'FIVE SECONDS', 'SPREAD THE FLOOR': 0 short captions. |

Shared fix: `learn/lib/validate.py` three-seconds check counted the FAR lane in full-court plays (the offence's own
backcourt; fullcourt.py y is measured from the attacked endline): only the attacked restricted area counts now.

Validators (22 plays): validate 220/220, validate_pb 0 fail, press122 0 real fails, test-play 428/428, ball_contact 0
CONTACT/INTERCEPT, ballgrip 0, ballhandling 0, caption_cover 0. Mix −14.9 LUFS, TP −1.5 (public/e2al026/mix.final.m4a).

## Render / QC (13 Dec)
- 12-m4-bad: the steal lands 0.38 s earlier, so the slow wide shot after it read as a 3 s freeze; the clip now ends at
  steal_c + 0.75 (shows the turnover). Chunk 9900 re-rendered.
- Finish `_finish_v2.sh` (no -shortest; new limiter settings, see the script). Master V2: 11,515 frames, 383.83 s,
  −14.6 LUFS, TP −2.6 dBTP, 0 black, freezes only intro card and outro logo. Rendered pass apex max 2.94 m
  (learn/tools/pass_apex_audit.mts, cap 4.0: 0 above).
