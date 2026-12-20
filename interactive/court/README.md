# E2A Interactive Court — MVP (V004, WS08)

One offline HTML file (`dist/e2a-court.html`, ~70 KB, no network, no dependencies) to draw a play on a FIBA half court
and export it as **`e2a.playbook/v1`**, which `tools/playbook/compiler.py` turns into an engine play that the existing
validator (`template/scripts/test-play.mts`) checks. Status: prototype, REVIEW_REQUIRED (coach). Not published.

## Build and test
```bash
python3 interactive/court/build.py                       # src/ (index.html, court.css, court.js) + library examples -> dist/
NODE_PATH=$(npm root -g) node interactive/court/tests/test_court.js [--shots DIR]   # Playwright, 29 checks
```
The test draws a play with the mouse (screen, defender move, pass, dribble drive, kick-out pass, corner three), drags a
defender, undo/redo, play/pause/speed, makes branch B (X4 stays home → drive and layup) and compares side by side,
downloads the export, then runs `tools/playbook/schema.py` → `compiler.py --props` → `test-play.mts` (both branches must
PASS), re-imports the file in a fresh page (export → import → export identical), loads a library play, checks
localStorage after reload, touch drawing on a tablet (CDP touch events), the phone layout, and 0 console errors on all three.

## Features
- Half court in the engine's metres (rim (0, 1.575), baseline y = 0, sidelines ±7.5), basket at the top; 10 players + ball.
- Tools: Move (drag any player, defenders included; the spot holds in later steps), Cut, Dribble, Pass, Screen, Shoot,
  Ball (holder at step 1), Erase. Mouse and touch (pointer events, `touch-action: none`).
- Steps = keyframes; an arrow drawn at step k defines the move to step k+1 (via points from the drawn path).
  Step time per step, timeline scrubber, play/pause, 0.25–2× speed.
- Spacing analysis (live, also during playback): nearest defender per attacker (line + metres, gold when ≥ 1.8 m),
  spacing score 0–100 (nearest-teammate spacing, minus too-close pairs < 2 m and a crowded paint), warnings for
  too-close attackers, overlapping bodies (< 0.6 m) and out of bounds (red = warnings only).
- Branches: "Branch from this step" copies the set up to the current step; Compare shows two branches side by side in sync.
  Read cue / answer per branch are exported as the branch `read`.
- Export / Import JSON (`e2a.playbook/v1`), autosave in localStorage, undo/redo (Ctrl+Z / Ctrl+Y), responsive layout.
- Library plays (Zoom, Hammer, Ram, Chicago, Floppy from `playbook/`, flattened at build time) load as editable steps.

## Export rules (what makes the compiled play engine-valid)
- Each move is a rest-to-rest leg over its step; a step is stretched on export if a move would exceed 4.6 m/s average
  (≈ 6.9 m/s peak) or 14 m/s² (reported in the status line; the drawing is not changed).
- A screener holds still 0.6 s after arriving (legal screen); his next move starts after that.
- Pass flight = distance / 9 m/s (kept inside 6–14 m/s), caught at the end of the step; ≤ 1 m becomes a handoff.
- Shot at the last step: 0.35 s gather, 1.1 s flight (layup 0.45 s within 1.5 m of the rim); `three: false` inside the arc.
- Defenders guard their number (X1 → O1); no narration claims are generated.
- `meta.court` carries the editor model, so a court export re-imports exactly. Other playbooks import as a simplified
  step view (positions sampled at movement/pass boundaries, ≤ 12 steps); branches that use `inherits` must be flattened.

## Known limits
- The editor animates with an eased path per step, not the engine spline; the compiled play is what renders.
- Pass lanes and spacing during motion are only warned about at steps; the engine validator is the real gate.
- Fonts fall back to system fonts offline (Anton/Inter if installed). No accounts, no analytics.
