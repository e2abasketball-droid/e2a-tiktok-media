# V3: white half-circle fix (8 Dec 2026)

## Cause
- In V2, between 11.6 and 12.8 s, the screens camera (orbit dist 24, pitch 42) sits about 16.7 m above the floor.
- The arena's ceiling light discs hang at 17 m. They are 0.55 m radius flat meshes in `src/t3d/Court3D.tsx` (Arena).
- As the tracking camera drifts, it passes right under one disc. From a few metres away, that disc fills the right side of the frame as a big cream half-circle.
- It disappears at 12.8 s because the next camera rises to pitch 48 and moves away.
- The earlier "white blob" seen at pitch 32 in the hook had the same cause.
- It was not a Remotion graphic, mask, transition, overlay or projection error. A wide debug camera at the same frames shows nothing on the court.

## Fix at the source (reusable engine)
- Each ceiling disc now fades out only when the camera is close to it: hidden under 3 m, full strength beyond 6 m (`ceilingNearFade`, `onBeforeRender`).
- Distant discs, which are what every normal shot sees, are unchanged.
- No camera, lighting or other element was changed.

## Rebuild without a full re-render
- Only frames 330–419 (11.0–14.0 s) were re-rendered, at the same settings (1080p, swangle).
- They were spliced into the V2 render chunks in one concat pass (crf 17), and the same V2 mix was muxed.
- Narration, music and subtitles are the same files.

## Checks
- 1054 frames (same as V2), 35.15 s, −14.0 LUFS, TP −1.5. `qc-render-tech` PASS.
- Blob scan (solid cream areas) on every frame: V2 had 21 frames (354–374); V3 has 0.
- V2 vs V3 per-frame difference: outside frames 347–378 the max difference is 0.29 grey levels (encoding noise). Only the frames with the disc changed.
- The seams at frames 330 and 420 have SSIM 0.98 against V2 (same content), so there is no jump at the cut or the camera change.
- Frames 374–381 compared V2/V3: the disc is gone in the camera change; the SAME TIME tag, subtitles and players are unchanged.
- Audio sync is identical: same frame count, same wav.

## Prevention
The fade lives in the engine. Every future video with a high camera is protected without needing `noCeiling`.
