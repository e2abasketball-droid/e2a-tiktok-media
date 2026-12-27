# E2A premium compositing components (V003)

Reusable, footage-agnostic building blocks for real-footage campaign reels (E2A and client work).
Pure numpy / PIL / OpenCV (+ ultralytics for mattes). No footage is stored in this repository.

| File | What it does | Typical use |
|---|---|---|
| `mattes3.py` | YOLO11-seg person + ball mattes per frame, refined with a guided filter; also writes per-frame boxes (JSON) | text behind people, ball occlusion, rings under players, subtitle placement that avoids bodies |
| `track3.py` | planar tracker: KLT features + RANSAC homography per frame, people excluded with the mattes, light temporal smoothing | floor paint (HOME COURT, SPAIN, TRAIN), wall graphics (logo rising from a wall line) |
| `e2afx.py` | type helpers (tracked letters, rise-from-line reveal, shadows), `quad()` / `plane_warp()` to put any RGBA graphic on a tracked plane, `paint()` blend that keeps parquet grain, `occlude()`, `sweep_mask()` (reveal that follows a real ball), dashed paths, floor ellipses | every integrated graphic of V003 |

Techniques proven in V003 (see `../gfx3.py`):
- **Ball reveal**: the real ball trajectory (YOLO boxes, linear fit) drives a soft horizontal reveal; the ball matte keeps the ball in front of the type.
- **Floor paint**: graphic warped onto a quad placed in a reference frame, mapped through the per-frame homography, blended with `paint()` so wood grain and light survive; players occlude it.
- **Wall line reveal**: a gold line tracked on the grey/black wall join; the logo rises out of the line (masked above it).
- **Type beside people**: on static interviews the words sit in a column on the wall with the first letters tucked behind the arm (full occlusion behind a torso made the words unreadable).
- **Overlapping transitions** (V003B, `../preroll3.py`): incoming pre-roll frames with the same grade allow an architectural wipe from a tracked wall line, an object wipe from player silhouettes and a soft dissolve.

Tested limits: fast pans with motion blur track poorly (use screen-space depth type there); wide titles fully behind a torso lose legibility; the 4% push-in is the maximum on native 1080 sources.
