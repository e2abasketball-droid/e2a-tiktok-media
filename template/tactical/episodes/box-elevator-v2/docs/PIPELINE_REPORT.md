# Box Elevator V2: pipeline improvements (permanent E2A components)

All new behaviour is **opt-in**: existing videos render byte-identical. Rollback = remove the flag / field.

| Component | Where | How to use | Rollback |
|---|---|---|---|
| Natural Pivot System | src/t3d/realism-v3-3/library33.ts | play JSON `"turnSteps": true` (v33 renderer) | drop the flag |
| Body-twist QC | scripts/qc-body-twist33.mts | `npx tsx scripts/qc-body-twist33.mts play.json [--players O5,X3] [--json out]` (twist >45° on planted feet, torso >50°, spin >7 rad/s) | n/a (tool) |
| Twist probe | scripts/_probe-twist33.mts | per-frame heading/hip/chest/feet dump for one player | n/a |
| Diagnostic previews | scripts/diag-props3d.py | multi-camera, no graphics/subtitles, render with --scale=0.5 | n/a |
| Elevator Doors V2 | src/t3d/elevator3d.tsx | ov3 `elevatorDoors` + `"v": 2`, optional `chaser`, `sepUntil`; states OPEN → CUT → CLOSE → SEPARATION computed from real positions | omit `v` (V1 leaves) |
| Flat screen indicator | src/t3d/overlays3d.tsx | ov3 `screen` + `"flat": true` | omit `flat` |
| Visual grammar (edit helpers) | tactical/episodes/_gen-box-elevator-v2-reel.py | `yel()` progressive gold arrow (route trail), `dred()` red dashed defensive trail, `doors2()`, `follow()` action-driven camera from player centroids | V1 generator untouched |
| Lag-follow chase | tactical/specs/_gen-box-elevator-v2.py | pattern for any chaser through screens | V1 spec untouched |

Pipeline used: audit → root cause probe → engine fix + QC → play regeneration + validators → diagnostic previews → graphics → edit (synthetic animatic) → ONE voice take → fit (silences only) → mix −14 LUFS → 1080p render in foreground chunks + patch → QC → delivery.
Versions: V1 commit 77f0934 (kept), V2 on branch claude/project-thread-ovsgl7.
