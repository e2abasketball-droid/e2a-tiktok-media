# exp11 — Experimental Lab (Innovation Lab S2, wave 2, 21 Dec 2026)

Lab-only, opt-in. No engine file imports these modules; no production default changed; no play file written.
Code: `template/src/lab/exp11/` (pure analytics `terrain.ts`, `chrono.ts`, `dtree.ts`, `courts.ts`; renderers `EXP11.tsx`,
`court3d.tsx`; entry `entry.tsx`), props generator `tools/lab/exp11/make_jobs.py`, tests `exp11.test.mts` (27 since wave 3).

```bash
cd template && node --experimental-strip-types src/lab/exp11/exp11.test.mts            # 27 tests
python3 -I ../tools/lab/exp11/make_jobs.py --out /tmp/lab/exp11/props                   # gallery.json, clip_*.json, court.json
npx remotion bundle src/lab/exp11/entry.tsx --out-dir /tmp/lab/exp11/bundle
flock /tmp/lab/render.lock npx remotion render /tmp/lab/exp11/bundle Exp11Gallery /tmp/out --sequence --image-format=jpeg \
  --props=/tmp/lab/exp11/props/gallery.json --gl=swangle --concurrency=2 --timeout=240000 --browser-executable=<headless shell>
# Exp11Clip (--props=clip_terrain.json | clip_tree.json), Exp11CourtGallery (--props=court.json)
```

| # | Experiment | What it is | Status |
|---|---|---|---|
| 1 | Pressure terrain | vis3 space margin (s) extruded: height = ease(margin/1.2 s) x useful weight (max 1.25 m); stacked iso-rings 0.3/0.6/0.9/1.2 s at their own height, light curtain under the 0.3 s ring, lambert-shaded translucent surface, light column per open pocket. | EXPERIMENTO |
| 2 | Chronophotography | ghosts of the key players (legacy rig pose, one translucent team tint) and ball beads at instants evenly spaced in ARC LENGTH; older = fainter; build-up mode (`upTo`). | LISTO PARA REVISIÓN HUMANA |
| 3 | Decision tree 3D | reads the bbintel branch-engine variants (lab-s2-pnr-drop/switch/blitz/hedge), measures the shared prefix, ball ground paths per branch, outcome from the ball events (coverage, answer, finisher, kind, passes), non-overlapping floor labels, chase camera along the chosen branch. | PROTOTIPO FUNCIONAL |
| 4 | Sport-agnostic | CourtSpec data (handball IHF, futsal) + `fieldOn` (same arrival model; equals vis3 `spaceField` bit-for-bit on basketball bounds) + the same terrain with a rules-aware useful weight (handball goal area excluded). Synthetic positions. | EXPERIMENTO |

Findings (honest):
- Terrain: from the elevated camera it reads almost like the flat vis3 layer; the volume only pays off from LOW cameras
  (curtain + stacked rings). Two overlays max still applies: use it alone. Haze near the sidelines can read as noise.
- Chronophotography is the strongest: one frame tells the whole action; good for covers / "hidden detail". Ghosts use the
  legacy rig (not v33 meshes) tinted flat, so up close they are silhouettes, not players.
- Decision tree: wide stills are clear; in the chase clip the camera gets close, so the whole-tree context is lost in the
  last second and labels of other branches get large. The 1 cm divergence happens 0.08 s after marks.decision (bodies
  accelerate from it): T is taken from marks.decision, the measured prefix diff (0.007 m) is reported.
- Courts: line dimensions written from memory of the IHF / futsal rules (not live-verified); speeds are the vis3 basketball
  constants. Football / futsal production pipelines untouched (owner rule 11).

## Wave 3 — "chrono33" (21 Dec 2026): v33 ghosts, cover mode, fixed decision-tree camera

New files: `template/src/lab/exp11/frame33.ts` (pure: `project` = Scene3D pinhole, `labelRects`/`labelAspect`,
`treeCamFit`, `chronoPoints`/`fitOrbit`, `COVER`, `TREE_SAFE`), `template/src/lab/exp11/chrono33.tsx` (`GhostV33`,
`ChronoLayer33`, `Chrono33Lab`), `tools/lab/exp11/covers.json` (the 3 cover jobs, read by make_jobs.py AND the tests).
Edited (lab files only): `chrono.ts` (opt `maxGhosts`, `alpha33`, any-ghost separation `CH.sepAny` 0.77 m), `EXP11.tsx`
(`fly: true` now uses `treeCamFit`; `fly: 'legacy'` keeps the wave-2 chase), `entry.tsx` (+`Chrono33Gallery`),
`make_jobs.py` (+`cover.json`, `ghosts.json`). No engine file touched.

```bash
python3 -I ../tools/lab/exp11/make_jobs.py --out /tmp/lab/exp11/props     # + cover.json, ghosts.json
flock /tmp/lab/render.lock npx remotion render /tmp/lab/exp11/bundle Chrono33Gallery /tmp/out --sequence --image-format=jpeg \
  --props=/tmp/lab/exp11/props/cover.json --gl=swangle --concurrency=2 ...      # 6 covers (3 plays x title / clean), ~75 s
```

| Deliverable | What | Status |
|---|---|---|
| v33 ghosts | Each ghost = the Visual Standard v1 athlete (PLAYER3D_V33 mesh, `athleteV33` motion at the ghost instant, `kitOf` team kit + number). Cheap translucency: the per-instance materials SkinnedAthlete already clones are set transparent in place with ONE opacity per ghost (jersey canvas cached per kit+number, no new textures), one depth-only pre-pass SkinnedMesh per part (shared geometry + skeleton + ONE shared material) so a body never shows its far arm through its chest, max 5 ghosts per key player, opacity 0.30 -> 0.72. The meshes are loaded OUTSIDE the ThreeCanvas (inside, a late mesh never paints in a still: first attempt rendered no ghosts). | LISTO PARA REVISIÓN HUMANA |
| Ghost separation | A path that comes back (closeout + recover, cut + replace) put two ghosts on one spot (horns X4 0.33 m, backdoor X2 0.29 m): now a ghost is dropped if < 0.77 m from ANY kept ghost of that player or from the live body. | VALIDADO AUTOMÁTICAMENTE |
| Cover mode | `Chrono33Gallery` job with `cover: {pitch, yaw, fov}`: camera auto-fitted (`fitOrbit`, damped Newton on target + distance) so every ghost (feet + head), bead, the ball and the live key players + defenders within 2 m sit in the content zone (y 790-1690); title zone (top 720 px) has none of them; navy gradient plate, Anton title with one gold word, small 2026 logo (brand.ts). Candidates: lab-s2-pnr-blitz (trap), horns-rp-a-help-v3 (roll + pop three), chicago-b-backdoor. | LISTO PARA REVISIÓN HUMANA |
| Decision-tree camera fix | `treeCamFit`: calm chase (target drifts 25 % toward the reveal point, yaw <= 24 deg toward the branch side, pitch 40) pulled back until every label plate (root + 4 branches), branch end and root projects in TREE_SAFE (x 60-1000, y 250-1580); windowed max over +-0.6 s so the distance eases. Test projects all 6 s clip frames: 0 px overshoot, max distance step < 0.25 m/frame. The wave-2 chase is shown by a test to put labels outside. | VALIDADO AUTOMÁTICAMENTE (geometry) / LISTO PARA REVISIÓN HUMANA (look) |

Findings (honest):
- Up close the v33 ghosts read as players (kits, numbers, skin, shoes); white kits on light maple fade more than navy ones
  (gold floor ring helps). At cover scale (whole action in a 9:16 frame) each ghost is ~120 px tall: readable as players,
  but the cover is a "whole play" image, not a hero close-up. Frames are width-bound, so ~200 px of plain floor stays
  under the action.
- The fixed tree camera keeps the whole tree but is a WIDE shot (22-27 m): with 9:16 and an ~11 m wide tree there is no
  close chase that keeps every label. The old close chase is still available (`fly: 'legacy'`) for a non-tree shot.
- `labelAspect` estimates the Anton plate width (0.55 em/char, 1 em for "→") because canvas measureText does not exist in
  node; it is conservative by design, not measured against the rendered texture.
- Previews: `SHOWROOM/S2/I_chrono33/` (covers x6 + sheet, legacy-vs-v33 ghosts close-up, tree frames, 6 s tree clip).
  The ghosts comparison still was rendered before the floor ring was made smaller (0.22-0.29 m) for the covers.
