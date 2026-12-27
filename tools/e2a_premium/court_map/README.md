# Court map — "the court becomes the destination" (painted-line cartography on real footage)

First used in E2A × OSE Spain Team Tours **V007** (27 Dec 2026, delivered unpublished). Real court lines extend from the painted
restricted-area arc into a real coastline, then an air-route arc lands on a real city. Everything is drawn **in the court plane**
and projected per frame, so it stays painted on the floor, players occlude it, and it never slides.

## Pipeline
| Step | File | What it does |
|---|---|---|
| Coastline | `iberia.py` | Natural Earth admin-0 (public domain) ESP+PRT(+GIB) union → exterior coast only (no borders, islands, labels), LAEA lat0 40 lon0 −3.5. `E2A_NE_RES=50m` (default) or `10m`. Output `data/iberia_coast_ne{50m,10m}.json`. |
| Placement | `mapgeo.py`, `variants.py` | **Similarity only** (scale + rotation + translation). The two coast land ends at the France junction (Bidasoa, Portbou) are put on two points of the real arc; the arc between them closes the outline. `place(delta, stubs, beta)` → outline, BCN, P1/P2, km per metre. |
| Court geometry | `court.py`, `court_geom.py` | FIBA half-court model; joint chamfer fit of the **real painted arc** over several frames (this gym: r 1.2202 m, centre y 1.5668 m → `data/court_geom.json`). |
| Tracking | `track_court.py`, `retrack_window.py`, `local_fix.py` | Per-frame homography (KLT + chamfer to the lines), re-registration with the measured arc, then a local image-space translation + scale ("glue") from normal offsets of the arc and lane line, Savitzky–Golay smoothed. V007 residual: arc median 0.99 px, lane 0.48 px, junction ±1–2 px (3.9 px max in a fast pan). |
| Occlusion | `clean_floor.py` + `court_map_fx.tight_matte` | Guided-filter person matte (tight, no halo) **max** a clean-floor occluder (temporal median of the rectified floor, people masked) that catches shoes the segmenter misses. |
| Painting | `court_map_fx.py` | `CourtMap(outline, split, bcn, route_ctrl, line_w=0.05, route_w=0.055, dot_r=0.08)` and `paint(frame, H, cm, roi, state, matte, line_rgb, orange, motion=…)`: SDF anti-aliased strokes with physical width (distance on the floor via the inverse homography + KD-tree), strokes grow from both ends toward the split, colour sampled from the real lines + grain, orange × local floor shading, motion blur = camera motion. |
| Tests | `render_tests.py` | Timeline `TL` (outline 0.9 s ease-sine, route 0.57 s ease-out landing on a music accent, 3-frame dot pop, one 0.45 s pulse), route designed **on screen** at the landing frame and back-projected to the floor (enters from the side, lands exactly on the city). |

## Rules learned
- Use 1:50m data for a map ~2–3 m wide on the floor (≈ 3 cm on a phone): 1:10m is too jagged. Check the deviation against 1:10m
  (V007: Hausdorff 13.8 km ≈ 3 cm on the floor < line width).
- Measure the real arc; the FIBA model was 2–3 px off. A painted line that "floats" off a real line is the first thing people notice.
- Keep the whole shape inside one painted area (the key): crossing a real line reads as noise (variant B), tiny extensions read as
  kinks (variant C).
- The route must not imply an origin country: enter from a side or the top, never from a named place.
- No glow, fill, shadow, label, arrow or icon: the effect sells because it looks painted.

Data: `data/placement_A.json` (V007 placement + timing), `data/example_glue_G4382.json` (glue parameters of the V007 shot).
Paths under `/tmp/...` in the scripts are the ephemeral work dirs; `v6fx` lives in `produccion/ose-spain-team-tours/v6/scripts/`.
