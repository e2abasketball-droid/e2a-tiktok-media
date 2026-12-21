# P0 — double dribble in the play data (V005 p0fix, 21 Dec 2026)

Rule: FIBA Official Basketball Rules 2024, Art. 24.1.3 — a player shall not dribble a second time after his first dribble
has ended (NBA: same principle, "discontinued dribble"). Source of the finding: wave-1 inventory
(`docs/e2a-learn/inventory/FIX_LIST.md` P0 #1–8, detector `learn_qa_v3.py` B-DOUBLE-DRIBBLE).

## 1. Verification (true or false positive?)
- Renderer: `template/src/tactical/play.ts` `ballAtRaw` draws a `hold` WITHOUT `dribble` as a ball held in the hands
  (hand / pocket spot, no bounce) and the v33 rig (`src/t3d/realism-v3-3/compile33.ts`) ends a `dribbleRun` with a
  'gather' pose at its end. So `dribble -> hold (>= 0.15 s) -> dribble` of the same player IS drawn as pick-up + re-dribble.
- Frames of the current masters (read through the .part files, `cat | ffmpeg -i pipe:`), crops in
  `/mnt/project-files/E2A_LEARN/V005/FIXES/P0/verify_*_master_crops.jpg`:
  - 056 V5: O5 holds the ball at the hip, standing, at 2:37.8 / 2:38.7 / 2:39.6 / 2:41.6, low ball again at 2:42.3.
  - 060 V5: O1 dribbles at 3:09.5, ball held at 3:10.9 / 3:12.6, dribbles again at 3:14.3.
  - 050 V4: O4 presents the ball with two hands toward O3 at 3:01.1, held at 3:02.4 / 3:02.8, dribbles again at 3:03.4.
  - 059 V4: O1 ball held at his side at 3:07.2 / 3:07.6, dribbles again at 3:08.3.
- Verdict: **all 9 lessons / 11 plays are TRUE positives** (no detector change needed). The 5 owner-PC lessons use the same
  renderer semantics and the same data pattern (checked on the props; before stills rendered from the data).
- Library scan (`p0_live_dribble.py scan` on the 60 current props): exactly these 11 plays. One look-alike is NOT a double
  dribble and is left alone: E2AL-031 `rescreen` starts with a zero-length `dribble` hold (0.0–0.0 s, a kit hand marker,
  no bounce drawn) then the ball held, then the FIRST real dribble (legal). The tool and the detector both require the first
  dribble to last >= 0.1 s.

## 2. Fix (data only, minimal) — `template/learn/tools/p0_live_dribble.py`
Dribble A + held B + dribble C of the same player → ONE live dribble from A.from to C.to (the precedent is compile33's
dribbleGuard "merges back-to-back dribbles into ONE live dribble"). Tracks, passes, shots, marks, camera, overlays, captions,
words and timing are untouched. Hand continuity: A's hand and crossovers are kept, C's crossovers too; when A ends on one
hand and C starts on the other a crossover is added in the middle of B. A pocket/present (two-hand handoff offer) inside B
is dropped (offering the ball with two hands ends the dribble; the fake now happens with the dribble alive).

| Lesson | Play | Player | Held (play s) | Merged live dribble | Crossover added | Narration check |
|---|---|---|---|---|---|---|
| 056 | `deny`, `g4` | O5 (giver) | 1.55–3.20 (1.65) | 0.00–4.90 | 2.38 | "the giver's defender pressures the ball, so the pass is hard to make" — OK |
| 060 | `prerev` | O1 | 5.41–6.46 (1.05) | 0.00–7.96 | — | "a big defender on a quick guard ... cushion ... controls the drive" — OK |
| 050 | `keep` | O4 | 3.62–4.34 (0.72; pocket/present dropped) | 2.42–6.72 | 3.98 | "Fake handoff: keep it, and drive the gap." — OK (dribble-handoff fake with the dribble alive) |
| 038, 059 | `c9-drag` | O1 | 2.80–3.69 (0.89) | 0.30–6.03 | 3.25 | "An early ball screen. The big calls it ..." — OK |
| 031 | `screenmm` | O1 | 1.60–2.52 (0.92) | 0.00–3.91 | 2.06 | "A shooter sets a ball screen on the slow big" — OK |
| 040 | `bscreen` | O1 | 3.95–5.15 (1.20) | 2.35–6.45 | 4.55 | "Ball screen between them: the chasers switch" / "call the switch early" (zone defence; the handler is not the subject) — OK |
| 025 | `reverse` | O2 | 9.63–10.23 (0.60) | 6.13–13.13 | — | "If the reversal is fast, do not trap. Contain, push the ball wide again" (O2 = the new ball handler) — OK |
| 007 | `mid-bad`, `mid-static`, `bl-empty` | O1 | 2.31–2.71 / 2.54–2.94 (0.40) | 0.00–3.88 / 0.00–3.91 | — / 2.74 | "Nobody runs toward the ball" / "Leaving it empty ... the drive has no outlet" — spacing lesson; `mid-bad`/`mid-static` are taught SPACING mistakes, the pick-up was never the taught error — OK |

Fixed data on the branch: `template/tactical/plays/<play>-v005.json` (11 files; the original play files are untouched
because other versions use them) and `template/learn/episodes/E2AL-0NN/e2al0NN.props.p0v005.json` (9 files = the props of
the CURRENT version of each lesson — source in `/tmp/learnreg/props_latest/SOURCES.tsv`; 056 = libfix's V5 props — with only
these plays changed). Note: the episode generators (`plays.py` + kits in `template/learn/lib/`) still produce the pattern
if they are re-run; re-apply `p0_live_dribble.py fix` after a regeneration or fix the kit (not in this agent's paths:
proposal for the kit owner = end the wait with `dribble=True` instead of a plain `hold`).

## 3. Validation (real results)
- learn_qa V3 (current props → fixed props): B-DOUBLE-DRIBBLE 056 7→0, 060 3→0, 050 2→0, 059 1→0, 038 1→0, 031 2→0,
  040 2→0, 025 1→0, 007 4→0; every other finding count identical (no new finding).
- `scripts/test-play.mts` on the 11 fixed plays: 9 PASS; 007 `mid-bad`/`mid-static` keep ONE pre-existing failure that is
  not ball related (acceleration 24.5 m/s² O1@1.19 s, same before and after); 007 `bl-empty` went FAIL→PASS (ball speed
  17.7 m/s at the old pick-up gone).
- Tests: `template/learn/tools/tests/test_regression_double_dribble_v005.py` (10 tests: original balls of the 11 plays are
  flagged by learn_qa V3 and the tool, the -v005 files are clean and reproducible, hand/crossover, pocket drop, threshold,
  zero-length marker, other-player cases). Full suite: `python3 -m unittest discover -s template/learn/tools/tests -p
  'test_*.py'` → 200 tests OK.

## 4. Candidates rendered (masters in the project folder) — PRODUCTION_CANDIDATE / PENDING_HUMAN_REVIEW
Changed GOPs only (`master_splice.py --bundle`), audio copied bit for bit from the base, frames outside the windows
decode-identical. Base = the highest existing candidate (fixes stack). Details + sha256 in each ENTREGA.
Reproducibility of each source checked first (still of a frame from the unchanged props vs the master frame: PSNR 41.9–42.7 dB).

| Lesson | Base (why) | New | Windows (frames) | Outside frames identical | Audio md5 identical | Loudness | sha256 (produced file) | Where |
|---|---|---|---|---|---|---|---|---|
| 056 | V5 (libfix SYS-7 captions on V4) | **V6** | 4330–4949, 10060–10268 | 9974 / 0 diff | yes | −14.6 LUFS → −14.6 | `c9990ee1df7083e0cd3dda5ee525885225b52f8e8b4fc814936926d0a89c53ce` | `E2AL-056_DEFENDING_DHO/V6/` |
| 060 | V5 (libfix A-DROPOUT audio; video = V4) | **V6** | 5400–6299 | 12286 / 0 diff | yes | −14.2 → −14.2 | `187dbfcd79bd58c4d09f47d6529ff155c2d7737b6e34394795eab9b5f739128f` | `E2AL-060_SCRAM_SWITCH_MISMATCH_DEFENSE/V6/` |
| 050 | V4 (libfix A-DROPOUT audio; video = V3) | **V5** | 5116–5649 | 11700 / 0 diff | yes | −14.6 → −14.6 | `8d6bfb009e19591caa44803ddb2f06583d1f14d43bc4562b4ae1bf044c8d2868` | `E2AL-050_HORNS_OFFENSE/V5/` |
| 059 | V4 (libfix A-DROPOUT audio; video = V3) | **V5** | 5400–5849 | 10335 / 0 diff | yes | −14.7 → −14.7 | `0eba2b8798c15eaee90bc63d2f2a39e96099ce9b659b5a4155b84f71f87649c6` | parts only in `E2AL-059_PRESS_INTO_HALFCOURT/V5/` (folder full, see below); full package `/tmp/p0fix/deliver059_V5/` |

Project folder: at 21:03Z it started refusing writes ("No space left on device"; 400 MB, then any size). 056/060/050 were
delivered complete before that. 059 V5: the 5 × 100 MB parts + .sha256 are there (part00 carries the folder's C2PA box,
parts 01–04 byte-identical) but JOIN_PARTS.txt, qc/, props and ENTREGA_V5.md are only in `/tmp/p0fix/deliver059_V5/`
(container) — upload when the folder accepts writes. Coach review points: 050 (the two-hand handoff 'present' is replaced
by a fake with the dribble alive) and the general look of a stationary live dribble while the handler waits.

## 5. BLOCKED (masters only on the owner's PC): 038 V2, 031 V2, 040 V2, 025 V2, 007 V4
Data + props fixed and validated; before/after stills (same engine, 20 Dec bundle of 056's source, before = current props,
after = fixed props): `/mnt/project-files/E2A_LEARN/V005/FIXES/P0/stills_before_after/` (17 pairs) and `stills_full/`.
Exact re-render recipe: `RECIPES.md`.
