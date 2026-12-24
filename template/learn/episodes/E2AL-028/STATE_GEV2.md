# E2AL-028 · remake on Graphics Engine V2.1/V3 (STATE_GEV2)

Owner 23 Dec 23:38Z: remake E2A Learn 001-030 with the new graphics (one thread per video). Same lesson, same Nathaniel take
(NEVER regenerate), same tactics and V2/V3 corrections; new picture. Do not publish. Do not touch the current master.

## Sources (all in git on this branch, claude/project-thread-5q1ozu, from byabo6 3b316b88 = V2)
- `e2al028.props.json` = V3 props (V2 + SYS-7: caption learn[40] 'to' 249.982 -> 250.183). 48 shots, 15 plays, 91 learn items.
- Plays: `template/tactical/plays/e2al28-*.json` (15), generator `plays.py`, edit `_gen-e2al028.py`.
- Mix: `template/public/e2al028/mix.final.m4a` = AAC stream copied from the V3 master (= V2 audio, md5 b406bb5c…),
  358.972 s, mono 48 kHz, -14.5 LUFS, TP -1.1. Decode for the bridge:
  `ffmpeg -i mix.final.m4a -c:a pcm_s24le -ar 48000 mix.final.wav` (wav sha256 59a1e40b…). Final mux: copy the AAC stream.
- Current master (do not replace): e2a-learn-masters `e2al-028/E2AL-028_Post-Defense-and-Double-Teams_16x9_1080p_master_V3.mp4`,
  sha256 eaccc7ca…fc12, 10,770 frames @30, 359.000 s.

## Bridge
Thread Learn 001: `python3 tools/gev2/learn/bridge.py <props.json> --mix <mix.wav> --out <dir>`, branch claude/project-thread-76rupw
(base ea4muq). Doc /mnt/project-files/E2A_LEARN/BRIDGE_GEV2.md. Input = this props JSON unchanged.

## Chapters (master time, s)
- 0.00-5.26 intro POST DEFENSE AND DOUBLE TEAMS
- 10.65-13.15 chapter INTRODUCTION
- 29.93-32.43 chapter PREVENTING DEEP POST POSITION
- 53.83-56.33 chapter DEFENDING BEHIND THE POST
- 78.25-80.75 chapter THREE-QUARTER DENIAL
- 104.67-107.17 chapter FULL-FRONT DENIAL
- 131.09-133.59 chapter DEFENDING THE POST ENTRY PASS
- 149.25-151.75 chapter DEFENDING BASELINE AND MIDDLE MOVES
- 176.30-178.80 chapter DIGGING AND RECOVERING
- 198.95-201.45 chapter DOUBLE-TEAMING FROM THE BASELINE
- 223.26-225.76 chapter DOUBLE-TEAMING FROM THE PERIMETER
- 245.11-247.61 chapter DEFENSIVE ROTATIONS AFTER THE DOUBLE TEAM
- 280.62-283.12 chapter COMMON MISTAKES
- 333.09-335.59 chapter KEY TAKEAWAYS
- 353.89-358.97 outro 

## Shots (at, id, play)
- 0.00 00-open dbl-base
- 10.65 01-catch m-deep
- 18.58 01-good deep
- 24.28 01-double dbl-perim
- 29.93 02-meet deep
- 42.47 02-contact deep
- 49.14 02-higher deep
- 53.83 03-behind behind
- 66.65 03-risk behind
- 72.55 03-tight behind
- 78.25 04-threeq threeq
- 91.38 04-over threeq
- 97.90 04-risk threeq
- 104.67 05-front front
- 117.71 05-help front
- 124.53 05-good front
- 127.25 05-risk m-front
- 131.09 06-entry steal
- 149.25 07-moves bmove
- 176.30 08-dig dig
- 189.80 08-where dig
- 194.32 08-back dig
- 198.95 09-trigger dbl-base
- 211.89 09-trap dbl-base
- 217.74 09-sink dbl-base
- 223.26 10-double dbl-perim
- 236.27 10-risk dbl-perim
- 241.46 10-moving dbl-perim
- 245.11 11-open dbl-base
- 253.45 11-ex7 dbl-perim
- 261.01 11-trapper dbl-perim
- 265.89 11-ex8 dbl-base
- 274.73 11-rim dbl-base
- 280.62 12-m1-bad m-deep
- 287.57 12-m1-good deep
- 292.21 12-m2-bad m-contact
- 297.09 12-m2-good threeq
- 301.65 12-m3-bad m-front
- 305.17 12-m3-good front
- 310.09 12-m4-bad m-early
- 313.25 12-m4-good dbl-perim
- 318.01 12-m5-bad m-rot
- 321.57 12-m5-good dbl-base
- 326.37 12-m6-bad m-open3
- 330.67 12-m6-good dig
- 333.09 13-table dbl-base
- 341.05 13-summary dbl-base
- 353.89 14-end dbl-base

## Plan
1. Wait for bridge commit; merge it into this branch.
2. Test: chapter 2-3 (post contact close-ups, 29.9-78 s) + a double team (199-245 s). Check post body contact, trap feet,
   ball, white subtitles, V2 frame beside the new one (light/skin lesson of V2.1).
3. Full render in the cloud (on V3 engine if frozen and better, ~05:00Z 24 Dec), mux the AAC copy, QC (frames 10,770,
   -14 LUFS, no ball bounce, framemd5 sanity, stills).
4. Push master to e2a-learn-masters branch claude/project-thread-5q1ozu, e2al-028/, PR for owner (removes V3 only if approved).

## Log
- 23 Dec 23:58Z: branch created, V3 props + mix in git, chapters listed. Waiting for bridge.
- 24 Dec 00:05Z: rebased branch on bridge 76rupw dd456010 (d095c6f7). Bridge fix 3f3e6735: shots re-using an earlier play get shot.again (replay lint FAIL -> WARN).
- 24 Dec 00:45Z: ov3 closeout {id,t0,t1,label} form ported (23050cfb; it threw 'no player undefined' at 270 s).
- 24 Dec ~01:00Z: full sheet (--step 30, 359 pictures, ~3 s/frame) DONE, all 48 shots render; looked at it: chapters, captions, legend, outro OK, closeout 3.5 m shown.
  Missing: pin labels (19 ov3 + 58 shot.screen) -> 001 thread. Full render waits for pins (and V3 engine freeze ~05:00Z).
  Commands: bridge -> /tmp/e28full; ./run.sh (film) -> master.mp4 = film + mix wav (re-encode AAC 320k; better: remux the AAC copy).
- 24 Dec 01:20Z merged final bridge (e5d77fc7, engine V3 frozen + pins), re-baked; full film 01:20-08:15Z (~356 min of render, resumed once with --keep).
- 24 Dec 08:20Z DELIVERED: master V4 = video + AAC copied from V3 (md5 b406bb5c), 10,769 frames, -14.5 LUFS, TP -1.1, sha256 430d69a6…d170, 357 MB.
  e2a-learn-masters branch claude/project-thread-5q1ozu, PR #10 (removes V3 MP4 on merge), sha re-checked after download. UNPUBLISHED, owner review pending.
