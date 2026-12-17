# Shuffle Cut V2: reusable improvements

Everything below is opt-in: earlier approved episodes render exactly as before (no default changed).

| Component | Where | How to use |
|---|---|---|
| `motionTune.capLeg` (ground-phase leg reach cap) | `src/t3d/realism-v3-3/motion33.ts` (capDrop in bodyAt0) | add `"motionTune": {"capLeg": 0.93}` to a play JSON. Applies only on the ground (air phases keep 0.955). Shortens the overreach frames at push-off from 2 frames to 1. `capSupport` also exists but made the landing worse here: leave it unset |
| Decelerating landing spot | `tactical/specs/_gen-shuffle-v2.py` (spot `LD`) | end the finisher's track with two slowing steps to a spot clear of the ball's fall line instead of stopping on the landing point (V1 stopped dead; a spot under the rim put the falling ball into the body) |
| Selective depth of field screen item | `src/t3d/Tactical3D.tsx`, ScreenItem `{type: 'dof', player, band, amount, from, to}` | blurs the frame outside a horizontal band around the player's projected height, with fade in/out. Subtle (amount 2-3 px); never used to hide motion |
| Narration-locked edit generator | `tactical/episodes/_gen-shuffle-v2.py` | every cut, remap key, overlay and title is placed from word times (`Lw(line, i, shot)`), and every claim overlay is clipped to a validated truth window with `gate()`. `--hook A|B` builds alternative openings from the same edit |
| Camera rigs A-F | top of `_gen-shuffle-v2.py` | low action, broadcast (cut side), cutter follow (`fol(ids, z, lead)`), tactical overhead, finishing, replay |
| Camera sweep helper | approach documented here | sweep orbit parameters and score each candidate with `scripts/frame-fit.mts --ids <players> --shots <shot>`, keep the camera with the fewest flagged frames for the players the shot is about |
| Diagnostic cameras `half2`, `screen` | `tools/motion/diag_episode.py` | fixed 16:9 full-play diagnostic (all ten players) and a close fixed view of the screen area, no graphics, real time then x0.5 |
| Voice script with tags + inserted gaps | `tactical/episodes/shuffle-v2/script.json`, `_voice-shuffle-v2.py` | one take of the approved narrator, Scribe word times, pauses inserted by editing (GAPS), never by a new take |
| Blender blocking scene from a validated play | `tools/blender/iq_scene_from_play.py` | `python -I tools/blender/iq_scene_from_play.py --frames <dump> --out scene.blend --offset 0.6` (needs bpy) |
