# E2A Playbook Engine — `e2a.playbook/v1` (V004, WS07)

One **playbook** = one set (roster, roles, start spots) and its **branches**: the same set with a different offensive or
defensive read. Every branch compiles to ONE play in the existing engine format (`template/src/tactical/play.ts`), so the
current pipeline (Tactical3D / E2ALearn, `template/scripts/test-play.mts`) renders and validates it with no engine change.

Status of every playbook: **REVIEW_REQUIRED (coach)**. A validator PASS is not coach or owner approval.

## Files
| Path | What |
|---|---|
| `schema.py` / `playbook.schema.json` | JSON Schema + semantic checks (`validate_playbook(pb) -> [errors]`) |
| `compiler.py` | playbook → engine play (`compile_branch`), → one-shot E2ALearn props (`compile_props`: camera hints + annotations) |
| `importer.py` | engine play(s) or `props.json:playId` → playbook (lossless; `roundtrip_diff`) |
| `pb_annotations.py` | annotations → existing ov3 overlays (direct types, aliases, `teach_overlays.py` presets) |
| `diagram.py` | branch → 2D SVG through `docs/e2a-learn/pilot-resources/court_svg.py` (imported, unmodified) |
| `build_library.py` | writes `playbook/*.playbook.json` + `playbook/catalog.json` (12 concepts, 23 branches) |
| `validate.py` | schema → compile → test-play.mts → round trip → diagrams; `playbook/VALIDATION.json` |
| `tests/test_playbook.py` | 66 tests (schema, 25 invalid inputs, compile, build-play.mts parity, round trip, branches, timing, engine, SVG) |

## Format (summary)
```jsonc
{"schema": "e2a.playbook/v1", "id": "zoom", "name": "Zoom action", "status": "REVIEW_REQUIRED (coach)",
 "court": {"type": "half", "units": "m", "frame": "engine", "coach_x_sign": 1},   // engine metres, rim (0, 1.575)
 "players": [{"id": "O1", "team": "O", "role": "..."}, ...],
 "default_branch": "A",
 "branches": [{
   "id": "A", "play_id": "pb-zoom-a-under", "label": "...", "read": {"by": "defense", "cue": "...", "answer": "..."},
   "duration": 6.2, "guards": {"X2": "O2"}, "roles": {...}, "start": {"O2": [5.2, 1.3]},
   "movements": {"O2": [{"kind": "cut", "t0": 1.2, "via": [[4.9, 3.4]], "to": [3.6, 7.9], "speed": 5.0}]},
        // or {"kind": ..., "points": [[t, x, y], ...]} (explicit) or {"kind": "hold", "t1": t}
        // high-level legs are timed exactly like template/scripts/build-play.mts (tested against it)
   "ball": [{"type": "hold|dribble|pass|handoff|shot|layup|rebound", ...engine fields}],
   "screens": [{"screener": "O4", "target": "X2", "user": "O2", "from": 1.45, "to": 2.4, "angle_deg": null, "kind": "pin_down"}],
   "coverages": [{"type": "under|drop|blitz|switch|...", "defender": "X2", "vs": "O2", "from": 2.35, "to": 3.7}],
   "cues": {"X1": [{"type": "stance", "from": 0, "to": 6.2, "face": "O1"}]},   // other engine body actions
   "phases": [{"id": "p1", "name": "Pin-down", "from": 0, "to": 2.4}], "marks": {...},
   "claims": [{"type": "open", "player": "O2", "at": "release", "min": 1.8, "says": "..."}],  // test-play.mts claims
   "camera": [{"t": 0, "preset": "overview|broadcast|high|tight|baseline|wing", "target": "O2"}],
   "annotations": [{"type": "screen|ring|route|passDash|...|arrow|highlight|label", "from": 1.3, "to": 2.6, ...},
                   {"type": "preset", "name": "drop|blitz|help|closeout|transition", "roles": {...}}],
   "engine": {...}   // engine flags passed through (realism, kits, zone, inbound, ...)
 }, {"id": "B", "inherits": "A", "diverge_at": 2.3, "diverge_player": {"O2": 3.6}, ...only what changes...}]}
```
`inherits` + `diverge_at`: B keeps A's set up to T (movements, ball, screens, cues, marks, phases, claims), then its
own read. `diverge_player` gives one player a later split time.

## Commands
```bash
python3 tools/playbook/build_library.py                      # regenerate playbook/*.playbook.json
python3 tools/playbook/validate.py --report playbook/VALIDATION.json   # full check (needs node + template/node_modules)
python3 tools/playbook/schema.py playbook/zoom.playbook.json
python3 tools/playbook/compiler.py playbook/zoom.playbook.json --props --out-dir /tmp/out
python3 tools/playbook/importer.py --id x --name X template/tactical/plays/ram-a-drop.json --out /tmp/x.playbook.json
python3 tools/playbook/diagram.py playbook/*.playbook.json   # playbook/diagrams/*.svg
python3 -m pytest -q tools/playbook/tests
```

## Library (playbook/)
Imported (lossless, round trip EXACT): Spain PnR, Hammer, Elevator, Ram, Ghost, Horns (defensive reads), Stagger, Floppy,
Iverson, Chicago. **Miami**: imported from E2AL-050 "handoff into a second pick and roll" / "handoff counter" — the source
never says "Miami" (name = REVIEW_REQUIRED (coach)); branch A carries one documented ball-timing correction because the
source play fails test-play.mts (ball 16.8 m/s at a 0.05 s pick-up). **Zoom**: authored here (pin-down into a handoff,
branch B inherits A), generic coaching knowledge, not live-verified: REVIEW_REQUIRED (coach).
Reads, coverages and names in the playbooks are library metadata written for V004, not owner-approved content.

## Known limits
- Diagrams use `coach_x_sign` (-1 for Learn plays authored in the coach frame); older plays are drawn in engine x.
- Coverages from imports are inferred/curated labels (no engine effect); defensive reactions live in the tracks.
- Importer movement `kind` is inferred (dribble / cut / screen_set / closeout / defend); it does not change the compile.
