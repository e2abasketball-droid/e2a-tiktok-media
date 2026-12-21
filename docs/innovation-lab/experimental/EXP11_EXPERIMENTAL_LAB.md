# exp11 — Experimental Lab (Innovation Lab S2, wave 2, 21 Dec 2026)

Lab-only, opt-in. No engine file imports these modules; no production default changed; no play file written.
Code: `template/src/lab/exp11/` (pure analytics `terrain.ts`, `chrono.ts`, `dtree.ts`, `courts.ts`; renderers `EXP11.tsx`,
`court3d.tsx`; entry `entry.tsx`), props generator `tools/lab/exp11/make_jobs.py`, tests `exp11.test.mts` (20).

```bash
cd template && node --experimental-strip-types src/lab/exp11/exp11.test.mts            # 20 tests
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
