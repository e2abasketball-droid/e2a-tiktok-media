# E2A Learn · Ranked fix list for a fix agent (V005, 21 Dec 2026)

Source: `inventory.json` + `../qa/V005/V005_QC_REPORT.md`. Effort: S ≤ 1 h, M 1–3 h, L > 3 h (per video, incl. partial re-render with
`master_splice.py` and QC). 0 ElevenLabs credits needed unless stated. Every output is a CANDIDATE (next V folder), owner review after.
Masters marked "owner PC" are not in the cloud: the fix agent can fix props/code now, but the re-render/remux needs the master back.

## P0: rule errors in the picture (block commercialization)
| # | Video | Fix | Effort | Master |
|---|---|---|---|---|
| 1 | E2AL-056 V4 | O5 double dribble in `deny` + `g4` (1.65 s hold, 7 shots 2:27–2:41, 5:37–5:42): make the hold a live dribble (or pass before the second dribble); re-render those shots; keep the V4 audio | M | folder |
| 2 | E2AL-060 V4 | O1 double dribble in the new `prerev` (1.05 s, 3:10–3:14, slow motion): continuous dribble through the switch read | S–M | folder |
| 3 | E2AL-040 V2 | O1 double dribble in `bscreen` (1.2 s; 2:36.8, 4:57.3) | M | owner PC |
| 4 | E2AL-031 V2 | O1 double dribble in `screenmm` (0.92 s; 3:12.1) | S–M | owner PC |
| 5 | E2AL-038 V2 + E2AL-059 V3 | O1 double dribble in `c9-drag` (0.89 s; 038 4:37.0, 059 3:06.4): one play fix, two videos | M | 038 owner PC · 059 folder |
| 6 | E2AL-050 V3 | O4 pocket/present + hold 0.72 s then re-dribble in `keep` (3:00.7–3:03.2): drop the second dribble (drive straight from the catch) or keep a continuous dribble with a hesitation | S–M | folder |
| 7 | E2AL-025 V2 | O2 0.6 s pick-up then re-dribble in `reverse` (3:42.3) | S | owner PC |
| 8 | E2AL-007 V4 | O1 0.4 s pick-up in `mid-bad`, `mid-static`, `bl-empty` (4 shots): shortest; same template in the three plays | S–M | owner PC |

## P1: audible AV defects and pending listens (must clear before sale)
| # | Video | Action | Effort |
|---|---|---|---|
| 9 | 050 V3, 052 V4, 058 V4 | Remux the V004 A-DROPOUT candidate audio onto the current video (audio bases are bit-identical); verify framemd5 + loudness | S each |
| 10 | 009 V6, 011 V4, 018 V3, 019 V3, 020 V3, 051 V3, 057 V3 | Redo the A-DROPOUT fill on the CURRENT audio (`mix_dropout_fix.py` / `mix_dropout_master.py`); V004 candidates are stale | S–M each |
| 11 | 004, 008, 010, 012, 013, 014, 053, 056, 059, 060 | A-DROPOUT measured now in the current masters (not in the old lists; 056 music not in git): fix only if the owner lifts the deferral | S–M each |
| 12 | Owner | Listens: 009 V6 (full, new take), 024 0:14, 026 voice cut, 054 mix + outro splice 5:52.3, 055 C-055-2, 056 V4 (3:08 beep removal), and the 7 still-valid A-DROPOUT candidates 021/022/044/045/046/047/049 | owner |
| 13 | E2AL-046 V2 | B-TRAVEL 2:25.7: O2 moves 1.9 m without dribbling after a catch on the move → coach decides; if travel, add a dribble or shorten the path | S |

## P2: coach review / minor technical
| # | Video | Action | Effort |
|---|---|---|---|
| 14 | 007 (1:32.1), 015 (3:32.9, 5:38.0, 6:11.7), 037 (2:43.1, 4:01.1) | 5 s closely guarded borderline (defender at exactly 1.0 m, holder 5–7 s without dribbling): move the defender to ~1.3 m or make the holder act earlier | S each |
| 15 | 39 blocked SYS-7 captions (055 9, 058 9, 056 6, 007 5, 054 3, 060 3, 052 2, 004 1, 008 1) | Write shorter caption texts (editorial), re-render caption windows | M per video |
| 16 | 015, 017, 044 | T-ARROW-ROUTE (arrow 2.9–7.4 m off the real route): align the arrow with the route or the route with the arrow | S each |
| 17 | 23 A-ACCEL, 2 A-TURN (007 X5) | Smooth the flagged tracks | S |

## P3: improvements / policy
- 68 silences > 6 s (owner policy pending), 24 caption-desync suggestions, 045 R-8S is intended (no fix).
