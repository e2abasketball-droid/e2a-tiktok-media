# Reusable components (brief sec. 50) — all opt-in, defaults unchanged

| Component | Where | Use |
|---|---|---|
| `zoneLinks` ov3 | `src/t3d/zonelinks3d.tsx` | Floor lines between defenders computed from live positions (chains e.g. X1–X2, X3–X5–X4), end gaps, optional fill. Any zone / shell defence. |
| `activeRing` ov3 | same | Ring under the on-ball defender with crossfade on responsibility transfer (keys [t, id]). |
| `passDash` ov3 | same | White dashed pass line drawn progressively on the floor, removed after the catch. |
| `sideTint` ov3 | same | Discreet ball-side / weak-side tint + centre strip. |
| `play.noCeiling` | Court3D/Scene | Hides the cinema ceiling light discs (17 m) for high cameras. |
| `courtLook.logoFlip` | Court3D | Centre logo reads upright from basket-at-top cameras. |
| `calmArms`, `formation` | ported from branch 2fjqcf | Calm defensive arms; formation overlay. |
| `tools/z23_validate.py` | repo tools | Template for a zone-rules validator (shape, responsibilities, no man-to-man). |
| Camera preset | `_gen-z23-reel.py` master_cam | `fit_orbit` over all players across the whole play, yaw 0, tilt 40°, FOV 50, safe areas for title/subs. |
| Hook test builder | `episodes/z23/_gen-z23-hookB.py` | Builds a 4–5 s alternative hook from the same take and play. |

Regenerate: `python3 tactical/specs/_gen-z23.py --timing tactical/episodes/z23/timing.json` → `bash tactical/episodes/z23/_audio-z23.sh` → `_gen-z23-reel.py --words … --voice z23/mix.final.wav --out props.json` → `_render.sh props.json out.mp4 1 FROM TO` (3 chunks of ~390 frames, ~5 min each).
