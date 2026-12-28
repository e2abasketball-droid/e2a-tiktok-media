# E2AL-013 · remake on the new graphics engine (state file)

Owner ask 23 Dec 2026 23:38Z: remake E2A LEARN 001–030 with the new Opus 5.6 graphics, latest version of each. This file = E2AL-013 only.
Status: IN PROGRESS · nothing published · current master V6 is NOT replaced or deleted.

## Source (what is kept)
- Lesson, tactics, corrections, voice: **V6** (= V5 picture + A-DROPOUT audio fill, 387.133 s, 11,614 fr @30).
  - Picture/edit source: this branch's `e2al013.props.json` (V5 code d43f4fa7 / ce54fe2e, branch claude/project-thread-nlyv8d).
  - Audio: the V6 master's AAC track (project folder `E2A_LEARN/E2AL-013_1-3-1_ZONE_DEFENSE/V6/…master_V6.mp4`), mono 48 kHz,
    −14.8 LUFS, TP −1.3, LRA 6.0. **Never regenerate the voice.** Final mux should stream-copy this AAC track (no re-encode).
- Picture: Graphics Engine V2.1 (`claude/project-thread-ea4muq`, ≥ b48dbcb) via the shared Learn bridge built by the E2AL-001 thread
  (`claude/project-thread-76rupw`, `tools/gev2/learn/bridge.py <props.json> --mix <mix.wav> --out <dir>`). V3 if frozen and better.

## Plays (13, all from learn/lib/zone131.py, v33 format; the engine reads them as they are)
rot 15.83 s · ctrap 8.24 · trapsoft 6.48 · wtrap 8.84 · hpgood 6.01 · hpbad 8.78 · hpin 6.40 · skipw 5.91 · skipcgood 5.78 ·
skipclate 4.82 · reb 10.53 · rebbad 9.02 (rebound jump at apex, kick-out; never give the rebounder a shot after) · static 4.79

## Edit needs from the bridge
- 53 shots (at / remap / camera orbit keys); many freezes (remap rate 0).
- ov3 overlay types: marker, zoneLinks, groupBand, trapZone, laneDeny, passDash, openSpace, protect, ring, route, respMap,
  prevMarks, floorText, covLink. Shot `screen` pins (player labels, gold). sfx: none.
- learn[] cards: intro, chapter ×10, tag ×11, caption ×38 (white; red only for mistakes), badge ×16, point ×7, verdict ×10,
  summary, outro (E2AL-001 standard outro audio is already in the V6 mix), legend, bug, progress.

## Shot table (timeline s, play time used, playback rate)
| shot | at | dur | play | play window | rate | overlays |
|---|---|---|---|---|---|---|
| 01-intro | 0.00 | 10.11 | rot | 0.00-0.00 | 0.00 | marker×10, zoneLinks×1 |
| 01-plan | 10.11 | 6.24 | rot | 0.00-0.00 | 0.00 | marker×10, zoneLinks×1 |
| 02-shape | 16.35 | 7.60 | rot | 0.00-0.00 | 0.00 | marker×10, groupBand×1, zoneLinks×1 |
| 02-pressure | 23.95 | 6.68 | wtrap | 0.80-3.74 | 0.44 | marker×10, trapZone×1, laneDeny×1, passDash×1 |
| 02-weak | 30.63 | 7.10 | rot | 4.14-4.14 | 0.00 | marker×10, openSpace×4, protect×1, ring×1 |
| 02-live | 37.73 | 6.13 | rot | 8.23-14.03 | 0.94 | marker×10, zoneLinks×1, passDash×5 |
| 03-chaser | 43.86 | 8.49 | rot | 1.20-3.54 | 0.28 | marker×10, ring×1, route×1, passDash×1 |
| 03-wings | 52.35 | 7.60 | wtrap | 0.90-3.64 | 0.36 | marker×10, ring×2, trapZone×1, openSpace×1, passDash×1 |
| 03-middle | 59.95 | 5.44 | hpgood | 0.40-2.95 | 0.47 | marker×10, ring×1, laneDeny×1, floorText×1 |
| 03-baseline | 65.39 | 5.76 | rot | 5.04-7.13 | 0.36 | marker×10, ring×1, protect×1, respMap×1, passDash×1 |
| 03-hardest | 71.15 | 6.33 | skipcgood | 0.10-3.04 | 0.46 | marker×10, ring×1, route×1, passDash×1 |
| 04-top | 77.48 | 10.87 | rot | 0.00-0.00 | 0.00 | marker×10, zoneLinks×1, respMap×1 |
| 04-wing | 88.35 | 10.00 | rot | 1.85-4.34 | 0.25 | marker×10, zoneLinks×1, prevMarks×1, passDash×1 |
| 04-corner | 98.35 | 8.67 | rot | 4.99-7.43 | 0.28 | marker×10, zoneLinks×1, prevMarks×1, passDash×1 |
| 04-flip | 107.02 | 5.69 | rot | 10.23-14.43 | 0.74 | marker×10, zoneLinks×1, prevMarks×1, passDash×2 |
| 04-rule | 112.71 | 6.62 | rot | 14.63-14.63 | 0.00 | marker×10, zoneLinks×1 |
| 05-why | 119.33 | 8.54 | ctrap | 2.99-2.99 | 0.00 | marker×10, trapZone×1, floorText×2 |
| 05-trap | 127.87 | 7.15 | ctrap | 0.50-3.29 | 0.39 | marker×10, prevMarks×1, trapZone×1, passDash×1 |
| 05-escape | 135.02 | 8.41 | ctrap | 3.30-3.30 | 0.00 | marker×10, trapZone×1, laneDeny×1, ring×1 |
| 05-steal | 143.43 | 6.62 | ctrap | 2.60-6.04 | 0.52 | marker×10, trapZone×1, ring×1, passDash×1 |
| 05-late | 150.05 | 11.50 | trapsoft | 1.00-5.58 | 0.40 | marker×10, ring×1, openSpace×1, passDash×2 |
| 06-trap | 161.56 | 6.03 | wtrap | 0.80-3.44 | 0.44 | marker×10, prevMarks×1, trapZone×1, passDash×1 |
| 06-jobs | 167.59 | 5.71 | wtrap | 3.44-3.44 | 0.00 | marker×10, trapZone×1, laneDeny×1 |
| 06-others | 173.29 | 7.26 | wtrap | 3.44-3.84 | 0.05 | marker×10, trapZone×1, laneDeny×1 |
| 06-steal | 180.55 | 6.49 | wtrap | 3.24-6.59 | 0.52 | marker×10, trapZone×1, ring×1, route×1, passDash×1 |
| 06-risk | 187.04 | 5.43 | wtrap | 3.64-3.64 | 0.00 | marker×10, openSpace×2, trapZone×1 |
| 07-heart | 192.47 | 7.24 | hpgood | 0.00-0.00 | 0.00 | marker×10, ring×1, openSpace×1, floorText×1 |
| 07-deny | 199.71 | 6.64 | hpgood | 0.50-3.05 | 0.38 | marker×10, ring×1, laneDeny×1, route×1 |
| 07-beaten | 206.35 | 8.16 | hpbad | 0.80-7.88 | 0.87 | marker×10, ring×1, trapZone×1, passDash×3 |
| 07-in | 214.51 | 7.75 | hpin | 1.22-5.50 | 0.55 | marker×10, prevMarks×1, passDash×2 |
| 08-skip | 222.25 | 6.41 | skipw | 0.00-0.00 | 0.00 | marker×10, laneDeny×1 |
| 08-wing | 228.67 | 9.20 | skipw | 0.70-5.11 | 0.48 | marker×10, prevMarks×1, ring×1, passDash×2 |
| 08-corner | 237.87 | 6.25 | skipcgood | 0.10-3.34 | 0.52 | marker×10, ring×1, route×1, passDash×1 |
| 08-stunt | 244.12 | 12.96 | skipcgood | 0.65-3.71 | 0.24 | marker×10, passDash×1, route×2, ring×1 |
| 08-stuntvs | 257.08 | 7.17 | skipcgood | 1.05-1.05 | 0.00 | marker×10, route×2 |
| 08-late | 264.25 | 6.57 | skipclate | 0.70-3.92 | 0.49 | marker×10, ring×1, passDash×1 |
| 08-rule | 270.82 | 6.84 | skipcgood | 1.70-1.70 | 0.00 | marker×10, ring×1, passDash×1 |
| 09-price | 277.66 | 8.94 | reb | 0.00-2.40 | 0.27 | marker×10, ring×2, passDash×2 |
| 09-box | 286.60 | 13.92 | reb | 2.50-3.95 | 0.10 | marker×10, covLink×4 |
| 09-long | 300.52 | 3.60 | reb | 3.65-5.10 | 0.40 | marker×10, ring×1 |
| 09-outlet | 304.12 | 8.78 | reb | 4.90-9.53 | 0.90 | marker×10, passDash×1 |
| 10-m1-bad | 312.90 | 5.83 | static | 0.90-3.79 | 0.50 | marker×10, passDash×1, ring×1 |
| 10-m1-good | 318.73 | 4.59 | rot | 1.90-4.14 | 0.49 | marker×10, passDash×5, ring×1 |
| 10-m2-bad | 323.32 | 7.69 | trapsoft | 0.70-5.48 | 0.62 | marker×10, passDash×2, ring×1 |
| 10-m2-good | 331.01 | 4.27 | ctrap | 0.70-3.69 | 0.70 | marker×10, passDash×2, ring×1 |
| 10-m3-bad | 335.28 | 6.89 | hpbad | 0.80-4.80 | 0.58 | marker×10, passDash×3, ring×1 |
| 10-m3-good | 342.17 | 4.55 | hpgood | 0.60-2.75 | 0.47 | marker×10, ring×1 |
| 10-m4-bad | 346.72 | 7.21 | skipclate | 0.80-3.82 | 0.42 | marker×10, passDash×1, ring×1 |
| 10-m4-good | 353.93 | 4.27 | skipcgood | 0.30-3.14 | 0.66 | marker×10, passDash×2, ring×1 |
| 10-m5-bad | 358.20 | 6.65 | rebbad | 2.50-8.02 | 0.83 | marker×10, passDash×1, ring×1 |
| 10-m5-good | 364.85 | 2.44 | reb | 2.66-4.85 | 0.90 | marker×10, passDash×1, ring×1 |
| 11-summary | 367.29 | 13.31 | rot | 1.80-8.30 | 0.49 | marker×10, zoneLinks×1 |
| 12-end | 380.60 | 6.53 | rot | 0.00-0.00 | 0.00 |  |

## Log
- 23 Dec 23:50Z: plays exported, gev2 bodies bake of all 13 plays started (cloud, tools/gev2/bodies.py), waiting for the bridge commit.
- 23 Dec 23:55Z: bake of the 13 plays as they are (bodies.py, ea4muq 15b62b8c, ~4 min, --jobs 3). Ball errors (final): skipw/skipcgood/skipclate 0; hpgood/hpin/reb/static 1; hpbad/rot/wtrap/rebbad 2; ctrap 3.
  trapsoft CRASH compile.py:178 (StopIteration: O5 layup t0 4.884 outside its full_windows window). TRAVEL "pivot foot relanded 0.25–0.38 m" on waiting receivers in 7 plays.
  Overlapping bodies: ctrap 13 fr, rebbad 65 fr. rebbad: O1 second shot enters at 27° (HOOP) + ball 7.7 cm into O1 arm; ctrap: ball 15 cm into X4 head on the picked-off lob.
  Reported to the E2AL-001 bridge thread. Fix in the engine (shared) or in the 013 plays without changing the teaching.
- 24 Dec 00:05Z: engine fix compile.py (layup window) on claude/e2al013-gev2-engine-179807002631862 9ec2df86, absorbed by the bridge (76rupw dd456010).
  Plays (space only, times/marks identical, so the edit is unchanged): rebbad O2 crashes to (3.75, 4.6) beside X4 instead of into him
  (overlap 65 → 0 fr); ctrap X3 fronts the post at (3.4, 1.9) (13 → 3 fr, trap contact). validate 150/150, rules 79/79, 3-s PASS.
  props patched with the two plays (same as _gen output). Still open: TRAVEL of waiting holders (002 thread fixes M2), rebbad O1 second
  shot entry 27°, trapsoft O5 layup apex 3.09 m.
- 24 Dec 00:10Z: bridge dd456010 tested on 05-trap (215 fr, 1.75 s/fr, joins OK, look OK). Ported trapZone / laneDeny / respMap to the
  bridge (ov3.ts, commit ee2ba370 on claude/e2al013-gev2-bridge-179807090516736, sent to the 001 thread). Missing: shot.screen pins (001).
  Full film estimate 11,614 fr x 1.75 s = ~5.6 h cloud. Plan: V3 engine (branch claude/project-thread-b1vo7c) freezes ~01:15Z: bake + same
  shot on V3, compare, then ONE full render on the better engine. Final mux = stream copy of the V6 AAC track.
  Commands: python3 tools/gev2/learn/bridge.py <props> --out <dir> --mix mix.v6.wav --anim <anim> [--no-bodies]; <dir>/run.sh
- 24 Dec 01:12Z: final bridge cadee60c (76rupw, includes FROZEN V3 engine b1vo7c e1632b5a, pins, pivot lock, series kits whiteGold/navy).
  V3 bake of 13 plays: 0 overlapping frames in all plays. Plays fixed (validate 150/150, rules 79/79, 3-s PASS): ctrap O4 pivots to
  (6.75, 1.4) (ball no longer into X4's head); rebbad O1 second shot 0.1 s later (catch no longer into his arm; rebbad 9.116 s, edit
  window 2.50-8.02 unchanged, make at 7.916 inside). Known minor: rebbad O1 shot entry 27°, trapsoft O5 layup apex 3.09 m, some
  holder foot shuffles (TRAVEL 0.25-0.39 m) left to the shared M2 fix. No team colour named in voice or titles.
  Sheet 1/60 OK (chapters, pins, respMap, trapZone, verdicts, summary, outro). FULL RENDER started 01:12Z, ~1.7 s/fr (+holds), ETA ~07:15Z.
  Work dir (cloud disk only): /home/user/work013/full (edit.json, anim, bundle, video.mp4.frames).

## 24 Dec 09:20Z · DONE
- Full render finished (124.5 min last segment run; one exporter stall at 8,821 resumed with run.sh, no frames lost). 11,614 frames, joinsOk.
- Final = video.mp4 + V6 AAC stream-copied (-c copy, +faststart): −14.8 LUFS, TP −1.3, LRA 6.0. flash.py PASS (max 2/s).
- Pushed to e2a-learn-masters branch claude/project-thread-5v9k4z as e2al-013/E2AL-013_the-1-3-1-zone-defense_master_V7.mp4, sha256 30b87a79…3fad8a verified after download. PR #18 into claude/project-thread-gjv0re. V6 kept. Not published.

## 28 Dec · V8 (owner brief: optional traps, chapter intros, 4:16 corner rotation)
- Chapter audit: chapters 2-11 had a title card but NO spoken intro (script note: "chapter titles on cards only"; no original
  takes to recover). Added "Chapter N. Title." for 2-11, the card now covers the spoken intro.
- Traps optional: lines V2 3/16/21/44 reworded; new block after the ch5 intro (option, not a requirement / base defense /
  aggressive adjustment, team decides + rotation ready / autopilot opens gaps) and a base-defense line before the wing trap.
  Edit: base defense shown first (rot play, badge BASE DEFENSE · NO TRAP), then OPTIONAL TRAP badges on every trap shot.
- Voice: ONE continuous Nathaniel patch take, 818 cr, flow 8h1g76XUglXT4LCIbMOZ (public/e2al013/patch-v8.mp3,
  patch-v8.words.json = TTS-node Scribe, 0 cr). _v8_insert.py cuts it only in its measured silences. Never regenerate.
- 4:16: skipcgood X5 baseline sprint vmax 5.5 -> 4.45 (X5_VMAX): arrives 2.536 -> 2.839 s (+0.30 s), same start/path.
- Audio: 460.107 s, -14.9 LUFS, TP -1.6; music dropouts at 0:03/0:05/0:09 filled (_v8_dropout.py, same method as V6).
- Render dir /home/user/work013/v8full (bridge 2323892a, V3 bake reused, all 13 plays 0 overlapping frames).

### V8 · checked with the Learn RULES GATE (MASTER PROMPT v2, media branch claude/project-thread-yavgx0 b9cc40f5)
- §18: chapter cards now land 0.7 s before the spoken "Chapter N. ..." (they sat ~2.7 s silent before); music drop moves with
  the ch2 cut (deterministic re-run of `_audio.sh`, same take). Ch11 summary background now starts moving 0.9 s after the card.
- §16: the new base-defense pins chain with the voice (max 3 texts on screen in 05-base / 06-base).
- Gate after the fix: 0 CHAPTER_HOLD; one CHAPTER_NO_VOICE left = false positive (card "1-3-1" vs spoken "one-three-one").
  Not touched (outside the owner's V8 brief, noted only): FROZEN 91, DEF_NO_REACT 9, PAUSE_BEFORE_FINISH 1 (trapsoft O5),
  OV_PREMATURE 19, TEXT_OVERLOAD 11 in old shots, OUTRO_REF (013 keeps its own approved closing line).

### V8 delivered (28 Dec)
Master e2a-learn-masters PR #72 (merged into claude/project-thread-gjv0re), sha256 d0bc2a160db88c0a59285e98ca682d7baf6596d4d0b1e4eb6a05d4a636c5a042,
13,803 fr, -14.9 LUFS, TP -1.6 (AAC with -cutoff 18000: the native encoder overshot to +1.8 dBTP without it).
Picture: cloud frames 0-5127 + owner's Surface 5128-13802 (gev2-export --range, GEV2_GL=angle), joined on the 05-trap cut.
STT (Scribe) of the full master found clipped first syllables before chapter intros ("Mis- Chapter ten"): fixed in _v8_insert.py
(cut at the acoustic onset, silence put back so every word keeps its time and the rendered picture stays valid).
