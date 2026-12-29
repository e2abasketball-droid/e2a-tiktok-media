# E2AL-010 · remake on Graphics Engine V2.1/V3 — state

Thread "Rehacer Learn 010: presión 2-2-1" (owner ask 23 Dec 23:38Z: remake Learn 1-30 with the new graphics, latest version).
Base = **V7** = V6 picture (media branch claude/project-thread-fxzuuy 00b21587) + V7 audio (dropout fix, 21 Dec).
Same lesson, same voice take, same tactics and corrections; new picture only. **Never regenerate the voice. Do not publish.**

## Inputs for the Learn→GEV2 bridge (thread 001, branch claude/project-thread-76rupw)
- Props: `template/learn/episodes/E2AL-010/e2al010.props.json` (V6, 65 shots, 21 plays, 374.868 s, fps 30).
- Mix: V7 audio, NOT the m4a in git (that is V6). Get it with
  `ffmpeg -i /mnt/project-files/E2A_LEARN/E2AL-010_221_PRESS/V7/E2AL-010_The-2-2-1-Full-Court-Press_16x9_1080p_master_V7.mp4 -vn -c:a pcm_s24le mix.v7.wav`
  (48 kHz mono, -14.9 LUFS, TP -1.1).
- Command (planned by 001): `python3 tools/gev2/learn/bridge.py <props.json> --mix mix.v7.wav --out <dir>`

## What the engine must cover for 010
- Court: ALL 21 plays are `court: "full"` + `farBasket: true` (FIBA full court, press from the inbound). Second basket = opt-in by thread 005, absorbed by the bridge.
- Cameras: only `orbit` rigs (133 keys); targets reach the whole court.
- ov3 floor graphics: marker 640, ring 74, passDash 38, groupBand 18, openSpace 11, passLane 7, protect 7, route 5, deny 1.
- learn[] editorial: caption 46, badge 18, verdict 18, chapter 11, tag 11, point 10, name 2, intro, table, summary, outro, legend2, bug, progress.
- Episode flags: env cinema, athleteRenderer v33, pinV2, noSubtitles (SRT shipped separately), autoSfx off, tail 1.23 s.
- Outro: E2AL-001 standard outro voice at card+0.6 s (6:10.6) is already in the V7 mix; card time pinned in e2al010.v6.json.

## Chapters (meta.json)
0 Intro 0:00 · 1 Understanding 0:11.3 · 2 Responsibilities 0:48.3 · 3 First line 1:18.1 · 4 Sideline trap 1:43.4 ·
5 Rotations 2:15.6 · 6 Offensive solutions 2:47.0 · 7 Selective vs constant 3:31.2 · 8 Transition to half court 3:56.5 ·
9 Common mistakes 4:22.0 · 10 When to use 5:04.2 · 11 Game situations 5:26.2 · summary 5:59.8 · outro 6:10.0 · end 6:14.9

## Engine/bridge changes made here (branch claude/project-thread-xvlcml, on top of 76rupw dd456010)
- floorLayer/Court/World: full-court floor canvas FLOOR_FULL (y -1.6..29.6, 110 px/m) whenever arena.farBasket is on; markers/rings follow players in the backcourt.
- bridge.py: `shot.again` when a teaching play is shown again (lint replay rule -> WARN, as in every Learn); `court.wordSides: false` (sideline cameras saw the near apron lettering upside down).
- props/meta in this folder = V6 (the 76rupw copy was older).

## Test sheets (23-24 Dec)
- 0-48 s and 103-135 s: both baskets, markers in both halves, Learn layer (chapters, captions, tables) OK. 2.0-2.6 s/frame at 1920x1080 -> full film ~11,247 frames ~ 6-8 h on 4 cores.

## V3 (24 Dec)
- Branch reset onto the FINAL bridge 76rupw (cadee60c + 900e1c7c; V3 engine frozen 00:30Z, learnPins, pivot lock, kits whiteGold/navy). My earlier engine fixes (4e3a4560, 27c85aac, 3aa6c6bc) are superseded by equivalents in the bridge.
- Bake: `python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-010/e2al010.props.json --out /tmp/e010v3 --mix mix.v7.wav` (65/65 shots, all ov3 types mapped, 11,246 frames) then `bash /tmp/e010v3/run.sh` (resumable). Render started ~01:15Z.

## Status
- [x] V7 located, props/plays/timings inventoried (23 Dec 23:55Z)
- [x] bridge commit from thread 001 (dd456010) · [x] full-court check on GEV2 · [x] test stills · [ ] full render (V3 if frozen and better) · [ ] QC · [ ] masters PR
- [x] full render V3 (24 Dec 01:15-08:54Z) · [x] QC · [x] masters PR #16 (sha256 4b0e7cfc…dd7e verified on a fresh clone). V7 kept until owner approves.

## V10 (29 Dec, owner: no steps with the ball in the hands; last possession)
- Bodies MUST be baked with `GEV2_HOLD_FEET=both` (opt-in in tools/gev2/motion/compile.py pivot_windows): both feet planted while a
  standing holder has the ball, from 0.6 s after a catch/pick-up on the run (legal gather) once the AUTHORED path is slower than 0.6 m/s.
  `cd /home/user/br && GEV2_HOLD_FEET=both python3 tools/gev2/learn/bridge.py /tmp/e2al10/props-v.json --out /tmp/e010v10 --mix /tmp/e2al10/mix.v9.wav --jobs 4`
- Audit: `cd template && python3 learn/tools/hold_feet_audit.py 'tactical/plays/e2al10-*.json' /tmp/e010v10/anim` -> 0 (V9 bodies: 120).
- p3-man: O3 keeps a live dribble to the end; the trailer O4 keeps coming to the left wing (-2.4, 8.4) and X2 goes with him.
  broken (zone branch): O3 dribbles while the zone sets. Exporter frame reuse does not see body changes: wipe video.mp4.frames after a re-bake.
