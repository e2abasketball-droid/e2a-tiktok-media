# E2A Graphics Engine V2 · look: light, floor, arena, grade, legibility

Status: experimental, opt-in, wave 2. Code: `Court.tsx`, `lights.ts`, `Arena.tsx`, `post.ts`, `styles.ts`, `kits.ts` in `template/src/gev2/`.
Measuring: `tools/gev2/legibility.py` (tests: `tools/tests/test_gev2_look.py`), comparison sheets: `tools/gev2/sheets.py`, flicker: `tools/gev2/blink.py`.
Pictures of this document are proof images on the build machine (`/tmp/gev2/out/look/`); every one can be made again with the commands below.

## 1. Which look for which job
| Direction (`style`) | Use it for | House | Floor | Light | Grade |
|---|---|---|---|---|---|
| **`signatureV2`** | the daily reel, default choice | full arena, tunnels, boards one step quieter | clear honey maple, satin varnish | warm key, gold rim left, cool rim right | medium contrast, warm highlights |
| **`cinematic3d`** | hooks, hero shots, covers, the finish of a play | dark house, haze, beams | smoked oak, deep gloss | one strong warm key from the side, hard rims | film curve, cool shadows, amber lights |
| **`tacticalPro`** | explanations with graphics, sets, zones, long tactical shots | quiet navy room, no crowd, no boards | pale matt maple | big soft sources, the same light on the whole half court | neutral curve, no drama |

They are one family on purpose: the same court design (`E2A_COURT` in `styles.ts`), the same navy, gold and white, the same basket with the logo on
its pad. A reel can cut between them (teach in `tacticalPro`, finish in `cinematic3d`) and stays the same place. All older names keep working.

```json
{"style": "signatureV2"}
{"style": "tacticalPro", "overrides": {"kits": {"X": "ice"}, "court": {"identity": {"motto": 0}}}}
```

## 2. Varnish instead of light dots
Before, 27 truss lamps and the roof lamps were objects in the mirror image and were blurred by the same round kernel: small round dots everywhere.
Now (`Court.tsx`, `post.ts`):
1. **Lamps are not in the mirror any more.** Eight lamp groups (`LAMP_GROUPS`) are light sources of the varnish: one lobe each in slope space
   (Trowbridge-Reitz). A lobe seen at a grazing angle stretches along the view by itself, as on real varnish: soft vertical streaks at court level,
   practically nothing from the tactical camera.
2. **The mirror image is blurred along the view**: across = lobe x tan(elevation), along = lobe x 1.35, both x length of the reflected ray. Shoes stay
   recognisable where they touch the floor, heads, boards and stands melt into streaks. Three passes, so the long blur shows no copies.
3. **Every board lies a little differently** (tilt from the wood texture) and breaks mirror and sheen, as a real floor does.
4. **Peaks are compressed**, from above more than at court level, and the gain follows Fresnel (before: 2.4 times Fresnel at every angle). LED boards
   leave a glow in the varnish that cannot win against a graphic; on the painted apron right under them only 30 % of it is left from above.

Measured on the same poses (`tools/gev2/varnish_check.py`): the 12 strongest old lamp dots at court level fall from +11.2 to +0.6 L against the floor around
them, the lightness range of the mirrored board text on the apron (tactical camera) from 40.5 to 13.1 L.

Data: `court.varnish` = `{lobe, sheen, mirror}`: lobe 0.05 gloss, 0.075 satin (default), 0.12 to 0.2 matt; `sheen` = lamp streaks; `mirror` = strength of the
mirror image. `light.pool.lamps` = other lamp groups for a light set-up.

## 3. The E2A court
`court.identity`: `inlay` (thin gold line inside the key, round the centre circle, along the apron), `motto` (MORE THAN A GAME tone on tone in the paint,
fades out before the letters get smaller than a few pixels), `stain` (boards behind the three-point line darker: spacing reads at a glance),
`seams` (a giant ball round the centre logo; only for top views, see section 9). `court.logo`: `center`, `apron` (left and right of the baseline
lettering), `key`. The logo is always the 2026 file, never redrawn. **A centre logo that the frame cuts goes quiet by itself**: as soon as one of its
corners crosses the edge of the picture (default tactical camera, close shots) it fades to 38 % of its opacity, and it is back in full when all of it can be
seen (`vLogo` in `Court.tsx`). A cut logo at full strength pulls the eye to the edge of the frame; smaller or elsewhere it would be wrong in every wide shot. `court.halo`: follow light on dark paint under every player.
The graphics layer lies above all of it; the contrast of motto and stain stays under the weakest graphic (motto 20 %, stain 13 %).

## 4. The house (`house: true` in an arena)
Two tunnels beside the basket, photographers and TV cameras on the baseline, table side (x > 0) with benches, staff, coaches and a scorer's table
with a light front, banners under the roof behind both baskets, a cube over the centre circle (not drawn when the camera is under or beside
it), roof steel that catches the lamps. Fans behind the basket wear navy, gold and white: an ordered background instead of confetti. Idle
motion of all people is a pure function of the clip time (sway, nod, claps, waves); after a made basket they get up for about three seconds.

**The people** (`Arena.tsx`): no row of dolls. They come in groups of one to five who share a palette (navy; navy with white; dim white; dim gold with navy; mixed), gaps
follow a slow noise along the row (19 to 24 % of the seats stay empty), nine postures (hands in the lap, leaning, arms crossed, clapping, a fist, both arms up; standing with
crossed arms, clapping, arms up), height 0.92 to 1.07, some children, bodies turned a little and heads more towards the play. About 4 % stand: single people from the second
row on, groups from the third. Faces, beards and the hairline appear only when a head is bigger than about 8 pixels, so they cannot shimmer. Gold and white are dimmed: the
kits stay the brightest cloth in the picture. Cost: 2.14 to 2.25 million triangles in a full house against 2.17 to 2.33 million before (`scripts/test-gev2-stands.mjs` watches it).
Everything is E2A lettering or the logo: no sponsor, club or league marks.

## 5. Separation: players, ball, floor
Numbers are CIELAB distances (dE) between the cloth and what lies directly around it, from `legibility.py`; 18 is our working limit for a phone
(own judgement, not a norm). `worst` = the 10 % of the outline that gets lost first. All ten players wear the kit, tactical camera.

| kit | on maple | on the navy paint | worst | grey | on the white lab floor |
|---|---|---|---|---|---|
| `navy` | 63 | 22 | 14 | 18 | 54 |
| `white` | 35 | 58 | 28 | 29 | 18 |
| `whiteGold` | 27 | 65 | 17 | 37 | - |
| `gold` | 23 | 75 | 11 | 24 | 60 |
| `ice` | 41 | 48 | 32 | 25 | 11 |
| `charcoal` | 63 | 25 | 20 | 16 | - |
| `midnight` | 67 | 25 | 21 | 24 | - |
| `cobalt` | 70 | 14 | 8 | 16 | - |

- **Navy on the navy paint** was the weak pair (dE 18.8). A lighter kit did not help (`navyPro`, `midnightPro`, both removed); a lighter paint
  (`#0C3D6D`) plus the follow light on dark paint (`court.halo`) did: 28.4 for the navy attack in the paint, and the paint still reads as navy.
- **White on the white floor** (`whiteLab`) is under the limit: 17.9, at 45 % brightness 13.7; ice is worse (11.4). That style keeps navy against gold.
- `cobalt` is made for the dark paint of `cinematic3d`; on the lighter paint of `signatureV2` it drops to 13.9. Do not swap it in there.
- Clipping inside the cloth (`cloth_clip`): dark kits 0.03 to 0.07 % crushed in the final directions (old `signature`, hero: 1.29 %), white kits at most 0.02 % blown.
- **The ball** is found by colour more than by brightness: in greyscale dE falls to 8 (`signatureV2`) and 5 (`cinematic3d`). A light floor wants a darker ball, a dark
  floor a lighter one, so only `cinematic3d` gives the leather a sheen (`light.ball`): normal 24 to 27, greyscale 1 to 5, deuteranopia 14 to 19. On the
  maple of `signatureV2` the same sheen cost contrast (greyscale 7.5 to 2.7) and is off. When the ball is the topic, mark it with the graphics layer.

## 6. Light matrix: 14 set-ups, same frame, same camera
Style `signatureV2` (floor, arena, kits, grade), only `light` changes. t = 2.45 s of `gev2-spain`, tier PRODUCTION. O = navy attack, X = white defence.

| light | tactical O / X (worst) | ball | hero O / X | ball | blown / crushed % | L | s/frame |
|---|---|---|---|---|---|---|---|
| `signatureV2` | 52 / 53 (21 / 27) | 28 | 24 / 45 | 28 | 0.0 / 0.58 | 37 | - |
| `cinematic3d` | 52 / 52 (20 / 28) | 23 | 19 / 48 | 24 | 0.0 / 0.55 | 32 | - |
| `tacticalPro` | 52 / 55 (19 / 29) | 30 | 23 / 47 | 33 | 0.0 / 5.35 | 38 | - |
| `signature` | 46 / 50 (19 / 30) | 27 | 22 / 41 | 26 | 0.0 / 0.6 | 36 | - |
| `arenaBroadcast` | 54 / 48 (20 / 27) | 32 | 26 / 39 | 37 | 0.0 / 0.31 | 45 | - |

Not rendered in this run (render queue): `theatre`, `eliteCool`, `goldenHour`, `studioSoft`, `whiteLab`, `noirRim`, `daylight`, `fourPoint`, `corporate`.

**The best three of the measured ones, and why**
1. `signatureV2`: no weak number: navy and white both above 50 in the tactical camera, the ball at 28, nothing blown. The key from the left front models the
   bodies, the gold rim left and the cool rim right carry the colours of the brand. It is the light that needs no second thought.
2. `cinematic3d`: the long shadows of its single key draw movement on the floor, and the rims lift bodies out of a dark house. Navy gets weak in it (19 at court
   level), which is why this direction brings its own kits, white-gold against cobalt.
3. `tacticalPro`: the most even light: the best values of the matrix at 45 % brightness, short soft shadows that never cover a route or a line, the same light in
   the corner as in the paint. With its own floor no limit is broken in either camera. In a full arena it leaves the stands
   black (5.4 % of the picture crushed): keep it in its quiet room.
`arenaBroadcast` is worth keeping in mind: the best ball of the measured lights (32 and 37) and the best navy at court level (26), at the price of
less mood and of white kits that stand out less (48 and 39).

**The other nine, judged by eye only**, from the sheet of wave 1 (older floor, court level; `sheets.py lights --cam hero`). They still need their numbers:
- `noirRim`: faces and shirt numbers sink into the shadow. For the first second of a hook, never for a play.
- `theatre`, `eliteCool`: dark stands, players readable; warm against neutral white. The nearest relatives of `cinematic3d` without its long shadows.
- `goldenHour`: everything turns orange, also the ball's surroundings. For an ending, not for explanations.
- `daylight`: window shadows across the floor compete with lines and graphics. `fourPoint`: several faint shadows per player cross each other.
- `studioSoft`, `corporate`: soft and even, little character; `tacticalPro` does the same job better lit. `whiteLab`: lifted blacks, the flattest of all; for its own white floor.

## 7. Grades and materials
Same frame, style `signatureV2`, only `grade` changes:

| grade | O / X (worst) | ball | 45 % O / X | blown / crushed % | L |
|---|---|---|---|---|---|

Not rendered in this run (render queue): `signature`, `cinematic`, `studio`, `darkElite`, `whiteLab`, `broadcast`, `heritage`, `signatureV2`, `cinematic3d`, `tacticalPro`.

Materials (`sheets.py materials`, square close-ups in the light of the style): five woods, paint with the motto, glass, ball leather, navy and white cloth, dark and
light skin. The close-ups were not rendered in this run (render queue); the axis is ready.

## 8. Legibility of every style
Tactical camera, same frame. Limits: team dE 18, ball dE 25 (12.5 when dimmed or grey), digits 9 px and ball 7 px at 360 px width, blown 1 %.

| style | O / X (worst) | 45 % | grey | deuteranopia | ball: normal / grey / deut. | blown / crushed % | under a limit |
|---|---|---|---|---|---|---|---|
| `signatureV2` | 51 / 55 (23 / 27) | 39 / 42 | 26 / 41 | 53 / 57 | 28 / 8 / 16 | 0.0 / 0.38 | grey: ball dE 7.5; deut.: ball dE 15.5 |
| `cinematic3d` | 55 / 29 (21 / 7) | 42 / 21 | 52 / 18 | 53 / 29 | 27 / 5 / 19 | 0.0 / 0.09 | grey: ball dE 5.4; deut.: ball dE 19.1 |
| `tacticalPro` | 56 / 51 (19 / 26) | 43 / 39 | 31 / 40 | 58 / 53 | 37 / 14 / 25 | 0.006 / 0.03 | none |
| `signature` | 48 / 55 (16 / 37) | 37 / 42 | 29 / 46 | 50 / 56 | 25 / 6 / 12 | 0.0 / 2.28 | ball dE 24.6; grey: ball dE 6.5; deut.: ball dE 12.1 |

Not rendered in this run (render queue): `cinematic`, `tacticalStudio`, `darkElite`, `whiteLab`, `hybridBroadcast`, `nightGlass`, `goldenHour`.

`tacticalPro` is the only one that breaks no limit, at court level neither. The older `signature` loses the ball and 2.3 % of the picture to black; that is what
`signatureV2` repairs (0.4 %). Row `signatureV2`: cloth from the frame with the final body light (1.85), ball from the frame before it, because the newer frame
still had the leather sheen that is switched off now (the body light does not touch the ball). Court-level numbers of `signatureV2` (24 / 45, ball 28) are from the
earlier body light 1.5; the brighter one has not been rendered from there yet.

Phone size in this camera: ball 20 px, tallest digits 14 px at 360 px width; at court level 34 px and 20 px.

## 9. Decisions, and what was tried and rejected
| Tried | Result |
|---|---|
| Lamps as objects in the mirror, round blur | dots all over the floor; replaced by lobes in the varnish |
| Mirror gain 2.4 x Fresnel at every angle | boards readable in the floor from the tactical camera |
| Full mirror on the painted apron | the board text could be read upside down right above the lettering; 30 % from above, full at court level |
| Bright, thick gold frame round the tunnel | eye goes to the tunnel, not to the ball; thin and darker now |
| E2A SPORTS above the tunnel | one text too many beside board and apron |
| Same phrase on board and apron | looks like a mistake; board MORE THAN A GAME, apron E2A BASKETBALL |
| Ball seams round the centre logo, radius 7 m | cross the three-point line and read as a line of the play |
| Ball seams, radius 5.2 m | a stain in tactical shots; option `identity.seams`, off in the final directions |
| Navy kit one or two steps lighter | no gain on the paint (18.9 against 18.8) and no longer E2A navy |
| Darker paint in `tacticalPro` (`#143E68`) | worst part of the navy outline 8.7 instead of 19.3 |
| Clear maple as light as the lines (`#DFBB8C`) | lines vanish or have to turn navy; one step darker, lines stay white |
| Other leather tones for the ball (seven, computed from the frames) | better on one background, worse on the other |
| Leather sheen in every direction | good on smoked oak, costs greyscale contrast on maple (7.5 to 2.7): only in `cinematic3d` |
| Many bright phones in the stands | dots again, this time in the background; few and dim |

## 10. Cost, flicker, known weaknesses
Old floor and arena against the new ones, `signature`, tactical camera, PRODUCTION, 4 alternated runs of 8 frames, times from the frame files: fastest
frame 1.25 s before, 1.30 s after (+4 %, budget +8 %). The medians (1.69 and 1.42 s) say more about the load of the machine than about the code. The wide
camera and the seconds per light set-up are still to be measured (`legibility.py lights --time`).

Flicker (`blink.py`, still camera): new floor and house in `signature`, 8 frames in the tactical camera: 0.315 % blinking pixels (before 0.327 %),
0.006 % blinking all the time, PASS. **The one-second clips of the three final directions are still to be rendered**
(`tools/gev2/flick.sh <style>`).

Known weaknesses:
- The matrix is one frame of one play from two cameras: enough to compare presets with each other, no promise for every play. Run `legibility.py frame` on
  the key frame of a new reel.
- Ball against wood for red-green colour-blind viewers and in greyscale stays the weakest number of `signatureV2` and `cinematic3d` (section 8).
- `cinematic3d` is no teaching look: the cobalt defence keeps dE 29 on average, but the weakest 10 % of its outline fall to 7 on the dark floor. Explain the play in
  `tacticalPro`.
- Shirt numbers do not identify players in the tactical camera on a phone: of five visible numbers one is taller than 9 px at 360 px width (at court
  level all five). Explanations need labels from the graphics layer.
- The lettering in the paint and on the apron reads from behind half court; from behind the baseline it stands on its head, as on a real court.
- People in the stands are simple bodies. They hold in the blur of the stands, at distance and at mid distance; within a few metres and in focus their round torsos show.
- Seconds per frame come from a machine shared by seven workers: compare values of one run only.

## 11. Commands
```bash
cd template && scripts/gev2-bundle.sh /tmp/gev2/bundle/look && cd ..
python3 tools/gev2/legibility.py styles --cam tactical,hero --serve /tmp/gev2/bundle/look --out /tmp/gev2/out/look/leg     # also: lights grades floors kits
python3 tools/gev2/legibility.py lights --time --serve /tmp/gev2/bundle/look --out /tmp/gev2/out/look/leg                  # with seconds per frame
python3 tools/gev2/legibility.py frame picture.jpg --mask mask.png --sheet phone.jpg                                       # one finished frame
python3 tools/gev2/sheets.py finals --cam tactical,hero --anim gev2/anim/gev2-spain.anim.json --play template/tactical/plays/gev2-spain.json --serve /tmp/gev2/bundle/look
python3 tools/gev2/sheets.py materials --style signatureV2 --anim gev2/anim/gev2-spain.anim.json --play template/tactical/plays/gev2-spain.json --serve /tmp/gev2/bundle/look
tools/gev2/flick.sh signatureV2 tactical /tmp/gev2/bundle/look /tmp/gev2/out/look                                            # one second, still camera, blink.py
python3 -m pytest -q tools/tests/test_gev2_look.py
```
The measuring frame is the same spec with `"debug": "mask"` and the kits `maskO` / `maskX`; it must come from the same bundle as the picture (same poses).
Adding a look: new entry in `STYLES` that spreads `E2A_COURT`, then `legibility.py styles --only <name> --cam tactical,hero`; it is ready when no
limit is broken in the tactical camera.
