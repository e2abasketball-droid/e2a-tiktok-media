# E2AL-026 · rebuild on Graphics Engine V2.1/V3 (thread "Rehacer Learn 026", 23 Dec 2026)

Ask (owner 23 Dec 23:38Z): remake E2A Learn 1–30 with the new graphics, from the latest version. 026 latest = V2.
Same lesson, same Nathaniel take (NEVER regenerate), same tactics and V2 corrections; new picture only. Do not publish.

## Source (this branch starts at media claude/project-thread-gwr4dq 75bea241 = V2)
- Props: `e2al026.props.json` (52 shots, 22 plays, 71 learn[] graphics, 30 fps, tail 3.6 s). Plays: `template/tactical/plays/e2al26-*.json` (committed).
- Audio: `template/public/e2al026/mix.final.m4a` (383.809 s, 48 kHz mono, V2 mix −14.9 LUFS). Decode for the bridge:
  `ffmpeg -i public/e2al026/mix.final.m4a -c:a pcm_s24le public/e2al026/mix.final.wav` (wav is gitignored).
- V2 master: 11,515 frames, 383.83 s (not in git; the only copy is on Alfred's Surface Downloads). Not needed: audio is here.

## Chapters (s, from learn[])
| # | from | title |
|---|---|---|
| 1 | 12.94 | INTRODUCTION · The offense view |
| 2 | 32.18 | RECOGNIZING THE 1-2-2 PRESS |
| 3 | 59.42 | INITIAL OFFENSIVE ALIGNMENT |
| 4 | 83.92 | CREATING MULTIPLE INBOUND OPTIONS |
| 5 | 110.08 | ATTACKING THE FIRST DEFENSIVE LINE |
| 6 | 129.12 | USING THE MIDDLE OF THE COURT |
| 7 | 146.44 | PASSING BETWEEN DEFENSIVE LINES |
| 8 | 174.90 | BALL REVERSAL |
| 9 | 193.70 | AVOIDING SIDELINE TRAPS |
| 10 | 213.78 | ATTACKING THE BACK LINE |
| 11 | 233.66 | CREATING NUMERICAL ADVANTAGES |
| 12 | 303.40 | COMMON MISTAKES |
| 13 | 357.66 | KEY TAKEAWAYS |

## Full court (what the engine needs for 026)
- Every play lives in the FAR half: y 7–28.8 (attacked basket at y 1.575; the press and the inbound are at the far end).
  Inbounder O4 stands at y 28.75, 0.75 m BEYOND the far endline. Only c11-3v2, c11-slow, p1 and m6-rush reach the near basket.
- Missing in ea4muq 15b62b8c: far basket at (0, 26.425) (thread 005 builds it, opt-in), Court.tsx:340 clamps player mean to y 0..14,
  near-end-only dressing (baseline boards/photographers at y −2.75). Check stands/boards clearance behind the far endline (y 28–29.5).
- Cameras: all 52 shots use `orbit` rigs with targets in the far half.

## Plan
1. Wait for the 001 bridge (`tools/gev2/learn/bridge.py <props> --mix <wav> --out <dir>`, branch claude/project-thread-76rupw) + 005 far basket.
2. Merge them here, test one play (c5-swing), then draft sheet, then full 16:9 render in the cloud (V3 if frozen and better).
3. Master → e2a-learn-masters branch claude/project-thread-7cp6w8 (e2al-026/), PR for the owner. Nothing in /mnt/project-files (storage full).

## How to run (branch base: bridge 76rupw dd456010)
```
pip install scipy; (cd template && npm ci)
ffmpeg -i template/public/e2al026/mix.final.m4a -c:a pcm_s24le /tmp/gev2_026/mix.final.wav
python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-026/e2al026.props.json --out /tmp/e026 --mix /tmp/gev2_026/mix.final.wav
bash /tmp/e026/run.sh --step 30 --force     # sheet; without --step = film; --force: Learn shots reuse plays (lint 'replay' FAIL x23 is a reel rule)
```
## Log
- 23 Dec 23:55Z: branch created from gwr4dq 75bea241; inputs checked; waiting for bridge.
- 24 Dec 00:05Z: my engine fixes: 1f67962d full-court floor canvas (FULL_FLOOR with farBasket), b060dfe7 ground.reach IndexError (p1). Sent to 001.
- 24 Dec 00:35Z: full sheet (384 frames, step 30) OK: 13 chapters, cards, captions, mistakes, takeaways, outro all drawn; floor graphics in the far half.
  Bodies: final ball errors 0-5 per play (gev2 judge WARNs on pass speed), 0 overlapping bodies. Missing: 98 shot.screen pins (bridge, 001 thread).
  Render speed 1.3-2.5 s/frame -> full film 11,515 frames about 4-6 h. Waiting for V3 freeze (~05:00Z) and pins before the full render.
- 24 Dec 00:55Z: merged bridge FINAL cadee60c (V3 engine frozen 00:30Z, pins = learnPins, shot.again so no --force, kits attack white/gold vs navy defence). Re-baked all 22 plays in V3 (final ball errors 0 in 17 of 22, max 3). Sample of 05-swing with pins OK.
  Voice and captions never name a team colour (checked). FULL RENDER started 01:00Z: bash /tmp/e026/run.sh (resumes from /tmp/e026/video.mp4.frames if cut; if /tmp is lost, rerun bridge then run.sh).
- 24 Dec 07:25Z: FULL RENDER DONE (11,515 fr, 6:23.83). Muxed without -shortest (apad, -t 383.8333): −14.9 LUFS, TP −1.5, 0 black, freezes only intro card + outro logo.
  DELIVERED: e2a-learn-masters branch claude/project-thread-7cp6w8 (base gjv0re), e2al-026/E2AL-026_Breaking-a-1-2-2-Full-Court-Press_16x9_1080p_master_V3-GEV2.mp4,
  sha256 e074bf40…fd04 (fresh-clone verified), PR #6 for the owner. UNPUBLISHED.
