# E2AL-030 The Stagger Screen — remake on Graphics Engine V2.1 / V3

Owner 23 Dec 2026 23:38Z: remake Learn 1-30 with the new graphics, one thread per video. Same lesson, same Nathaniel take,
same plays and V2 corrections; only the picture changes. Do not publish. Do not delete the current master.

## Sources (this branch = claude/project-thread-vof266)
- Base: engine branch `claude/project-thread-ea4muq` 15b62b8c (V2.1).
- Episode files, 14 plays `e2al30-*` and `public/e2al030/` checked out from **V2** `claude/project-thread-4fogi0` d49258df.
  GOTCHA: ea4muq carries the **V1** 030 plays/props (all 14 plays differ). Always use the V2 files of this branch.
- V2 changes in `CHANGES_V2.md` (C-030-1..3, SYS-1..7). The 2D overlay fixes of V2 (caption bottom 112, MiniCourt
  numbers >= 18 px, sub-line 700) live in E2ALearn.tsx on the 017 lineage, not in ea4muq: check the bridge's overlay.

## Audio (0 credits)
The V2 master audio = the V1 mix. Rebuilt from the committed take (`public/e2al030/take-raw.mp3`, Nathaniel, gen
jiQIjnlpOwhSvwA0uf9N, NEVER regenerate) and the committed `music.mp3`:
```
cd template && python3 learn/episodes/E2AL-030/_voice.py
python3 scripts/voice-dynamics.py --voice public/e2al030/voice.wav --words learn/episodes/E2AL-030/e2al030.fit.words.json \
  --curve learn/episodes/E2AL-030/curve.json --out public/e2al030/voice.mix.wav --preserve --music-gain 2.0 \
  --music public/e2al030/music.mp3 --mix-out public/e2al030/mix.wav --mix-lufs -14 --duration 418.202 --report /tmp/vd.json
ffmpeg -y -i public/e2al030/mix.wav -af "volume=1.4dB,aresample=192000,alimiter=limit=-2.3dB:level=disabled:attack=1:release=80:asc=1,aresample=48000" -c:a pcm_s24le public/e2al030/mix.final.wav
```
Check 23 Dec: voice-fit identical (git clean), voice-dynamics report identical to the committed one, mix.final -14.3 LUFS,
peak -2.3 dBFS. Do NOT regenerate music.mp3 (skip that line of `_audio.sh`). Final mux: `_final.sh` audio chain
(+0.8 dB, oversampled limiter 0.70, AAC 320k) -> about -14.4 LUFS, TP -2.5.

## Timeline (418.202 s, 30 fps, 12,547 frames)
| # | at (s) | chapter |
|---|---|---|
| 1 | 4.0 | THE STAGGER SCREEN (intro card 0-4 s) |
| 2 | 23.9 | UNDERSTANDING THE STAGGER |
| 3 | 46.5 | INITIAL OFFENSIVE SPACING |
| 4 | 74.2 | THE FIRST SCREENER |
| 5 | 93.6 | THE SECOND SCREENER |
| 6 | 110.7 | TIMING AND SCREEN ANGLES |
| 7 | 141.4 | READING THE DEFENDER |
| 8 | 172.6 | THE STRAIGHT CUT |
| 9 | 191.4 | THE CURL CUT |
| 10 | 220.5 | THE FADE CUT |
| 11 | 243.1 | REJECTING THE SCREENS |
| 12 | 265.4 | COUNTERS AGAINST SWITCHING |
| 13 | 291.8 | SECONDARY ACTIONS |
| 14 | 321.0 | COMMON MISTAKES (6 mistakes + fixes) |
| 15 | 393.8 | KEY TAKEAWAYS |
| outro | 411.1 | E2A Learn. More than a game. (end card) |

60 shots (props `episode.shots`, each with at / play / remap / camera orbit / ov3), 114 overlay items (`learn[]`:
53 captions, 15 chapters, 15 tags, 12 verdicts, summary, diagram, outro...). Shots per play: straight 30, curl2 5,
fade 5, toplock 4, slip 4, pnr 4, curl1/mismatch/m-close/m-angle/m-moving/m-early/m-blind/m-force 1 each.

## Render plan
Bridge from the Learn 001 thread: `python3 tools/gev2/learn/bridge.py <props.json> --mix <mix.final.wav> --out <dir>`
(branch claude/project-thread-76rupw; doc /mnt/project-files/E2A_LEARN/BRIDGE_GEV2.md). Input = `e2al030.props.json` of
this branch. Full render in the cloud, one render at a time; on V3 if it is frozen and better. Output and chunks in /tmp,
never in /mnt/project-files. Master -> e2a-learn-masters branch claude/project-thread-vof266 (`e2al-030/`) + PR.

## State 24 Dec ~01:20Z
- Bridge b96a1322 merged (7447ad97). `bridge.py e2al030.props.json --out /tmp/e030 --mix public/e2al030/mix.final.wav --jobs 3`
  = 5 min: 60/60 shots, every ov3 type mapped (marker 590, screen 95, ring 58, passDash 32, route 16, floorText 5, defSep 5,
  glow 3, blocked 2), 114 learn items. 12,546 frames.
- Exporter OOM (node 8 GB) on the full edit, fixed in timeline.ts signatures() (cbacde02, told the 001 thread).
- Sheet `/tmp/e030/run.sh --step 30` (one picture per second, ~2.6 s per picture): reviewed, no regression found. Lint WARNs
  only (replays of the same play = approved lesson; 6 replays faster than half speed, same remap as V2). Caption that starts
  1-3 s before a chapter card ends shows through it (172.6, 220.5, 321.0): same data as V2, not new.
- 24 Dec 01:05Z: V3 (bridge cadee60c, merged 652f5004), bodies rebaked (fewer overlapping-body frames and ball errors than V2.1, see /tmp/gev2-030/bridge3.log), full render started (setsid, resumable).
- NEXT: full film `bash /tmp/e030/run.sh` (no --step; ~1.6 s/frame = ~5.6 h; resumable, pictures kept in
  /tmp/e030/video.mp4.frames) on V3 if frozen and better, else V2.1; then `bash learn/episodes/E2AL-030/_gev2_final.sh
  /tmp/e030/video.mp4 /tmp/e030/E2AL-030_STAGGER_SCREEN_GEV2.mp4` (the mux in run.sh skips the TP limiter: do not use its master.mp4).

## Bodies baseline on V2.1 (tools/gev2/bodies.py, about 50 s per play)
See `GEV2_BODIES.md` (written from /tmp/gev2-030/bodies.log).

## Rules to keep
Nathaniel take only; no ball-bounce sound; minimal white subtitles; -14 LUFS / TP <= -1; one screen one focus (no split
screen); off-ball spacing rules (corners occupied); outro = existing 030 outro (standard 001 outro only if it breaks).

## DELIVERED 24 Dec ~09:55Z (unpublished)
- Full V3 render 12,546 frames (312 min of render time; the process dies when the session idles: keep the turn alive or resume,
  frames are kept). `_gev2_final.sh` -> 418.2 s, 450 MB, -14.4 LUFS, peak -2.5, 0 black, freeze only on the end card.
- sha256 fdb9e23303883a6ee8fa59612f7bf74547a0761763c00d319d74289a73aa4917 (verified on a fresh LFS download).
- e2a-learn-masters branch claude/project-thread-vof266, PR #21 into claude/project-thread-gjv0re (owner to approve).
