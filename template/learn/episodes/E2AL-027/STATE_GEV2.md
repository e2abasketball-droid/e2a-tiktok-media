# E2AL-027 The Floppy Action · remake on the new graphics engine (state)

Thread "Rehacer Learn 027: Floppy Action" (23 Dec 2026). Branch: claude/project-thread-zxki8i (from V2 590aa51b, branch 5wtubo).
Code base since 24 Dec: this branch = bridge branch 76rupw + ov3 ports screenTag/wall (template/src/gev2/learn/ov3.ts) + this episode folder copied from 5wtubo 590aa51b.
Goal: same lesson, same voice take, same plays and V2 corrections; NEW picture (Graphics Engine V2.1 / V3) through the
shared Learn bridge of the E2AL-001 thread (tools/gev2/learn/bridge.py, media branch claude/project-thread-76rupw).
Nothing published. Voice NEVER regenerated.

## Inputs for the bridge (ready)
- props: template/learn/episodes/E2AL-027/e2al027.props.json (56 shots, 14 plays, learn[] 95 overlays). Duration 369.583 s (11,088 fr @30).
- mix: template/public/e2al027/mix.final.wav (gitignored). Rebuild, 0 credits, ~1 min, from template/:
  1. python3 learn/episodes/E2AL-027/_voice.py
  2. voice-dynamics + limiter lines of _audio.sh (skip the e2a_music.py line: music.mp3 is committed)
  Verified 23 Dec: voice-dynamics report identical to the committed one; -14.3 LUFS = V1/V2 master audio.
- Outro: 027 was clean in the 16 Dec clipped-word audit; outro standard not needed.

## Chapters
| n | at | title | sub |
|---|---|---|---|
| 1 | 0:10.31 | INTRODUCTION | Offense against man-to-man |
| 2 | 0:36.43 | UNDERSTANDING THE FLOPPY | A crowd of bodies. Two choices. |
| 3 | 0:59.77 | INITIAL ALIGNMENT | Every example starts here. |
| 4 | 1:20.87 | SINGLE-SCREEN SIDE | Example 1 · the single |
| 5 | 1:46.89 | DOUBLE-SCREEN SIDE | Example 2 · the double |
| 6 | 2:11.43 | READING THE DEFENDER | His defender decides the cut. |
| 7 | 2:40.53 | STRAIGHT CUT | He is late: pop to the wing. |
| 8 | 2:57.04 | CURL CUT | He chases: curl to the rim. |
| 9 | 3:23.53 | FADE CUT | He cheats under: fade. |
| 10 | 3:48.84 | BACKDOOR COUNTER | He locks the top: back to the rim. |
| 11 | 4:11.32 | SECONDARY OPTIONS | The first option is gone. Keep playing. |
| 12 | 4:40.27 | COMMON MISTAKES | Mistake → solution |
| 13 | 5:45.19 | KEY TAKEAWAYS | Read. Cut. Take what he gives you. |

## Plays used (shots per play)
- curl: 11
- double: 10
- single: 13
- fade: 7
- bd: 6
- switch: 1
- pop: 1
- m-early: 1
- m-angle: 1
- m-far: 1
- m-predet: 1
- m-orient: 1
- m-force: 1
- extra: 1

## Rules to keep
White minimal subtitles, one screen one focus (no split), -14 LUFS / TP <= -1, no ball-bounce sound, off-ball spacing
rules (corners filled), V2 fixes (pass apex cap with kept catch, backdoor arc 3.4, O2 3-sec fix, mistake #2 timing).

## Next
- Wait for bridge commit (76rupw) -> test render 2-3 chapters -> full render on V3 if frozen and better (~05:00Z 24 Dec), else V2.1.
- Master -> e2a-learn-masters own branch e2al-027/, PR for E2A. Keep masters out of /mnt/project-files.

## 24 Dec 01:10Z
- Merged bridge final cadee60c (V3 engine frozen e1632b5a). Full bridge: 56/56 shots, all ov3 types mapped, kits default (attack whiteGold, defence navy).
- Full render: `python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-027/e2al027.props.json --out /tmp/e027f --mix <mix.final.wav>` then `/tmp/e027f/run.sh` (resumable; ~1.55 s/frame, 11,087 fr ≈ 4.8 h on 4 cores).

## 24 Dec 08:40Z DELIVERED (unpublished)
- Master V3 rendered on V3 frozen engine: 11,087 fr, 369.57 s, 394 MB, -14.3 LUFS, TP -1.7, 0 black/freeze/silence, joins OK.
- e2a-learn-masters branch claude/project-thread-zxki8i commit 6a77810, PR #13 into claude/project-thread-gjv0re. sha256 64063e35...0c3 verified by fresh clone + lfs pull.
- Render was resumed 3 times (2 h background limit); exporter resumes from its frames.
