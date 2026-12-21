# E2A Learn · QC V005 on the CURRENT versions (21 Dec 2026, agent `inventory`)

Status: **VALIDATED_AUTO** (detectors) + **PENDING_HUMAN_REVIEW** (owner/coach). Automatic QC is not owner or coach approval.
0 ElevenLabs credits. Nothing published.

## 1. What was scanned
- Current version of each of the 60 videos = highest `V*` folder in the project folder (`E2AL-055/V3_SYS7` is superseded by `V4`,
  which integrates SYS-7). 25 videos changed on 20 Dec (22 corrections threads + 028/058 SYS-7 + 018 audio-only outro swap).
- Props of the current versions: `/tmp/learnreg/props_latest/NNN.json`, provenance in `../../inventory/props_sources.tsv`
  (git commit of the props per branch; 028 V3 / 058 V4 from the project-folder `e2alNNN.props.VN.json`; 004/056/060 git copy is
  byte-identical to the project-folder copy). Episodes untouched since 19 Dec reuse `/tmp/learnreg/props_cur` (same commit).
- `learn_qa_batch.py` (V3, 20 detectors) with the current `script.json` of each episode's branch → `E2AL-NNN.md`, `_ALL_FINDINGS.csv/json`.
- `learn_rules_v005.py` (NEW): FIBA 5 s closely guarded, 8 s, 24 s, throw-in 5 s, backcourt → `_RULES_V005.csv`.
- `sys7_captions.py` check mode on all 60 current props; `mix_dropout_audit.py` on the audio of the 25 masters that are in the
  project folder (audio decoded from the parts via `cat parts | ffmpeg -i pipe:`, no joined MP4 stored, WAV deleted after use).

## 2. Totals and diff vs V004 (214 findings, scanned on the 19 Dec props)
**V005: 198 warn+error** (75 human audio review, 68 minor technical, 35 improvement, 12 coach review, 8 critical).
`_DIFF_V004_V005.csv`: 190 kept · **16 gone because fixed on 20 Dec** · 8 new · 8 downgraded to info by the V005 detector fix.

Fixed on 20 Dec (confirmed absent in the current props):
- E2AL-004 V7: both T-3SEC (O5 3.1 s in the lane) → 0.
- E2AL-010 V6: the 3 double dribbles of `contain` (5:42 continuous dribble fix).
- SYS-7 short captions: 028 (1), 052 (2), 055 (1), 056 (2), 058 (1), 060 (2) = 9.
- 020 caption desync "NO HELP → FINISH" (example 3 rebuilt); 053 11.7 s silence at 6:14.9 (outro rebuilt).

New:
- **E2AL-060 V3/V4: double dribble in the NEW play `prerev`** (O1 holds 1.05 s, 3:10.0–3:14.1, slow motion).
- T-ARROW-ROUTE 015 4:08.6 (O5 3.4 m off the arrow) and 017 4:33.5 (O1 2.9 m): new plays of 20 Dec → coach review.
- S-SILENCE 011 5:16.1 (6.8 s); S-SPLICE 019 4:21.2 (0.03 s overlap, likely benign) and 054 5:52.3 ("gambling." / "E2A": the outro
  splice of 054 V3 → listen).

## 3. Detector fix (false positives, never deleting valid alerts)
`learn_qa_v3.py` S-SPLICE overlap: two display words with the SAME aligned span (one aligned token split for the caption, e.g.
"pick"/"and"/"roll", "D"/"five", "Three"/"quarter:") are now `info` with an explicit message, not `warn`. Partial overlaps keep the warn
(054 outro splice still flagged). Tests: `test_learn_qa_v3.py::Splice::test_same_span_split_token_is_info`,
`test_partial_overlap_still_warns`. 8 warn rows → info (059 ×2, 060 ×6).

## 4. Double dribbles (V004's 11 "possible" + the new 060): verdict **TRUE** for all, 9 videos
Evidence = play data + renderer: in `template/src/tactical/play.ts` a `hold` without `dribble` renders the ball in the hand and a
dribble ends with the ball back in the hand, so dribble → held ≥ 0.15 s → dribble is a visible pick-up and re-dribble (FIBA 2024
Art. 24.1.3; the dribble ends when the ball comes to rest in one or both hands). The holder is static (0.00 m) during every hold.
| Video | Play | Who | Held | Master | Note |
|---|---|---|---|---|---|
| 056 V4 | deny, g4 | O5 | 1.65 s | 2:27.4–2:40.9 (5 shots), 5:36.9, 5:40.1 | strongest; unchanged by the V4 handoff fixes |
| 040 V2 | bscreen | O1 | 1.20 s | 2:36.8, 4:57.3 | |
| 060 V4 | prerev | O1 | 1.05 s | 3:10.0–3:14.1 | NEW play of 20 Dec, in slow motion |
| 031 V2 | screenmm | O1 | 0.92 s | 3:12.1, 3:15.7 | |
| 038 V2 / 059 V3 | c9-drag (059 reuses it) | O1 | 0.89 s | 038 4:37.0 · 059 3:06.4 | |
| 050 V3 | keep | O4 | 0.72 s | 3:00.7, 3:02.2 | pocket/present 0.4 s + hold 0.32 s |
| 025 V2 | reverse | O2 | 0.60 s | 3:42.3 | |
| 007 V4 | mid-bad, mid-static, bl-empty | O1 | 0.40 s | 2:29.1, 3:48.1, 6:32.2, 6:37.4 | short, inside a taught SPACING mistake (the dribble is not the taught error) |
Stills (context): `/mnt/project-files/E2A_LEARN/V005/INVENTORY/double_dribble_stills/` (056, 060, 050, 059). At the wide/full-court
cameras the ball is too small to see the stop in a still: the stills do not prove or disprove it; the data + renderer do.
Fix (per play): turn the middle hold into a dribble (or a ≤ 0.12 s hesitation inside one dribble), or end the possession with a
pass/shot instead of the second dribble; re-render only the shots that show the play (`master_splice.py`).

## 5. Rules scan (`learn_rules_v005.py`, play data → master timecode; all REVIEW_REQUIRED (coach))
- **R-8S warn 1: 045 V2 5:01.2 (`reverse`, 10-live2)**: offence 9.7 s in its backcourt, 9.1 s seen. **INTENDED**: the narration says
  "Eight seconds." (the press forces the violation). FIBA 2024 Art. 29.2. → P3 (no fix; correct teaching).
- **R-5S-GUARDED warn 6** (Art. 28: holding, not dribbling, opponent ≤ 1 m, 5 s): 007 1:32.1 (`dyn`, O2 6.7 s), 015 3:32.9 / 5:38.0 /
  6:11.7 (O2/O1 5.1–5.5 s), 037 2:43.1 / 4:01.1 (`decoy`, O1 6.9 s). The defender is exactly at **1.0 m** (borderline of the rule) and
  standing still: a coach must say whether that is an "active guarding position". P2. Cheap fix: defender at 1.3 m or holder
  passes/dribbles earlier.
- R-INBOUND-5S (Art. 17.3.1): 0 warn; 42 info (inbounder holds 4.6–5.4 s in play data but the viewer never sees ≥ 5 s continuous).
- R-BACKCOURT (Art. 30): 0. R-24S (Art. 29.1): 0 warn (055 p3 = 20.5 s, below 24).
- Already covered by V3 and reported above: 3 s (T-3SEC: 0 warn now), travel (B-TRAVEL 1: 046 2:25.7 O2 1.9 m after a catch on the
  move, coach review), double dribble, moving screen (A-MOVING-SCREEN: 0 warn).
- NBA differences (not applied): defensive 3 s exists only in the NBA; NBA 5 s also applies while dribbling in the frontcourt with the
  back to the basket; NBA backcourt/8 s are equivalent.

## 6. SYS-7 captions on current versions (`sys7_captions.py` check mode)
0 captions still fixable by holding longer (the V004/20 Dec work is integrated everywhere). **39 blocked** (need shorter text: 055 9,
058 9, 007 5, 056 6, 054 3, 060 3, 052 2, 004 1, 008 1) + 7 marginal. S-CAP-SHORT warn: 46.

## 7. A-DROPOUT on the current masters (25 in the project folder)
Still present in 21 of 25 (0 in 015, 017, 028, 054, 055). **No V004 audio candidate was ever applied.** The V004 candidates for 009, 011,
018, 019, 020, 051, 057 were built on the pre-20 Dec masters and their labels collide with the 20 Dec versions (e.g. candidate
"009 V6" ≠ current 009 V6): **STALE, redo on the current audio**. 050, 052, 058: current audio is bit-identical to the candidate base →
the candidate audio can be remuxed onto the current video. 021, 022, 044–047, 049: still V2 → candidates valid (masters not in the
cloud). Newly measured (not in the 13–20 Dec audit lists): 004, 008, 010, 012, 013, 014, 056, 059, 060 (same intro-pad cause).
Integrated loudness of the 25: −13.9 … −15.0 LUFS (in spec).

## 8. Specific verifications
- **004 3 seconds**: V7 is the current version (no newer folder); QC T-3SEC 0 warn. FIXED (awaiting owner review of V7).
- **The 6 listens**: 024 V2 and 026 V2 unchanged → still pending. 055 V4 audio = V2 bit-identical → C-055-2 still pending. 054 V3 =
  V2 mix + new outro → still pending (now includes the outro; plus S-SPLICE 5:52.3). 056 V4 audio changed (beep at 3:08 removed) →
  listen on V4. 009 V6 = new full narration (2,847 cr) → the V5 listen is superseded; V6 needs a full listen.
- **060 positioning** (owner 20 Dec, X5 between O1 and the rim at 0:27): verified in data, X5 (−4.39, 5.61) is 0.04 m from the O1–rim
  line, 1.15 m goal-side of O1. OK. Open: the new `prerev` double dribble (P0) and 3 blocked captions.
- **059 reception/passing** (3 v 2 at 2:51): at the wing catch X5 4.28 m, X4 4.69 m, X3 5.44 m from the receiver (= ENTREGA 4.3/4.7/5.4).
  The O1→O2 pass passes 0.2 m from X3 in 2D but is an `overhead` lob with `overTrap` and arc 3.2 m (intended, over the trap). OK.
  Open: c9-drag double dribble (P0, reused from 038).
