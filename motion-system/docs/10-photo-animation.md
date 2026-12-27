# 10 · Photo animation (`template/src/mds/photo/`)

Turn a still into a scene **without** zooming, warping faces or inventing actions (owner rule, 14 Dec): motion comes
from separated layers (parallax), light, focus, masks and graphics passing behind / in front of the subject.
At most 1–2 motivated pushes per video (`ParallaxPhoto push`, capped at 4 %).

## 1 · Make the layers: `tools/mds/photo_layers.py`
```bash
pip install rembg onnxruntime opencv-python-headless   # once; model ~/.u2net/isnet-general-use.onnx (GitHub release)
python3 -I tools/mds/photo_layers.py layers photo.jpg --out template/public/mds/photo/local --name coach \
        --keep 1 --depth            # --keep 1 = main subject only (drops hoops/props); --fallback = GrabCut, no model
python3 -I tools/mds/photo_layers.py demo-assets   # rebuilds the gallery media from the project mount
python3 -I tools/mds/tests/test_photo_layers.py    # non-model tests (synthetic image + GrabCut path)
```
Outputs (same size, aligned 1:1): `<name>_full.jpg`, `<name>_plate.jpg` (subject removed: TELEA inpaint of the dilated
mask, or `--plate blur`), `<name>_subject.webp` (RGBA cutout = original pixels), `<name>_mask.png`, optional
`<name>_depth.png` (heuristic: horizon + subject lift; not metric), and `<name>.json` (size, `subject_bbox_norm`,
`faces_norm` from OpenCV Haar, `head_box_est_norm` fallback, method, source, credit).
One image per process (rembg sessions are heavy); ~3 s per 1080×1920 image on this container.

## 2 · Components
| Export | What it does | Status |
|---|---|---|
| `ParallaxPhoto` | plate / subject / fg at depths 0.3 / 1 / 1.6, bg depth-of-field, optional single push | candidate |
| `LightSweepPhoto` | warm light band over the plate + narrow rim light masked by the cutout alpha | candidate |
| `EditorialPhoto` | display word **behind** the subject, gold frame behind, rule + caption **in front** (auto-placed with `placeAvoiding`) | candidate |
| `GraphicsAroundSubject` | rings: back half behind, front half in front of the cutout | candidate |
| `FocusPull` | rack focus plate ↔ subject (`layers`) or a sharp window between two regions (`regions`) | candidate |
| `PortraitSwap` | diagonal gold-edged mask between two layered portraits | candidate |
| `PhotoTransition` | depth-split push: plates swap first, subjects leave/arrive last | candidate |
| `PhotoStack` | prints drop and settle into a fan (≤ 4) | candidate |
| `Collage` | `asym3` / `grid4` / `stack3` or custom cells, inset-mask reveals, in-window slide (no scale) | candidate |
| `PhotoCompare` | `stack` or `slider` — **photos only, never gameplay** | candidate |
| `ArchivePhoto` | tone, grain, paper, vignette, parallax inside the print, year + caption + **required `credit`** | candidate |

```tsx
import {ParallaxPhoto, EditorialPhoto, ArchivePhoto, layersFromStem} from '../mds/photo';
const coach = layersFromStem('mds/photo/local', 'coach', {aspect: 0.5625, subjectBox: [0.34, 0.38, 0.28, 0.49], headBox: [0.34, 0.38, 0.28, 0.07]});
<Sequence durationInFrames={95}><ParallaxPhoto photo={coach} framing={{scale: 1.3, cy: 0.6}} /></Sequence>
<Sequence from={95} durationInFrames={95}><EditorialPhoto photo={coach} framing={{scale: 1.3, cx: 0.3, cy: 0.6}} word="COACH" title="..." /></Sequence>
<ArchivePhoto photo={archive} year="1922" caption="..." credit="Archive photo, 1922 · owner upload · rights unverified" />
```
`framing` is a **static** crop (editorial framing), never animated. Copy `subjectBox` / `headBox` from the JSON.

## 3 · When to use / not use
Use: Weekly Report photo stories, E2A Stories (history, founders), Team Tours memories, Creative Studio portraits.
Do not use: on gameplay (no split-screen during gameplay; use tactical / transitions modules), with photos whose
rights are unknown unless the credit says so, with group photos where the cutout merges people and props (check the
mask), to fake actions (nothing is generated or warped).

## 4 · Gallery
`MdsPhotoGallery` (9:16, 1230 f = 41 s). **Internal demo**: founders' frames (Video2_*.MP4) and the owner-uploaded 1922
photo. The media lives in `template/public/mds/photo/local/` which is **gitignored** (people and an archive photo with
unverified rights are not committed to the public repo); run `demo-assets` before rendering. Render:
`tools/mds/render.sh MdsPhotoGallery out.mp4` — 158 s wall at CONC=3 (≈129 ms/frame). Final + stills in
`/mnt/project-files/E2A_MOTION_DESIGN_SYSTEM/photo/`.

## 5 · Limitations
- Cutout quality = rembg isnet: hair edges can show a faint halo over high-contrast type (visible on `EditorialPhoto`).
- Inpainted plate is blurry where the subject was; it only shows in the few pixels parallax reveals — keep drift small
  (≤ ~50 px) and do not use plates on their own.
- Haar finds no face on small/full-body subjects; components then use `head_box_est_norm` (top 14 % of the bbox).
- Depth map is a heuristic, not used by components yet (reserved for 3-plane splits).
- Photo components use `staticFile` paths; a missing local file fails the render (run `demo-assets`).
