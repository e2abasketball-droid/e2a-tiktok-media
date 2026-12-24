# formatsB: three silent 9:16 prototype formats (Lab S2, wave 2, branch `lab/formatsB`)

Status: **PROTOTYPE**. Only new files; no engine file, Root.tsx, play, default or master touched.

| Format | Play (validated canonical file) | What it shows | Numbers on screen (all from `facts.mts`) |
|---|---|---|---|
| `mind` INSIDE THE PLAYER'S MIND | `horns-rp-a-help` | camera behind/above a FICTIONAL E2A guard (pov rig 7 m high, 6 m back); LOOK 1 (freeze): roller lane, X4 low man between roll and pop; slow motion one beat; LOOK 2 (freeze): open-space layer (vis3 D), X4 tags the roll, lane to the pop opens; decision; play-out | lane clearances (vi `passingLanes`), defender roles (`rotationRoles`), open area (vis3 pockets, labelled "reach model"), catch distance (`shotWindow`, geometry) |
| `detail` THE HIDDEN DETAIL | `chicago-b-backdoor` | full action, rewind, freeze + 1.3x tactical zoom on the screener with the vis3 screen-wedge layer, slow motion of the defender jumping the hand-off (red ring: authored defensive error in the play notes), replay at normal speed | screener-to-path gap 0.43 m (`screenWedge`), body 19 deg off square to X2 (rig heading, not gaze), live gap gauge, backdoor window 0.6 s / peak 2.6 m (`advantageWindow`) |
| `euro` EUROPEAN BASKETBALL EXPLAINED | `e2al15-drift` | documentary cards (opening, RULE 1 / RULE 2 lower thirds, end card) + 3D stills (slow push) + 2D board demonstration: corners filled, drift on the drive, kick-out | drift 5.8 m (positions), helper (nearest defenders at release), catch space 5.0 m; rules from vi2 `spacingCheck` (rule checks, not a score) |

## Files
- `template/src/lab/formats2/facts.mts` — facts per format (JSON on stdout).
- `template/src/lab/formats2/Format2.tsx`, `entry.tsx` — comp `Format2` (2D composite of pre-rendered plates + mg2 overlays anchored with `project3d` on the same camera keys, white subtitles, Anton titles, readouts, cards; `clean: true` = text-free twin).
- `tools/lab/formats/build_format2.py` — facts -> plan -> owner-rule check -> props; `--render` (3D image sequence <= 6 s + stills via the vis3 entry, then master + CLEAN composite, small public dir) ; `--qc` (visual_qa master vs clean, blackdetect, SRT, 360x640 contact sheet).
- `tools/tests/test_lab_build_format2.py` — 12 tests.

## Use
```
python3 -I tools/lab/formats/build_format2.py --format mind|detail|euro --out /tmp/lab/formatsB/<f> --render --qc
python3 -m pytest -q tools/tests/test_lab_build_format2.py
```
`check_plan` enforces: 12-25 s, max 2 tactical overlays at any frame (baked layer stills count), red only on defenders,
banned wording (thinks / sees / looks at / gaze / probability / chance / %), subtitles <= 2 lines, >= 0.7 s, <= 20 chars/s,
zoom <= 1.35 over 3D, slow motion only on the pre-rendered sequence, 3D clip <= 6 s.

## Limits (honest)
- Silent: no voice, no music. Subtitles are on-screen text with planned timings (no real voice to sync to).
- Slow motion is frame repetition of a 30 fps sequence (0.5x = 15 fps look) + one echo frame (SlowMoTreatment).
- The euro format has no 3D motion (CPU budget: 2 short 3D clips per agent): motion is on the 2D board.
- Subtitle zone has a soft navy scene grade (plate grade, not a box) for legibility over light wood.

## Results (21 Dec, real renders; previews in `SHOWROOM/S2/P5_formats/`)
| Format | Length | 3D cost | visual_qa (master vs CLEAN) | blackdetect | Known defects seen on the contact sheet |
|---|---|---|---|---|---|
| mind | 18.35 s | 145-frame sequence + 1 still | 0 ERROR, 14 HEURISTIC (planned freezes, 0.2 s fade overlaps, small 24 px tag) | 0 | players small in the elevated pov; LOOK labels near the top edge are fine |
| detail | 19.63 s | 118-frame sequence + 1 still | 0 ERROR, 18 HEURISTIC (rewind = LOCAL_BLINK 6.4-7.4 s, freezes, fade overlaps) | 0 | readouts at y 1110 touch the first subtitle line (move to ~1050) |
| euro | 19.92 s | 2 stills | 0 ERROR, 12 HEURISTIC (DistanceIndicator tape blink 15-16 s, fade overlaps) | 0 | RULE 1 still: the filled corner sits at the left frame edge ("FILLED" ring label clipped) and the lower third covers the court; "DRIFT" arrow label clipped at the right edge |
First renders of mind found the opening title clipped (mg CinematicTitle is nowrap) and white subtitles at 1.6-2.3:1 contrast over
light wood: fixed with a wrapping opening card and a soft navy scene grade under the subtitle zone (second render: SUB_CUT 0, contrast OK).
A first euro composite failed once on a 404 of a just-copied still (Remotion retried successfully on the re-run).
The Lab `Board.tsx` draws +x on the right, the 3D cameras (viewer behind the offence, basket up) show +x on the LEFT: `Format2`
uses its own mirrored `BoardView` / `boardPx` so 2D and 3D agree (Board.tsx untouched; worth fixing for any comp that mixes them).

## formatsfix (wave 3): text-collision / safe-area check + fixes
- `template/src/lab/formats2/geom.ts` (new): the pure geometry of the composite (board mapping, segment time, projector anchors,
  zoom / push transform), used by `Format2.tsx` AND by `probe.mts` (new, node, no render: per sampled frame the transform, every
  player's position and each overlay's anchors). `build_format2.py check_layout` turns that into rectangles (mg2 label models incl.
  chip wrapping at 440 px, title / readout / subtitle / lower-third / freeze-tag boxes) and fails on: label clipped by the frame,
  labels overlapping, label on text, text touching text (16 px), a text card covering the court (players on a 3D plate, the board
  box on a board plate, or a tactical anchor), a highlighted player at the frame edge. `place_labels` picks an `ls` shift per
  overlay (mg2 components got an OPT-IN `labelShift` prop: default unchanged). Both run in `main` before any render.
- On the v1 props the check reports exactly the reported defects (detail readouts touching subtitles; euro FILLED clipped and the
  corner at the frame edge, DRIFT clipped, lower thirds over the court; plus KICK-OUT/HELPED overlap and the title touching the
  freeze tag) and nothing on mind.
- Fixes: detail readouts at y 440 under the title (1050 clears the subtitle but covers X2 in the replay, per the check); titles at
  262 (clear of the freeze tag); euro: RULE 1 on a new `corner` still (camera pulled toward the weak corner), lower thirds at y 230
  (stands / above the board), 2D board at 0.86 width centred (`boardScale`), ring label `HELPED` (the long chip wrapped onto KICK-OUT).
- Tests: `python3 -m pytest -q tools/tests/test_lab_build_format2.py` (19).
Results (21 Dec, 1 render each): detail v2 (3D sequence re-rendered: the v1 plates had been cleaned from /tmp) and euro v2 (one new
3D still `corner`), layout check 0 / 0 (v1: 7 / 8 findings); qc2 --visual-qa: only the 2 not-applicable ERRORs (FLOOR_BAD_FRAMES on
the composite, RT_AUDIO silent); HEURISTIC detail 25 (v1 18: LOCAL_DROPOUT 7 -> 12 on the moving 3D plate, fade overlaps), euro 13
(v1 12). mind was NOT re-rendered (no reported defect; its v1 props pass the new check); its cover uses the v1 CLEAN twin.

## format2skin (S2 wave 7): white-label skin for the 3D formats + brand3d plates
Status: **PROTOTYPE FUNCIONAL** (stills only; no 3D video rendered). Engine files untouched (only their opt-in registries are used).
- `template/src/lab/formats2/Format2.tsx`: optional `skin` prop (type `F2Skin`). Every colour / font goes through ONE resolved
  `F2Look`: `E2A_LOOK` (the only place that reads MG / E2A / the E2A logo, between `<e2a-look>` markers) or `lookOf(skin)`.
  Skin = club palette, bundled club fonts (display size fitted with `displayK`), club mark top-left, club name lower third (free
  window, top band y 230), topic lower thirds in the club look (instead of mg2 SportsLowerThird), crest on the end card (instead of
  the E2A logo), Spanish disclaimer `DEMO CON MARCA FICTICIA` on EVERY frame incl. the clean twin.
- `template/src/lab/formats2/mgPalette.ts`: the mg2 overlays read `MG`; a skin swaps those tokens at render (same pattern as the
  engine `applyBrandTheme`); with no skin it is a no-op (E2A path never writes MG). mg / mg2 sources not edited.
- **E2A identity**: `python3 -I tools/lab/formats/e2a_identity.py check --target all` -> 38/38 md5 identical (19 FormatReel + 19
  Format2 stills: mind / detail / euro + clean twins). Format2 baseline recorded with the pre-change Format2 (244f010f) and re-checked
  after the change (twice). Plates = deterministic placeholders (`tools/lab/formats/format2_fixture.py`): no 3D render, no /tmp plates.
- `tools/lab/studio/whitelabel_format.py`: `whitelabel()` dispatches mind | detail | euro (Format2 props with `segs`) to
  `whitelabel_format2()`: skin from the same `derive_skin` QC, mg2 tokens, "E2A" -> club short, E2A motto -> club tagline,
  disclaimer, refuses real brands.
- **The plate gap**: the 3D plates (court, kits, stands, centre logo, vis3 layer plates) are rendered by vis3 `VIS3Lab`, which forces
  the E2A theme. New Lab comp `F2PlateGallery` (`formats2/plates3d.tsx`, entry `plates_entry.tsx`) = the same render + optional
  `brand3d` {brand, crest}: brandDerive kits + theme + court look (as LabBrand3D), crest at centre court, vis3 floor-layer tokens (C3)
  in the club accent. `tools/lab/formats/gen_format2_plates.py <props> --frames F,.. --out DIR [--brand B.json]` renders only the plates
  those stills need (sequence frame by segPt / seqFrame maths, stills, layer stills; slow-motion frames refused). Measured: 2-3 plates
  in 12-16 s, 1 plate ~7 s (gallery, concurrency 2, plus a one-off ~720 MB bundle of template/public).
- `tools/lab/studio/client_flow.py`: accepts mind | detail | euro. No 3D video: `--no-render --stills [--plates placeholder|e2a|brand3d]`
  renders 3 Format2 stills + 1 E2A baseline of the same props and runs the pixel leak check (E2A must trip, skin must pass; with
  `--plates e2a` the skin is expected to fail = the gap). Demo request `tools/lab/studio/requests/f2_velmora_mind.json`.
- Measured (21 Dec): client_flow mind / Velmora / brand3d: PASS in 203 s (stills stage 201 s incl. bundle); E2A baseline gold 0.0067
  navy 0.207 (detected), skinned stills gold 0 navy <= 0.0017 (pass). Skin over real E2A plates: navy 0.005-0.047, gold 0.003-0.004
  (fails); skin over brand3d plates: all pass.
- Limits: the three builders' plans are play-specific (detail expects a screen / hand-off, euro a drive + drift): through the
  pipeline only mind built for the tested gate-passing plays (lab-s2-flare-v33c, lab-s2-backdoor-text-v33c); detail / euro crashed
  on other plays (pre-existing), and their default plays (chicago-b-backdoor, e2al15-drift, horns-rp-a-help) are blocked by the current
  basketball gates. Mind subtitles are written for a ball screen (text is not adapted to the flare play). The pipeline edit stage does
  not call place_labels / check_layout (a LANE label sat near the left edge in the flare still). mg2 still draws small near-black navy
  literals (label outlines, distance chip) in skins (measured navy <= 0.4 %, under the 2 % limit).
- Tests: `python3 -m pytest -q tools/tests/test_lab_format2skin.py` (21 + 1 opt-in render with LAB_RENDER=1).
