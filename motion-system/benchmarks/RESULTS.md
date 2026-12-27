# MDS lab — Remotion vs Remotion + GSAP vs HyperFrames (results, 2026-12-27)

Raw data: `RESULTS.json`. Spec (same for all three): `SCENES_SPEC.md`. Tools: `tools/mds/mds_bench.py`,
`tools/mds/mds_determinism.py`. Renders: `/mnt/project-files/E2A_MOTION_DESIGN_SYSTEM/lab/` (9 MP4).
Contact sheets: `motion-system/showcase/lab/` (S1 portrait blurred in the repo copy; unblurred sheet only in the mount).

Versions: Remotion 4.0.539 · GSAP 3.15.1 (same build in (b) and (c)) · HyperFrames CLI 0.10.79 (isolated install in
`/home/user/hf-lab`, outside the repo) · Node 22.24.0 · ffmpeg 6.1.1 · chrome-headless-shell 1243 for both renderers.
Machine: 4 vCPU / 15.7 GB, shared with 7 other workers (renders serialised by `flock`, CPU not exclusive: absolute
times carry ±50 % noise, compare orders of magnitude only).

## 1. Render cost (180 frames, 1080x1920, crf 16)
| | S1 wall run1 / run2 | S2 | S3 | peak RSS, whole process tree | file size S1 / S2 / S3 |
|---|---|---|---|---|---|
| (a) Remotion | 18.6 / 26.1 s | 12.2 / 23.0 s | 11.3 / 18.8 s | 2.4–3.2 GB | 389 / 199 / 294 KB |
| (b) Remotion + GSAP | 11.1 / 17.9 s | 11.8 / 17.3 s | 22.0 / 18.8 s | 2.4–3.2 GB | 388 / 199 / 294 KB |
| (c) HyperFrames | 7.1 / 5.1 s | 6.9 / 6.5 s | 5.7 / 5.9 s | 1.9–2.1 GB | 323 / 158 / 225 KB |

Breakdown (S2, measured separately):
- Remotion: webpack bundle **14.3 s** (repeated on every `render.sh` call; the cache is shared by 8 worktrees, hence the
  variance), startup 1.7 s, **180 frames 7.7 s from a ready bundle ≈ 34 ms/frame**.
- HyperFrames: startup 2.6–3.4 s, total 6.3–6.9 s ≈ **20 ms/frame**. `--workers 1` takes the same time as 3.
- Encoder is not the cause: Remotion with `--x264-preset faster` 7.84 s, `veryfast` 7.34 s (medium 7.70 s).
- Sizes are **not comparable**: different x264 settings (Remotion ≈ medium, bframes 3; HyperFrames ≈ faster, bframes 0,
  aq 3) and colour tags (Remotion `yuvj420p` full range / bt470bg; HyperFrames `yuv420p` tv / bt709). Decoded token
  colours are equal within 2 levels in both.

Verdict: HyperFrames renders these short motion-graphics clips **~2x faster end to end** (mostly because Remotion
re-bundles; from a ready bundle the gap is ~1.4x per frame) and with ~30 % less memory. For a 6 s graphic this is
seconds; for the real E2A cost centre (3D tactical scenes, 40–90 s reels) it was not measured and HyperFrames cannot run
our three.js engine without a rewrite.

## 2. Frame accuracy (edge position measured from pixels vs the analytic spec value)
| Probe | (a) | (b) | (c) |
|---|---|---|---|
| S1 gold rule right edge, f 17/20/26 | −0.13 / −0.19 / −0.40 px | identical to (a) | −0.08 / −0.08 / +0.03 px |
| S2 bar-0 fill edge, f 24/30/36 | +0.49 / −0.41 / −0.06 | identical to (a) | −0.15 / −0.25 / −0.11 |
| S3 wipe panel edges, f 78/80/84/92/94/98 (up to ~160 px/frame) | ≤ 0.39 | identical to (a) | ≤ 0.36 |

All three are frame-exact: frame n = t n/30 s in both engines, every probe within half a pixel (codec noise).

## 3. Determinism (same composition rendered twice, decoded frame by frame)
| | S1 | S2 | S3 |
|---|---|---|---|
| (a) Remotion | 180/180 identical | 180/180 | 180/180 |
| (b) Remotion + GSAP | 180/180 | 180/180 | 180/180 |
| (c) HyperFrames | 180/180 | **v1 112/180** → v3 176–177/180 (max diff 14/255 on 7 px) | 180/180 |

HyperFrames S2 history (the only SVG-animated scene): v1 scaled the chart end dot with GSAP `attr: {r}` → 68 frames
differed run to run (also with 1 worker). v2 used a GSAP transform with `svgOrigin` → the dot rendered 9–12 px off the
line end (caught only by the pixel probe) and determinism stayed unreliable. v3 (committed) draws the dot as an HTML
div: position exact, residual difference = 7 px of the SVG line stroke on 3–4 frames, invisible (SSIM 1.0000) but not
bit-exact. Remotion drew the same SVG (React `r` prop, `strokeDashoffset`) bit-exactly every time.

Cross-technology: (a) vs (b) S2 bit-identical, S1/S3 differ on a few frames by ease float rounding (SSIM ≥ 0.9994).
(a) vs (c): no frame bit-identical (encoder, colour tags, glyph rasterisation on text edges), SSIM ≥ 0.990.
Stability: 18/18 Remotion and 23/23 HyperFrames renders exit 0, no retries, no blank frames.

## 4. Authoring
| | LOC (non-blank, no comments) S1 / S2 / S3 / shared / total | Edit test on S2 (colour + 6-frame shift) | Honest authoring estimate (3 scenes, this session) |
|---|---|---|---|
| (a) Remotion | 44 / 47 / 32 / 19 / **142** | 2 lines, 1 file | ~25 min |
| (b) Remotion + GSAP | 50 / 58 / 45 / 19 / **172** | 2 lines, 1 file | ~20 min (ported from (a)) |
| (c) HyperFrames | 47 / 78 / 49 / 43 / **217** | 3 lines, 1 file (fill + counter tweens are separate) | ~35 min + ~20 min SVG debugging |

- A global brand change (e.g. gold) is **1 edit in `core/tokens.ts`** for (a)/(b) and every MDS component follows; in (c)
  it is 2 files per project (`e2a-lab.js`, `e2a-lab.css`) **duplicated by hand** from the TS tokens, plus any literal in
  SVG markup.
- (b) GSAP pays off when choreography is relative (`"<"`, labels, staggers, timeline nesting); for these absolute-timed
  scenes it was +20 % code and no visual gain. It reused MDS tokens directly (`EASE.enter` passed as a GSAP ease).
- (c) needs ids for every animated node, explicit `fromTo` (not `from`), `immediateRender: false` on exits, `onUpdate`
  for text counters and for derived state (the S3 clip-path). `hyperframes check` is useful (0 errors on all scenes);
  its 9:16 safe box (top 288, left 120) is stricter than E2A's and flags our standard layout as warnings.

## 5. Integration with the E2A pipeline
| | Fonts | Tokens / components | Audio | Existing work |
|---|---|---|---|---|
| (a)/(b) | `core/fonts.ts`, automatic | direct import of `core/*`, `brand.ts`, all MDS modules, three.js engine | Remotion `<Audio>`, voice/SFX pipeline already built on it | everything (tactical engine, subtitles, demos) |
| (c) | manual `@font-face` + copy of woff2 into each project (`mds_bench.py setup`) | hand-copied JS/CSS tokens; no React components; logo copied | own `<audio>` mixing, not connected to our voice/SFX tools | none; usable only as a rendered clip layer |

Cost: all local and free. HyperFrames npm package is Apache-2.0; its CLI performs background update / skills checks
and has opt-out telemetry (we ran with `HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1`, later also
`HYPERFRAMES_NO_UPDATE_CHECK=1 HYPERFRAMES_SKIP_SKILLS=1`; the first `doctor` call still did an npm version check).
Never ran `events`, `login`, `share`, `publish` or cloud render.

## 6. What is not comparable / not measured
- Absolute timings on a shared machine; long-form (40–90 s) renders; 3D scenes; audio muxing; HyperFrames Studio
  (not opened); HyperFrames Docker deterministic mode (Docker daemon not running).
- Authoring times are self-estimates by one author who already knew the MDS codebase (bias towards (a)/(b)).
