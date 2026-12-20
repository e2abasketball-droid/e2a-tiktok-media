# C. Render optimisation benchmark — RUN (Wave C factory2, 2026-12-20)

Status: **measured** (replaces the Wave B "not run" note). Raw data: `C-render-benchmark.pass1.json`, `C-render-benchmark.pass2.json`.
Tool: `python3 -I tools/lab/factory/render_bench.py PROPS.json --out DIR --frames 45` (bundles once, every render under
`flock /tmp/lab/render.lock`, records load average, SSIM of each clip vs the PNG-frame reference, deletes the clips).

## Setup
- Clip: **VILab3D** (v33 athletes, cinema env, `roles` VI layer, smart camera), play `lab-lm-right` 0.6-2.1 s, **45 frames**,
  1080x1920 (props = the P2 v2 factory run). 45 frames instead of 90 to stay inside the brief's 3D budget (9 renders).
- Machine: 4 CPU, no GPU, shared with other agents (bundle 14.7 s, outside the timings).
- wall = whole `npx remotion render` from the bundle (browser start + composition evaluation + frames + encode);
  marginal s/frame = (wall(45) - wall(1)) / 44, the 1-frame run of the same GL backend as fixed overhead (7.9 s swangle, 9.3 s angle).

## Results (pass 2: load avg 1.3-2.1, no lock wait)

| config | wall s | wall s/frame | marginal s/frame | MP4 bytes | SSIM vs PNG ref |
|---|---|---|---|---|---|
| concurrency 1, swangle, jpeg (default q80) | 43.07 | 0.957 | 0.798 | 2 191 523 | 0.9842 |
| concurrency 2, swangle, jpeg | 45.98 | 1.022 | 0.865 | 2 196 373 | 0.9842 |
| concurrency 3, swangle, jpeg | 45.17 | 1.004 | 0.846 | 2 194 852 | 0.9842 |
| concurrency 2, **angle**, jpeg | 41.02 | 0.912 | 0.722 | 2 196 373 (byte-identical to swangle c2) | 0.9842 |
| concurrency 2, swangle, **png** frames | 41.71 | 0.927 | 0.768 | **1 160 293** | reference |
| concurrency 2, swangle, jpeg q60 | 41.44 | 0.921 | 0.761 | 2 598 435 | 0.9776 |
| concurrency 2, swangle, **scale 0.5** (540x960) | 39.42 | 0.876 | 0.715 | 719 738 | 0.9570 (upscaled) |

Pass 1 (same configs, other agents rendering/bundling, load avg up to ~5, lock waits 0-451 s): c1 55.1 s, c2 72.9 s, c3 54.4 s,
angle 49.0 s, png 40.3 s, q60 40.4 s, scale 0.5 38.7 s, 1-frame 7.1 / 7.4 s. Same ranking for png/q60/scale; the concurrency
rows moved by up to 60 % with machine load, i.e. the load of other agents dominates any setting.

## Findings (measured, this clip, this machine)
1. **Concurrency 2 or 3 does not speed up a VILab3D render** (c1 0.96, c2 1.02, c3 1.00 s/frame in pass 2): the frames are
   produced by a software GL (SwiftShader); extra tabs share the same 4 busy CPUs. Concurrency 1 is as fast and uses less RAM.
2. **`--gl=angle` = swangle here**: byte-identical MP4 (no GPU, ANGLE falls back to the same software path); the 10 % time
   difference is noise (its 1-frame overhead was larger).
3. **PNG frames beat JPEG**: same speed (0.93 vs 1.02 s/frame), MP4 **47 % smaller** at the same CRF, because the default JPEG
   (q80) adds block noise the H.264 encoder then spends bits on (SSIM of the JPEG renders vs PNG 0.984). jpeg q60 is not faster
   and makes it worse (0.978, +18 % bytes).
4. **scale 0.5** saves only 8-14 % of the time (vs c1 / c2) (the 3D scene cost is not proportional to pixels at this size) for a 4x smaller frame:
   not worth it, even for drafts.
5. Fixed overhead per render ~7-9 s (browser + composition) + ~15 s bundling when not pre-bundled: for short candidates
   (5 s, 151 frames) bundling + start are ~15 % of a factory render; pre-bundling once per batch is the only clear time win.

## Recommendation (PROPOSAL, production defaults untouched)
- Factory / Lab candidates: `--concurrency=1 --image-format=png` (same speed, cleaner and smaller files, less RAM); keep swangle.
- Batch renders: bundle once (`npx remotion bundle`) and render from the bundle.
- Not measured here: look2 `ss`/`ao` options, LabBrand3D premium look, full-court plays, a 90-frame clip. Repeat on an idle
  machine before changing any production render setting.
