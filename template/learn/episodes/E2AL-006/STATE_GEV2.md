# E2AL-006 on Graphics Engine V2.1/V3 — state (thread "Rehacer Learn 006: romper Diamond Press")

Goal: same lesson, same ONE voice take, same plays and V4 corrections; new picture (gev2) via the shared Learn bridge
(thread Learn 001, media branch claude/project-thread-76rupw, `python3 tools/gev2/learn/bridge.py <props> --mix <wav> --out <dir>`).

## Source (V4)
- Code: this branch starts at claude/project-thread-xjc5hv 26a74734 (V4 legs fix, v33legs + retreats). Props = e2al006.props.json (V4).
- Voice: take ifdRUFqiUe1VLYeTQQtM (flow BxjLgfra5SAammTvYQ0o), 320.9 s, NOT regenerated: downloaded and run through `_audio.sh`.
- Rebuilt mix public/e2al006/mix.final.wav: 417.752 s, -14.9 LUFS (same as V4), sha256 e9ec2365…12dd2. Not in git (public repo);
  goes to e2a-learn-masters branch claude/project-thread-858v3e with the master.

## Engine needs (gev2 15b62b8c has no far basket; 005 thread added opt-in {"arena":{"farBasket":true}} on uqi4by 8366adfa, the bridge absorbs it)
- All 22 plays `court: full`, `farBasket: true`, `inbound` from the far baseline (throw-in lines, FIBA Art 17).
- 63 shots, orbit rigs; max distance 40.4 m (2 rigs > 38 m: the old engine's fog went dark there).
- ov3 used: marker 620, passDash 93, ring 60, covLink 15, openSpace 14, route 13, passLane 7, groupBand 7, floorText 2, screen 1, deny 1.
- learn[] items (152): intro, point, chapter, caption, legend2, name, badge, bug, tag, verdict, progress, summary, outro.

## Chapters (s)
   0.00-   6.54 intro  ['BREAKING A 1-2-1-1', 'DIAMOND PRESS']
  11.20-  15.46 chapter 1 WHAT THE DEFENSE WANTS
  34.14-  38.66 chapter 2 THE INITIAL ALIGNMENT
  67.12-  71.34 chapter 3 SECURING THE FIRST PASS
  98.50- 102.86 chapter 4 PASSING TRIANGLES
 118.56- 123.08 chapter 5 ATTACKING THROUGH THE MIDDLE
 150.18- 154.00 chapter 6 ESCAPING TRAPS
 197.68- 201.22 chapter 7 BALL REVERSAL
 221.38- 225.90 chapter 8 PASS OR DRIBBLE
 238.96- 242.82 chapter 9 NUMERICAL ADVANTAGES
 266.34- 270.44 chapter 10 COMMON MISTAKES
 325.70- 330.02 chapter 11 THREE COMPLETE POSSESSIONS
 390.83- 394.43 chapter 12 THE SIX PRINCIPLES
 410.71- 417.75 outro  None

## Next
1. Bridge commit (001 thread) -> test stills per chapter vs V4 frames.
2. ONE full render (V3 floor if frozen and better). QC: loudness, 0 black, captions, no bounce SFX, STT last 10 s.
3. Master + mix to e2a-learn-masters branch claude/project-thread-858v3e, PR for the owner.

## 24 Dec 00:32Z — full render started (tacticalV21, gev2 V2.1)
- Branch = bridge 76rupw dd456010 merged (tree of the bridge + this episode folder) + engine fixes:
  7001ed04 floorWindow (full-court floor graphics), 367aefce pins -> labels, 4da622ce label minPx (16:9 pin size).
- Command: `python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-006/e2al006.props.json --out /home/user/e6/full --mix <mix.final.wav>`
  then `bash /home/user/e6/full/run.sh --force` (lint FAIL "replay" is the Learn edit reusing a play in consecutive shots, accepted).
  Resumable: re-run the same run.sh, finished frames are kept.
- Sheet reviewed every 5 s (84 frames): all 12 chapters, intro, outro OK; floor graphics full court OK after the fix.

## 24 Dec ~01:30Z — restarted on the FINAL bridge (cadee60c) with engine V3 frozen
- My engine fixes are superseded by the bridge's own (floor window from 011, learnPins); engine files taken as-is from 76rupw.
- Bodies re-baked on V3 in /home/user/e6/v3; sheet every 15 s checked (V3, pins as tags, kits whiteGold vs navy; voice and captions never name a team colour).
- Full render: `cd /home/user/e6/v3 && bash run.sh --segment 450 --budget 1800` (resumable). Then master.mp4 = film + mix.final.wav.

## 24 Dec 07:45Z — DELIVERED (unpublished)
- Master V5 6:58, 382,238,387 B, sha256 667bd84e…b873; -14.9 LUFS, TP -1.2, 0 black, STT last 12 s = script (Scribe 66 cr).
- e2a-learn-masters branch claude/project-thread-858v3e, e2al-006/ (+ QC_V5.md, SHA256SUMS line), PR #7 -> claude/project-thread-gjv0re. Fresh-clone sha verified.
- Contact sheet + QC in /mnt/project-files/E2A_LEARN/E2AL-006_BREAKING_DIAMOND_PRESS/V5_GEV3/.
