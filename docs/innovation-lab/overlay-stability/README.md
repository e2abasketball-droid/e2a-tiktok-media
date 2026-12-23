# Overlay Stability Engine (Innovation Lab, Project 04, 2026-12-20)

The owner saw the highlight circle on the **left-side attacker** flicker in "The Last Man". This page gives the root cause
(**verified**, reproduced with renders), the fix (opt-in), and the regression tools.

## 1. What the delivered masters show (measured)

Measured with `tools/lab/qc/overlay_flicker.py track` on the delivered CLEAN mp4s (read only). The expected ring position
comes from the engine's own camera and remap math (`template/scripts/lab/overlay-ring-track.mts`). Coverage is measured
in the projected ring annulus. "Steady" means frames where the scripted alpha is about 1, so the ring must be fully drawn.

| Video | Marker | Where | Missing in steady frames | Pattern |
|---|---|---|---|---|
| V001 | O3 white ring (left wing) | shot s2, 13.57–15.0 s | 26 / 370 (7 %) | drawn in only **1 of every 4 frames** (f411, 415, 419 …) |
| V002 | O3 white ring (left wing) | **hook h1, 3.33–8.25 s** | 126 / 326 (39 %) | 1 of every 4 frames for about 5 s |
| V002 | O3 white ring | shot s2, 16.77–17.9 s | (included above) | 1 of every 4 frames |
| V002 | X3 coral "too early" ring | shot w1, 19.77–20.0 s | 7 frames | ring missing in **all** frames for 0.23 s, then back |
| both | X4 cyan, X3 gold, O4 white, O2 white | entire reel | 0 | clean (shot-cut fade/regrow only, scripted) |

So the flicker is O3, the left-wing attacker (weak side = left of the screen, see V001 `MAPA_JUGADORES.md`). The existing
QC `qc-floor-flicker` reported 0, because it looks at global gold-pixel jitter, not at each marker.

## 2. Root cause (VERIFIED)

This is **not z-fighting, not opacity math and not camera or anchor jumps.** The cause is React reconciliation by array
index, combined with render-tab history:

1. `Overlays3D` (`template/src/t3d/overlays3d.tsx`) renders `items.map((o, i) => … key={i})`. The key is the overlay's
   **index in the list of overlays live at that frame**.
2. In The Last Man, the white ring on O3 is authored **before** the dashed pass routes in `ov3`, but it starts **later**.
   When the ring starts, it takes index 3, which a plain `route` (O2's potential pass) held one frame earlier. React keeps
   the route's `<group>` and its unkeyed `<mesh geometry={ribbon…}>` children, and reconciles the ring *into* them. The
   reused meshes draw nothing. They stay broken while that browser tab keeps the element.
3. Remotion renders with N tabs (`--concurrency 4` in `_render-lm.sh`), and each tab has its own history (each tab jumps
   4 frames). A tab whose previous frame had the route in that slot breaks. A tab whose previous frame had nothing there
   mounts the ring fresh and draws it. The result is a ring visible in 1 frame of every 4. In V002 w1 the coral ring
   *moves down* into a slot that a route held in every tab (4 routes end at 1.75 s), so all tabs break until the slot is
   remounted.
4. A single `remotion still` always loads a fresh page, so **every still is correct**. That is why still-based QC never
   saw it.

Proof (renders done in this session, `--gl=swangle`, frames of the V001 plates, same props as delivered: the regenerated
`plates-meta` is identical to the delivered one):
- `remotion still` f411 and f412: ring present in both.
- Sequence render with 1 tab, frames 404–412 (history includes the route in slot 3): **ring missing in 407–412**.
- The same frames rendered from 407 (no history): ring present.
- The same 404–412 render with the fix (`stableOverlays: true`): ring present. Frames 408–412 are **bit-identical** to the
  history-free render, and frames 404–406 (before the change) are bit-identical to the current engine.
- V002 hook, frames 96–111, rendered with `--concurrency=4` as in production. Current engine: the O3 ring is drawn only in
  f107, the same frame pattern as the delivered master. With the fix: drawn in every frame (flicker tool: 7/8 steady frames
  missing → 0).
- Static audit (`overlay_key_audit.py`, section 4) predicts exactly the 4 measured defects (V001 s2 O3; V002 h1 O3, s2 O3,
  w1 X3). The two "unknown" hand-overs it lists (ring into a decay route with keyed children, ring into an arrow3d)
  measured clean.

Inferred, not instrumented: the exact R3F step that empties the reused meshes. Most likely the removed `geometry` prop is
reset to an empty default *after* the new `<ringGeometry>` child attaches.

Ruled out by the measurements: z-fighting with the floor (the ring is absent in whole frames, not torn), opacity keyframes
(the scripted alpha is 0.95 in the broken frames), anchor and time remap (the track matches the drawn ring in the good
frames), frustum culling (the ring is mid-frame), and the cinematic composite (the plates carry the same pattern, since the
reproduction uses the plates comp).

## 3. The fix (opt-in, default unchanged)

- `template/src/lab/stable/StableOverlays3D.tsx` is a drop-in for `<Overlays3D>`. Each overlay gets a **stable key**
  (`stableOverlayKey.ts`: type + anchor + authored timing + style + occurrence counter; never age, dur or per-frame data)
  and is rendered in its own keyed subtree through the unchanged Overlays3D code. An overlay can no longer inherit another
  overlay's objects. Per-frame pixels are the same as a fresh render.
- **Engine opt-in** (`template/src/t3d/Tactical3D.tsx`, the only engine file touched): `episode.stableOverlays: true`
  switches the 3 `<Overlays3D>` call sites to `StableOverlays3D`. When the flag is missing, the code path is the old one.
- To fix a reel: add `'stableOverlays': True` to the episode dict in its plates generator (e.g. `lm_lib.episode`) and
  re-render the plates. As a workaround without the flag: author rings *after* the routes in `ov3`, or render plates with
  `--concurrency=1` (this only removes the 1-of-4 pattern, not the w1-type dropout).
- `template/src/lab/stable/StableMarker3D.tsx` (+ pure logic in `stableMarker.ts`) is a standalone floor marker for new
  work:
  - stable `id` used as the key;
  - anchor = player id or court point;
  - visibility keys in **global** time, so a ring that continues over a cut keeps full opacity and size
    (`visFromIntervals` merges per-shot intervals). The engine ring fades out and regrows at every cut ("cut_redraws" in
    the report);
  - enter/exit animation;
  - `priority` gives an explicit renderOrder per layer (edge < fill < ring), instead of three.js transparent sorting. The
    edge sits 1 mm under the ring, which at 30 m is a few float ulps of NDC depth;
  - depth policy `floor` (depthTest + polygonOffset) or `onTop`;
  - memoised geometry and materials, `frustumCulled=false`.

  Logic is unit-tested. StableMarker3D is type-checked but **not yet rendered in any comp** (next step).

## 4. Regression tools

```bash
# 1) static audit of a props file (no render, < 1 s). Exit 1 = high-severity hazard and no stableOverlays
python3 tools/lab/qc/overlay_key_audit.py PLATES_PROPS.json
# 2) expected ring track (engine math), then measure a rendered video or a PNG still sequence
cd template && node --experimental-strip-types scripts/lab/overlay-ring-track.mts PLATES_PROPS.json /tmp/track.json
python3 tools/lab/qc/overlay_flicker.py track VIDEO.mp4 /tmp/track.json [--player O3] [--out rep.json --rows]
python3 tools/lab/qc/overlay_flicker.py track DIR_OF_PNGS /tmp/track.json --first 404
python3 tools/lab/qc/overlay_flicker.py auto VIDEO.mp4 --color '#FFFFFF' --roi x0,y0,x1,y1    # no track
# tests
python3 -m pytest -q tools/lab/qc/test_overlay_flicker.py
cd template && node --experimental-strip-types scripts/lab/test-stable-marker.mts
```

Limits:
- The track assumes the plate time equals the edit time. That holds for The Last Man except during the 0.2 s wipes.
  Cinematic end-card scaling can shift positions.
- Gold on light wood is close in RGB (distance about 26), so it needs a tight `--tol`.
- A marker occluded by bodies for long periods reads as a low-coverage span, not as a blink.
- The audit models plates-style numeric times only.

## 5. Showroom

`/mnt/project-files/E2A_INNOVATION_LAB/SHOWROOM/overlay_stability/` contains:
- `LASTMAN_V001_O3_ring_before_after.png`: delivered vs current engine (with history) vs fix;
- `LASTMAN_V002_O3_hook_before_after.png`: delivered V002 hook vs current engine rendered with 4 tabs, as in production
  (it reproduces the delivered 1-of-4 pattern exactly) vs the fix with 4 tabs.

Masters were not modified and the reel was not re-rendered.
