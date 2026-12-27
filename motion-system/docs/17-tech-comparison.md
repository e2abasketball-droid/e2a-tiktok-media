# 17 — Technology decision: Remotion, Remotion + GSAP, HyperFrames

Status: `experimental` evidence, decision proposed by Claude, **owner approval pending**. Evidence:
`motion-system/benchmarks/RESULTS.md` (+ `RESULTS.json`), same 3-scene spec rendered in all three
(`motion-system/benchmarks/SCENES_SPEC.md`), 9 MP4 in `/mnt/project-files/E2A_MOTION_DESIGN_SYSTEM/lab/`.

## Decision
1. **Remotion stays the main composer** for every E2A video. Why: identical frame accuracy (±0.5 px) and the
   only engine that was bit-deterministic in all scenes; direct use of MDS tokens, fonts, components, `brand.ts`, the
   three.js tactical engine, subtitles and the audio pipeline; fewest lines (142 vs 172 vs 217) and the cheapest edits
   (a brand colour is one line in `core/tokens.ts`). Its real weakness is render overhead (webpack bundle 8–15 s per call,
   ~34 ms/frame), not quality.
2. **GSAP inside Remotion only for complex choreography**: relative timelines (`"<"`, labels, nested timelines),
   many staggered elements, or GSAP-only eases (`CustomEase`, `steps`, `rough`). Always through
   `core/gsap.useGsapValues` (paused timeline seeked per frame). The test showed it is deterministic and pixel-equal to
   pure `interpolate` (S2 bit-identical), but for absolute-timed scenes it adds ~20 % code with no visual gain, so it is
   not the default.
3. **HyperFrames is not adopted as a composer.** Measured gain: ~2x faster end-to-end for short HTML graphics (≈20 vs 34
   ms/frame plus no bundling) and ~30 % less memory. Measured costs: tokens and fonts duplicated by hand, no React/MDS
   components, no three.js engine, own audio model, more code, and SVG animation that was not reliably deterministic
   (S2: run-to-run pixel differences; one "fix" rendered the dot 9–12 px off). Speed on 6 s clips is worth seconds, not a
   migration. Keep the isolated install for re-tests (`/home/user/hf-lab`, version pinned 0.10.79).

## When to use what
| Need | Use |
|---|---|
| Any E2A reel / Learn / Stories edit, tactical 3D, subtitles, audio sync | Remotion (interpolate / spring, MDS helpers) |
| One element with a simple in/hold/out | Remotion `core/motion.life` / `ramp` |
| Choreography of 6+ elements with relative timing, GSAP-specific eases, timeline reuse | Remotion + `useGsapValues` |
| An existing HTML/GSAP animation from an outside designer or a HyperFrames registry block, or very large batches of short HTML-only cards where render seconds matter | HyperFrames, rendered to MP4, then layered into Remotion (below) |
| SVG data viz in HyperFrames | avoid animating SVG attributes; use HTML elements + transforms, and run `mds_determinism.py` |

## Alternative route: a HyperFrames clip inside a Remotion edit
Verified in `template/src/mds/lab/HfLayer.tsx` (`MdsLabHfInRemotion`, still: `motion-system/showcase/lab/hf-in-remotion-f130.jpg`).
```bash
python3 tools/mds/mds_bench.py setup                       # fonts, gsap, logo into the HF project assets (not committed)
python3 tools/mds/mds_bench.py render c s2 /tmp/hf_s2.mp4  # flock + telemetry off + local headless shell
cp /tmp/hf_s2.mp4 template/public/mds-lab/hf_s2.mp4         # git-ignored folder
```
```tsx
<AbsoluteFill>
  <OffthreadVideo src={staticFile('mds-lab/hf_s2.mp4')} muted />  {/* frame-exact extraction */}
  <Sequence from={110}>{/* Remotion layers on top: subtitles, logo, SFX via the normal pipeline */}</Sequence>
</AbsoluteFill>
```
Rules: render the clip at the edit's size and fps (1080x1920, 30), keep it silent (audio stays in Remotion), for
transparency render `--format mov` (ProRes 4444) or `webm`, and treat the clip as a fixed asset (a change means
re-rendering it). HyperFrames env for every call: `HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1
HYPERFRAMES_NO_UPDATE_CHECK=1 HYPERFRAMES_SKIP_SKILLS=1 PRODUCER_HEADLESS_SHELL_PATH=<headless shell>`; never
`events`, `login`, `share`, `publish` or cloud render.

## Re-test triggers
Re-run `python3 tools/mds/mds_bench.py run` if: Remotion render overhead becomes a bottleneck in batch jobs (first try
bundling once and rendering from the bundle: 7.7 s instead of ~12–26 s for S2), HyperFrames ships a fix for SVG
determinism, or the owner wants a template workflow for outside designers who work in HTML.

## Limitations of this evidence
Shared 4-vCPU machine (timing noise ±50 %), 6 s clips only, no 3D, no audio, single author's time estimates.
