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

## Log
- 23 Dec 23:55Z: branch created from gwr4dq 75bea241; inputs checked; waiting for bridge.
