# Graphics Engine V3.0 · the morning films (comparison, showcase, stills)

Tools of round 2 (`gev3-films`). They build the owner's deliverables of sections 25, 26 and 32 with one command each, from two bundles drawn from the SAME edit
files. Nothing is retouched: frames come out of `scripts/gev2-export.mjs` (through `tools/gev2/lock.sh`), the Python side only places, scales and labels them.

| deliverable | tool | length / count | bundle(s) |
|---|---|---|---|
| `E2A_GRAPHICS_ENGINE_V21_VS_V3_COMPARISON.mp4` | `tools/gev2/pieces/v3_compare.py` | 1486 frames = 49.5 s (16 scenes + title + table), silent | V2.1 and V3 |
| `E2A_GRAPHICS_ENGINE_V3_REALISM_SHOWCASE_V001.mp4` | `tools/gev2/pieces/v3_showcase.py` | 1182 frames = 39.4 s, music cine-10 at -14 LUFS | V3 |
| 12 stills 1080x1920 + sheets of characters, light (A–F), movement | `tools/gev2/pieces/v3_stills.py` | 12 + 6x2 + 6 pictures, 3 strips | V3 (stills, light), both (characters, movement) |

## 0. Bodies and bundles (once, after the engine is frozen)
```
# V3 bodies: bench + reel + line-up (lineup-five is needed by the faces)
python3 tools/gev2/bodies.py gev2-iso gev2-spain-dunk gev2-rotation gev2-z212-cut gev2-z212-three gev2-z212-inside gev2-lineup-five --out /tmp/gev3/v3anim --jobs 2
# V2.1 bodies: identical bytes to V2.1
mkdir -p /tmp/gev3/films/anim21 && ln -sf /tmp/gev2/base/gev2-{iso,rotation,spain-dunk}.anim.json /tmp/gev2/reel21/gev2-z212-*.anim.json /tmp/gev2/v21anim/gev2-lineup-five.anim.json /tmp/gev3/films/anim21/
# V2.1 sources = b48dbcb, with the node_modules of the media repo
git worktree add --detach /tmp/gev3/films/v21src b48dbcb && ln -s /home/user/e2a-tiktok-media/template/node_modules /tmp/gev3/films/v21src/template/node_modules
(cd /tmp/gev3/films/v21src/template && GEV2_ATHLETES=/none GEV2_ANIM=/tmp/gev3/films/anim21 GEV2_SEQ=/none scripts/gev2-bundle.sh /tmp/gev3/films/bundle21)
(cd template && GEV2_ATHLETES=/none GEV2_ANIM=/tmp/gev3/v3anim GEV2_SEQ=/none scripts/gev2-bundle.sh /tmp/gev3/films/bundle3)      # 15 s each
```
The tools default to `/tmp/gev3/films/{anim21,anim3,bundle21,bundle3,v21src}` (the round-2 test folders). For the final run either rebuild those paths
(`anim3` = the frozen V3 bodies) or pass the flags (`--v21-bundle`, `--v3-bundle`, `--v21-template` in v3_compare.py and v3_stills.py (the showcase takes `--serve` of the exporter); `--v21-bodies`, `--v3-bodies` in v3_stills.py; `GEV2_ANIM` for v3_showcase.py; `--cam-bodies` for the close-up cameras of v3_compare.py).
An export folder remembers its bundle: after a new bundle, delete the `*_full.frames` folders of the films (the exporter stops with exit 4 otherwise).

## 1. Comparison film
```
python3 tools/gev2/pieces/v3_compare.py all --out /tmp/gev3/films/compare_final [--table frozen_table.json]
#   = edit (src.json, light.json, scenes.json) + render v21 + render v3 + render light + film
#   draft first: ... all --out /tmp/gev3/films/compare_draft --draft      (every 14th frame, half size; the film holds each drawn frame)
```
- One edit (`src.json`, 1240 frames) is drawn by both bundles: same plays, cameras, lens, light, instant, framing, length and size. The cameras are frozen numbers:
  bench scenes = keys of `bench21.py`; reel scenes = keys of `/tmp/gev2/reel21/edit_v001_final.json` (shots 0, 1, 3, 7, 10; floor graphics, World Type and `calm`
  removed); close-ups (face, uniform, hands at the catch, feet in the stop, O1 round the screen) solved once by `beatfilm.Look` on the **V2.1** bodies, then written down.
- The only scene whose right half differs in style is 16 "Light" (V3 style F `hybridV3`, labelled `V3.0 · style F`); default light is the same in both versions.
- Difficult cases are in on purpose: scene 6 (lob hand unchanged), 7 (defence behaviour unchanged), 11 "Still open" (O1's long step and the thigh touch at 7.97 s, half speed).
- Last card = measured figures. The default is V3_STATE.md handover 1; for the final film write the frozen numbers of `bench_v3.py` to a JSON
  (`{"title", "sub", "rows": [[name, V2.1, V3, "better"|"worse"|""]], "note"}`) and pass `--table`. A worse figure is written WORSE, not hidden.
- Layout = `tools/gev2/compare_film.py` (its fonts, plate, logo, table card), two 9:16 pictures side by side (522x928 each, the whole frame, no crop).
- `--music music/cinematic/cine-05.mp3` adds a library track at -14 LUFS (`audio_finish.py`); default silent.

## 2. Showcase
```
GEV2_ANIM=/tmp/gev3/v3anim python3 tools/gev2/pieces/v3_showcase.py /tmp/gev3/films/show/edit.json
cd template && node scripts/gev2-export.mjs /tmp/gev3/films/show/edit.json /tmp/gev3/films/show/E2A_GRAPHICS_ENGINE_V3_REALISM_SHOWCASE_V001.mp4 --preset reel --serve /tmp/gev3/films/bundle3
#   draft: ... --scale 0.5 --step 14 --frames /tmp/gev3/films/show/draft.frames
```
17 shots, all hard cuts, 126 bpm. Faces (line-up portraits), dunk, iso crossover and pull-up, the stop (0.5x), the catch (0.5x), the reel plays with the cameras of the
reel cut, the rotation shot, the Spain screens, the dunk replay (0.3x, `replay` layer), logo card. Words: only the title `V3.0 · Realism showcase` over the first
face and the closing logo. Music: `music/cinematic/cine-10.mp3` (synthesised library track, no ball or shoe sounds), bars 8-24, 32-80, 72-88, finished by the
exporter at -14 LUFS / -1 dBTP. No sound effects. `--style hybridV3` draws it in lighting F instead of socialV21 (not tested yet).

## 3. Stills and sheets
```
python3 tools/gev2/pieces/v3_stills.py all --out /tmp/gev3/films/stills [--draft]
```
- `stills/E2A_GEV3_STILL_01_face_O4.jpg ... 12_zone_from_above.jpg` (1080x1920, q95) + `stills_contact.jpg`. Moments: three faces, hands at the catch, feet in the stop,
  crossover, dunk (two angles), the two screens of the reel, the three of the reel (reel camera), the rotation shot, the zone from above (reel camera, tactical look).
- `sheet_characters.jpg`: five portraits + the group, V2.1 above, V3.0 below, one edit, two bundles.
- `sheet_light.jpg`: one frame of the reel three in styles A–F (`LIGHTING` of styles.ts), V3 bundle.
- `sheet_movement_{feet,hands,still_open}.jpg`: `tools/gev2/follow.py --vs` strips from the comparison edit (every 0.2 s; upper row V2.1, lower V3.0).
  The frames are drawn into `compare/move_{v21,v3}.frames` (step 6), so this needs `v3_compare.py edit` first.

## 4. Cost (measured 23 Dec on this machine)
| job | frames | measured | estimate quiet machine | estimate 4 workers on the lock |
|---|---|---|---|---|
| comparison, both sides + style F | 2 x 1240 + 60 = 2540 | full size, 12 contiguous frames: V3 close-up 1.49, V3 wide 1.97, V2.1 wide 1.84 s/frame (+ ~9 s browser start per hold); draft step 14: 23-24 min per side under load | ≈ 85 min + 3 min assembly | 3.5-4.5 h: start it first |
| showcase | 1182 | draft step 14 (85 frames): 5.5 min, 2.8-3.9 s/frame | ≈ 40 min | ≈ 2 h |
| stills + sheets | 12 + 12 + 6 + 62 | draft: 13 min under load | ≈ 10 min | ≈ 30 min |

Run the three jobs one after the other (never two exports at the same time: they only queue on the lock). The exporter resumes where it stopped.
Outputs: `<out>/E2A_GRAPHICS_ENGINE_V21_VS_V3_COMPARISON.mp4`, the showcase path given on the command line, `<out>/stills/*.jpg` and `<out>/sheet_*.jpg`.
Checked in the drafts: same instant and framing on both halves of all 16 scenes; showcase audio -14.0 LUFS, -1.5 dBTP, no sound effects.
