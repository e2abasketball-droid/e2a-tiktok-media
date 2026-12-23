# E2A Learn 16:9 -> Graphics Engine bridge

One Learn episode = the props JSON that its `_gen-<id>.py` writes for the old `E2ALearn` composition. The bridge turns it into one gev2
edit (format `learn`, 1920x1080) without touching the basketball, the timing or the audio:

| Learn props | gev2 edit |
|---|---|
| `episode.plays[k]` (play JSON, tracks) | `tools/gev2/bodies.py` -> `<id>.anim.json` (new bodies and ball); the play itself goes unchanged into `shot.play` |
| `episode.shots[i].at` | slot of shot i starts on frame `round(at * fps)` (as E2ALearn): graphics, captions and the mix stay frame-locked |
| `shots[i].remap` | `shot.time` (same meaning: clip seconds -> play seconds) |
| `shots[i].camera` | `shot.camera` unchanged (gev2 cameras use the keys of `src/t3d/camera3d.ts`) |
| `shots[i].ov3` | ONE floor item `learnOv3` per shot with all ov3 items (`template/src/gev2/learn/ov3.ts`), floor light, follows the drawn bodies |
| `learn[]` | ONE layer `learn` (`template/src/gev2/learn/LearnLayer.tsx` = the 2D layer of E2ALearn, SYS-4/5 + caption pos) |
| final mix | muxed unchanged after the export (`run.sh`); the voice is never regenerated |

```bash
pip install scipy; (cd template && npm ci)
python3 tools/gev2/learn/bridge.py <props.json> --out /tmp/eNNN --mix <mix.wav> [--shots a,b | --span 94-130] [--frames N]
/tmp/eNNN/run.sh --step 30      # sheet (one picture per second); then without --step = the film; then master.mp4 = film + original mix
```
`bridge.md` in the output lists every ov3 type with mapped yes/no and the `shot.screen` items not mapped. A missing type = one `case` in
`ov3.ts` (same args as the old engine) and its name in `SUPPORTED`. Measured: 1.6 s per 1920x1080 frame (tacticalV21, 4 cores, no GPU),
bodies about 35 s per play.

Known limits (first commit): `shot.screen` items (pin, title, stamp...) are not drawn yet; the floor canvas covers y -1.6..15.6 (full court
plays get `arena.farBasket` but floor graphics beyond half court are cut); `learnOv3` is counted as one graphic by the lint.
Owner rules still apply: one Nathaniel take per video, -14 LUFS, no ball sounds, nothing published without the owner.
