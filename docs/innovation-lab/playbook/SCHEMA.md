# Lab Project 09 — Playbook to Video: board schema and path

Status: **LAB PROTOTYPE, REVIEW_REQUIRED (coach)**. A validator PASS is not coach or owner approval.

## Reuse decision (extend, don't rebuild)
The Learn thread already built the schema, compiler and an editor (branch `claude/project-thread-yavgx0`):
`tools/playbook/` (schema `e2a.playbook/v1`, compiler to the engine play format, 66 tests there) and
`interactive/court/` (offline half-court editor exporting `e2a.playbook/v1`, Playwright 29 checks).
The Lab **vendors** what the path needs, unchanged, at the same paths so a later merge is conflict-free:

| Lab path | Origin (yavgx0) | Changes |
|---|---|---|
| `tools/playbook/{schema,compiler,importer,pb_annotations}.py`, `playbook.schema.json` | same paths | none (byte-identical) |
| `interactive/playbook/src/{court.js,court.css,index.html}` | `interactive/court/src/` | export id prefix `lab-board-` (`window.E2A_ID_PREFIX`), own localStorage key, Lab title/footer |
| `interactive/playbook/build.py` | `interactive/court/build.py` | examples = Lab board exports in `examples/` |
| `interactive/playbook/tests/test_court.js` | `interactive/court/tests/test_court.js` | paths/labels only |

New in the Lab: `tools/lab/playbook/board_to_play.py` (adapter + gates), its pytest suite,
`interactive/playbook/tests/author_lab_play.js` (authors the example play with real mouse gestures and exports it).

## Schema: `e2a.playbook/v1` (what the board writes)
Full JSON Schema: `tools/playbook/playbook.schema.json`; semantic checks: `tools/playbook/schema.py`.
Coordinates: engine metres, half court, rim (0, 1.575), baseline y = 0, sidelines x = ±7.5, basket at the top of the board.

```jsonc
{"schema": "e2a.playbook/v1", "id": "lab-board-<slug>", "name": "...", "status": "REVIEW_REQUIRED (coach)",
 "court": {"type": "half", "units": "m", "frame": "engine", "coach_x_sign": 1},
 "players": [{"id": "O1", "team": "O"}, ... {"id": "X5", "team": "X"}],        // 5 attackers + 5 defenders
 "default_branch": "A",
 "branches": [{
   "id": "A", "play_id": "...", "label": "cue -> answer",
   "read": {"by": "defense", "cue": "X5 switches onto the ball", "answer": "Roll: ... layup"},   // ALTERNATIVE BRANCHES
   "duration": 5.933, "guards": {"X1": "O1"}, "roles": {...},
   "start": {"O1": [0, 8.6], ...},                                                 // POSITIONS at t = 0
   "movements": {"O5": [                                                           // MOVEMENTS = timed waypoints
       {"kind": "screen_set", "t0": 0,   "via": [[1.7, 6.4]], "to": [0.9, 7.5], "dur": 1.4},   // SCREEN (screener path)
       {"kind": "cut",        "t0": 2.0, "via": [...],        "to": [-0.5, 3.6], "dur": 1.33}], // CUT (roll)
     "O1": [{"kind": "dribble", ...}],                                             // DRIBBLE
     "X5": [{"kind": "defend",  ...}]},                                            // DEFENDERS move too
   //  also accepted: {"kind": ..., "points": [[t, x, y], ...]} (explicit timing) and {"kind": "hold", "t1": t}
   "ball": [{"type": "hold", "player": "O1", "from": 0, "to": 1.4},
            {"type": "dribble", "player": "O1", "from": 1.4, "to": 3.33},
            {"type": "pass", "from": "O1", "to": "O5", "t0": 3.73, "t1": 4.33, "style": "chest"},   // PASS (<= 1 m: handoff)
            {"type": "layup", "player": "O5", "t0": 4.68, "t1": 5.13, "make": true}],               // SHOT / LAYUP
   "screens": [{"screener": "O5", "target": "X1", "user": "O1", "from": 1.4, "to": 2.0, "kind": "other"}],
   "cues": {"X1": [{"type": "stance", "from": 0, "to": 5.9, "face": "O1"}]},
   "phases": [...], "marks": {"start": 0, "step2": 1.4, "release": 4.68, "end": 5.93},
   "claims": [],            // the board writes none: narration claims are added by a human (test-play.mts refuses claims without `says`)
   "camera": [{"t": 0, "preset": "overview"}], "annotations": [...]}],
 "meta": {"court": {"version": 1, "doc": {...}}}}                                  // editor model: exact re-import
```
Board editor model (in `meta.court.doc`): steps = keyframes; an arrow drawn at step k is the move to step k+1. Export
rules (editor): rest-to-rest legs, a step is stretched if a move would exceed 4.6 m/s average or 14 m/s² (reported
in the status line), screener holds 0.6 s, pass flight = distance / 9 m/s (6–14 m/s), shot gather 0.35 s.

## Adapter: `tools/lab/playbook/board_to_play.py`
```bash
python3 -I tools/lab/playbook/board_to_play.py <board.playbook.json> --out-dir /tmp/out [--install] [--report r.json]
```
Per branch → one canonical engine play (format of `template/tactical/plays/*.json`, sampler `template/src/tactical/play.ts`):
1. schema + semantics (`schema.py`); 2. compile (`compiler.compile_branch`), id `lab-board-<slug>-<branch>`,
   **x mirrored by default** (see limits); 3. structural checks: track times strictly increasing and covering
   [0, duration], all 10 tracks, ball events contiguous, ball-owner continuity (a pass starts from the holder, the
   receiver holds next, receivers are attackers, nothing after a shot but a rebound), marks in range;
4. engine dump (`dump-play-frames.mts`, 60 Hz) → speed/acceleration gate; 5. `test-play.mts` (generic physics +
   claims) and `tools/lab/run_ball_suite.py --plays <file>` (base + Lab ball rules). Exit 0 only if all pass.
`--install` copies passing plays to `template/tactical/plays/` and refuses to overwrite an existing file.

Then 3D: `python3 -I tools/lab/gen_brand3d_props.py <brand.json> <crest> props.json --play <lab-board id>` and
`flock /tmp/lab/render.lock npx remotion still ... LabBrand3D --props=props.json ...`.

## Honest limits
- **Board trajectories are not human motion.** Legs are smoothstep rest-to-rest splines; the v33 locomotion supplies
  gait, arms and turns at render time. Gate: speed WARN > 7 m/s, FAIL > 9 m/s (physiological). Acceleration is gated
  **relative to the approved library** (40 random library plays, 2026-12-20: tangential p90 14.3 / max 16.9 m/s², total
  p90 16.9 / max 20.1 m/s² → WARN > p90, FAIL > max) because every approved play already exceeds the ~8 m/s²
  physiological reference (reported per player as `above_human_acc_ref`). This is an engine-wide limitation, not fixed here.
- **Mirror**: the board shows +x on the right with the basket at the top; the 3D camera (yaw 0, `camera3d.ts`) shows
  engine +x on the LEFT. Unmirrored, the 3D is the mirror image of the drawing (seen in the first stills). The adapter
  mirrors x by default (`mirrored_x: true` in the play); `--engine-frame` disables it.
- No narration claims are generated; the editor animates eased paths, the compiled play is what renders.
- Coverages (switch/drop) exist only as defender paths and the branch `read`; no engine coverage graphics.
- The example play is generic coaching knowledge, not live-verified: REVIEW_REQUIRED (coach).
