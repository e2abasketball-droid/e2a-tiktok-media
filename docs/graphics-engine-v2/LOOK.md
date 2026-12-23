# E2A Graphics Engine V2 · look: light, floor, arena, grade, legibility

> V2.1 adds two lights and two styles, `socialV21` and `tacticalV21`, chosen among twelve schemes on one scene: `EXPERIMENT_LOG_V21.md` (group Iluminación) and `STATUS_V21.md`. The styles of V2 keep their names and their look.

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
with a light front, banners under the roof behind both baskets, a cube over the centre circle (not drawn when the camera is under, beside or high behind
it), roof steel that catches the lamps. Fans behind the basket wear navy, gold and white: an ordered background instead of confetti. Idle
motion of all people is a pure function of the clip time (sway, nod, claps, waves); after a made basket they get up for about three seconds.

**The people** (`Arena.tsx`): no row of dolls. They come in groups of one to five who share a palette (navy; navy with white; dim white; dim gold with navy; mixed), gaps
follow a slow noise along the row (19 to 24 % of the seats stay empty), nine postures (hands in the lap, leaning, arms crossed, clapping, a fist, both arms up; standing with
crossed arms, clapping, arms up), height 0.92 to 1.07, some children, bodies turned a little and heads more towards the play. About 4 % stand: single people from the second
row on, groups from the third. Faces, beards and the hairline appear only when a head is bigger than about 8 pixels, so they cannot shimmer. Gold and white are dimmed: the
kits stay the brightest cloth in the picture. The bench, the press and the first five rows have a head with jaw, ears and nose, hair that lies outside of it, flat hands and mostly
long sleeves; a forearm that claps or waves swings about its elbow; the first three rows are 38 % darker, so they stay behind the players. A full house stays under 2.3 million triangles (`scripts/test-gev2-stands.mjs` watches it).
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
Style `signatureV2` (floor, arena, kits, grade), only `light` changes. t = 2.45 s of `gev2-spain`, tier PRODUCTION, tactical camera and court level (`hero`).
O = navy attack, X = white defence. Tactical columns: one run and one bundle with the final clothes, hands, shoes and stands (23 December, 07:57 to 08:01 UTC). Court level (`hero`): earlier runs, older clothes.

| light | tactical O / X (worst) | ball | 45 % O / X | blown / crushed % | L | hero O / X | ball |
|---|---|---|---|---|---|---|---|
| `signatureV2` | 47 / 51 (16 / 27) | 28 | 36 / 39 | 0 / 0.54 | 37 | 24 / 45 | 28 |
| `cinematic3d` | 46 / 46 (16 / 25) | 23 | 35 / 35 | 0 / 0.54 | 32 | 19 / 48 | 24 |
| `tacticalPro` | 55 / 55 (18 / 28) | 30 | 42 / 42 | 0 / 6.48 | 38 | 23 / 47 | 33 |
| `signature` | 47 / 45 (18 / 26) | 27 | 35 / 35 | 0 / 0.83 | 37 | 22 / 41 | 26 |
| `arenaBroadcast` | 59 / 51 (21 / 25) | 34 | 45 / 39 | 0 / 0.49 | 45 | 26 / 39 | 37 |
| `theatre` | 40 / 49 (16 / 26) | 24 | 30 / 38 | 0 / 2.7 | 34 | 23 / 40 | 21 |
| `eliteCool` | 44 / 52 (19 / 27) | 33 | 33 / 40 | 0 / 1.71 | 38 | 23 / 46 | 27 |
| `goldenHour` | 49 / 54 (14 / 23) | 25 | 37 / 41 | 0 / 7.85 | 30 | 15 / 42 | 34 |
| `studioSoft` | 57 / 55 (18 / 28) | 31 | 44 / 42 | 0 / 6.4 | 38 | 19 / 42 | 35 |
| `whiteLab` | 53 / 51 (17 / 29) | 29 | 41 / 39 | 0 / 0.01 | 39 | 17 / 38 | 39 |
| `noirRim` | 24 / 35 (13 / 21) | 17 | 17 / 25 | 0 / 11.74 | 20 | 13 / 21 | 9 |
| `daylight` | 51 / 53 (18 / 29) | 34 | 38 / 40 | 0 / 0.01 | 36 | 20 / 42 | 45 |
| `fourPoint` | 52 / 51 (18 / 28) | 28 | 38 / 39 | 0 / 1.7 | 37 | 18 / 39 | 30 |
| `corporate` | 54 / 52 (19 / 28) | 29 | 42 / 40 | 0 / 0.12 | 37 | 23 / 39 | 31 |

Nothing is blown in any of them. In the tactical camera every set-up keeps both teams over the limit of 18 (even `noirRim`, 24 / 35); the ball falls under its limit of 25 in
`cinematic3d` (23.0), `theatre` (23.6), `goldenHour` (24.9) and `noirRim` (16.7). At court level navy in front of a dark house is the weak pair in all of them.

**The three in use, and why they stay**
1. `signatureV2`: no weak number in the tactical camera, the ball at 28, 0.5 % crushed. The key from the left front models the bodies, the gold rim left and the
   cool rim right carry the colours of the brand. It is the light that needs no second thought.
2. `cinematic3d`: the long shadows of its single key draw movement on the floor, and the rims lift bodies out of a dark house. On this maple the ball is
   too close to the floor (23): the direction brings its own dark floor, leather sheen and kits, and there the ball is back at 29 (section 8).
3. `tacticalPro`: even light, short soft shadows that never cover a route or a line, the same light in the corner as in the paint; navy 55 and white 55, ball 30.
   In a full arena it leaves the stands black (6.5 % of the picture crushed): keep it in its quiet room.

**The other eleven, seen and measured**
- `arenaBroadcast`: the brightest, the best navy (59) and the strongest ball (34), less mood. First choice when a reel needs the look of a television game.
- `eliteCool`: neutral white, dark house, short shadows right under the bodies. Navy lower on average (44); its better outline of the first runs is gone with the final clothes (19, `arenaBroadcast` 21).
  The spare for `signatureV2` when a reel should look cooler.
- `studioSoft`: nearly the numbers of `tacticalPro`, softer still, and the stands go black too (6.4 % crushed). `corporate`: soft, no weak number, little character.
- `signature`: the older main light: the same navy, six points less on white, a little more of the picture in black (0.8 %).
- `theatre`: warm key in a dark house, the nearest relative of `cinematic3d` without its long shadows; ball 24, so not on light maple.
- `daylight`: a strong ball (34, and 45 at court level, the best there), but its low sun throws body shadows of three metres across the floor; they compete with routes, lines and graphics.
- `fourPoint`: honest arena light, four faint shadows per player that cross each other. `whiteLab`: lifted blacks, flat, navy 17 at court level; for its own white floor.
- `goldenHour`: everything turns orange, also what surrounds the ball (24.9), navy 15 at court level, 8 % crushed. For an ending, not for explanations.
- `noirRim`: faces, numbers, even the backboard sink into the shadow (24 / 35, ball 17, 12 % crushed). For the first second of a hook, never for a play.

**A fifteenth for portraits, not in the table: `mediaDay`.** One warm key from the left front at 45 degrees, a gold rim and a cool rim from behind, a wide soft panel for the eyes, a pool of light on a
dark floor, no stands. Use it with an empty set (`arena: {kind: 'minimal', basket: false}`, court `navyGlass` without lines) and players who stand near (0, 6.4), camera on the half-court side:
`SET` in `tools/gev2/pieces/showcase.py`. Open the light for dark skin and close it for light skin with `house` (`OPEN` in the same file). Never for a play: nothing outside the pool is lit.

## 7. Grades and floors
Same frame, style `signatureV2`, only `grade` changes:

| grade | O / X (worst) | ball | 45 % O / X | grey O / X | blown / crushed % | L |
|---|---|---|---|---|---|---|
| `signature` | 48 / 56 (19 / 28) | 27 | 36 / 42 | 29 / 42 | 0 / 1.4 | 36 |
| `cinematic` | 48 / 57 (18 / 24) | 26 | 37 / 44 | 29 / 42 | 0 / 0.58 | 36 |
| `studio` | 53 / 57 (16 / 29) | 30 | 40 / 44 | 28 / 41 | 0 / 0 | 45 |
| `darkElite` | 47 / 53 (18 / 27) | 26 | 35 / 41 | 29 / 42 | 0 / 0.71 | 35 |
| `whiteLab` | 55 / 61 (17 / 30) | 28 | 41 / 46 | 29 / 43 | 0 / 0.07 | 40 |
| `broadcast` | 48 / 55 (19 / 29) | 30 | 37 / 42 | 28 / 40 | 0 / 0.74 | 38 |
| `heritage` | 41 / 51 (16 / 21) | 24 | 31 / 39 | 28 / 40 | 0 / 2 | 36 |
| `signatureV2` | 48 / 55 (18 / 27) | 28 | 36 / 42 | 28 / 41 | 0 / 0.44 | 37 |
| `cinematic3d` | 48 / 57 (17 / 23) | 26 | 37 / 44 | 29 / 41 | 0 / 0.13 | 38 |
| `tacticalPro` | 55 / 59 (17 / 30) | 30 | 42 / 45 | 29 / 42 | 0 / 0.01 | 45 |

- Ten grades differ far less than ten lights: they set the mood, not the separation. Only `heritage` breaks a limit (ball 24, and navy loses 7 points). `signature` and
  `heritage` press the most into black (1.4 and 2.0 %), the three grades in use stay under 0.5 %.
- `whiteLab` has the highest contrast between cloth and floor (55 / 61) and `tacticalPro` the highest one that still looks like a sports hall (55 / 59, ball 30).

Floors, same frame, only `court.wood` changes. Rendered at half size: compare these rows with each other, not with the tables above.

| floor | used by | O / X (worst) | ball | 45 % O / X | grey O / X | L |
|---|---|---|---|---|---|---|
| `honeyMaple` | `signature`, `hybridBroadcast` | 43 / 52 (19 / 32) | 27 | 33 / 39 | 18 / 32 | 36 |
| `clearMaple` | **`signatureV2`** | 41 / 47 (19 / 27) | 29 | 31 / 35 | 18 / 32 | 37 |
| `naturalOak` | `cinematic`, `goldenHour` | 39 / 44 (20 / 24) | 31 | 30 / 34 | 16 / 31 | 36 |
| `smokedOak` | **`cinematic3d`** | 34 / 46 (24 / 35) | 30 | 25 / 36 | 11 / 33 | 26 |
| `darkWalnut` | none | 26 / 47 (24 / 30) | 35 | 21 / 36 | 7 / 39 | 18 |
| `ash` | `tacticalStudio` | 36 / 44 (21 / 18) | 34 | 28 / 34 | 17 / 31 | 36 |
| `mattMaple` | **`tacticalPro`** | 40 / 43 (20 / 21) | 33 | 30 / 32 | 21 / 30 | 38 |
| `whiteLab` | `whiteLab` | 36 / 42 (20 / 9) | 42 | 28 / 32 | 21 / 31 | 41 |
| `charcoal` | `darkElite` | 24 / 47 (8 / 11) | 42 | 19 / 36 | 9 / 36 | 23 |
| `navyGlass` | `nightGlass` | 25 / 52 (18 / 30) | 45 | 20 / 39 | 10 / 41 | 14 |

- **A dark floor lifts the ball and swallows navy.** `darkWalnut`, `charcoal` and `navyGlass` bring the ball to 35 and more, but the navy kit falls to 24 to 26, on
  `charcoal` its worst part to 8: dark floors need light attack kits, as in `cinematic3d` (`smokedOak` with white-gold).
- On `whiteLab` the white defence loses parts of its outline (worst 9): that floor wants navy against gold.
- `honeyMaple` keeps both kits two to five points better than `clearMaple`, but no floor hides the ball more (27 against 29).

There are ten floors, not eleven. Close-ups of cloth, skin, shoe, ball, net and floor next to the previous engine: sheet 04 of `tools/gev2/compare_final.py`. The older axis `sheets.py materials` (every wood, paint and glass on its own) has never been rendered.

## 8. Legibility of every style
Tactical camera, same frame, one run with the final clothes (23 December, 07:54 to 07:56 UTC). Limits: team dE 18 (its worst part 8), ball dE 25 (12.5 when dimmed or grey), digits 9 px and ball 7 px at 360 px width, blown 1 %.

| style | O / X (worst) | 45 % | grey | deuteranopia | ball: normal / grey / deut. | blown / crushed % | under a limit |
|---|---|---|---|---|---|---|---|
| `signatureV2` | 47 / 51 (16 / 27) | 36 / 39 | 28 / 38 | 49 / 53 | 28 / 9 / 15 | 0 / 0.54 | grey: ball dE 9.3; deut.: ball dE 15.1 |
| `cinematic3d` | 54 / 24 (22 / 8) | 40 / 18 | 50 / 17 | 51 / 22 | 29 / 8 / 22 | 0 / 0.09 | grey: team X dE 16.9; grey: ball dE 7.8; deut.: ball dE 21.5 |
| `tacticalPro` | 59 / 51 (19 / 24) | 45 / 39 | 38 / 42 | 61 / 53 | 39 / 17 / 27 | 0.01 / 0.03 | none |
| `signature` | 52 / 50 (12 / 33) | 38 / 38 | 29 / 41 | 52 / 51 | 24 / 8 / 12 | 0 / 2.34 | ball dE 23.9; grey: ball dE 8.3; deut.: ball dE 11.6 |
| `cinematic` | 36 / 15 (11 / 10) | 27 / 12 | 34 / 8 | 35 / 15 | 26 / 6 / 13 | 0 / 0.62 | team X dE 15.4; dim45: team X dE 11.5; grey: team X dE 8.3; grey: ball dE 6.3; deut.: team X dE 15.4; deut.: ball dE 13.3; cloth X: crushed 2.48 % |
| `tacticalStudio` | 51 / 57 (10 / 23) | 39 / 44 | 33 / 49 | 52 / 59 | 41 / 15 / 29 | 0 / 0.01 | none |
| `darkElite` | 59 / 49 (28 / 19) | 44 / 36 | 36 / 46 | 61 / 49 | 42 / 4 / 37 | 0 / 1.16 | grey: ball dE 4.2 |
| `whiteLab` | 51 / 62 (38 / 51) | 39 / 47 | 49 / 22 | 51 / 62 | 54 / 14 / 46 | 0 / 0.03 | none |
| `hybridBroadcast` | 63 / 53 (16 / 34) | 48 / 40 | 38 / 38 | 65 / 55 | 34 / 22 / 22 | 0 / 0.66 | deut.: ball dE 21.9 |
| `nightGlass` | 70 / 48 (38 / 24) | 53 / 37 | 39 / 43 | 72 / 48 | 44 / 5 / 42 | 0 / 0.19 | grey: ball dE 5.3 |
| `goldenHour` | 35 / 15 (13 / 10) | 27 / 9 | 32 / 13 | 33 / 14 | 24 / 10 / 10 | 0 / 0.05 | team X dE 14.6; ball dE 24.0; dim45: team X dE 9.1; grey: team X dE 13.2; grey: ball dE 9.9; deut.: team X dE 14.5; deut.: ball dE 9.8 |

- `tacticalPro` and its forerunner `tacticalStudio` break no limit; `tacticalPro` is the better one, the worst part of its navy outline is 19 against 10.
- `signatureV2` and `hybridBroadcast` are the arena looks that are safe for a play; both only miss the ball for colour-blind viewers, `signatureV2` also in grey.
  The older `signature` misses the ball limit in normal colours too (24) and presses 2.3 % of the picture into black.
- `cinematic3d`: the light attack is very clear (54); the royal defence on dark paint is over the limit in colour (24) and under it in grey (17). A look for hooks and endings.
- `cinematic` and `goldenHour` dress the defence in midnight and navy on dark paint: 15 and 15, under the limit in every version. Good for a mood, not for a play;
  they need a light defence kit before they may explain anything.
- `darkElite` and `nightGlass` separate the teams well (gold against ice on dark); there the ball lives from its colour only (4 and 5 in grey).
- `whiteLab` has the best ball of all (54) and the best outlines (worst part 38 / 51). Its defence wears gold: keep gold graphics away from the shirts.
- Court-level numbers of `signatureV2` (24 / 45, ball 28) come from the first run.

Phone size in this camera: ball 20 px, tallest digits 17 px at 360 px width; at court level 34 px and 24 px.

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

Flicker (`tools/gev2/flick.sh <style>`: one second of `gev2-spain`, still tactical camera, 30 frames, tier PRODUCTION; `blink.py`), with the new stands:

| look | pixels that blink, mean | worst frame | blinking all the time | brightness step | |
|---|---|---|---|---|---|
| `signatureV2` | 0.299 % | 0.411 % | 0.0000 % | 0.30 | PASS |
| `cinematic3d` | 0.349 % | 0.504 % | 0.0002 % | 0.26 | PASS |
| `tacticalPro` | 0.270 % | 0.389 % | 0.0002 % | 0.28 | PASS |

Stands alone, from court level and without lens blur (the worst case; `signatureV2`): still camera, 14 frames, 0.098 % blinking pixels against 0.097 % with the old
stands, mean change per frame 1.21 against 1.20 grey levels, PASS. In a pan (12 frames) the picture was followed at full size: the people look the same from frame to
frame, the change after following is 1.1 grey levels, as with a still camera. Nothing crawls.

Cost of the new stands: 1 to 3 % fewer triangles, about 100 more draw calls (section 4). Times of a whole frame could not be used, the machine was too busy: one run said
+80 %, but ambient occlusion, which cannot depend on the stands, rose by 65 % in it; the other said -25 %. Measure again with `engine_shots.py cost` on a quiet machine.

Known weaknesses:
- The matrix is one frame of one play from two cameras: enough to compare presets with each other, no promise for every play. Run `legibility.py frame` on
  the key frame of a new reel.
- Ball against wood for red-green colour-blind viewers and in greyscale stays the weakest number of `signatureV2` and `cinematic3d` (section 8).
- `cinematic3d` is no teaching look: the cobalt defence keeps dE 29 on average, but the weakest 10 % of its outline fall to 8 on the dark floor. Explain the play in
  `tacticalPro`.
- Shirt numbers do not identify players in the tactical camera on a phone: of five visible numbers two are taller than 9 px at 360 px width (at court
  level all five). Explanations need labels from the graphics layer.
- The lettering in the paint and on the apron reads from behind half court; from behind the baseline it stands on its head, as on a real court.
- People in the stands are simple bodies. They hold in the blur of the stands, at distance and at mid distance; within a few metres and in focus they read as people, but as people from a
  board game: no fingers, no folds, caps of hair without locks.
- Seconds per frame come from a machine shared by seven workers: compare values of one run only.

## 11. Commands
```bash
cd template && scripts/gev2-bundle.sh /tmp/gev2/bundle/look && cd ..
python3 tools/gev2/legibility.py styles --cam tactical,hero --serve /tmp/gev2/bundle/look --out /tmp/gev2/out/look/leg     # also: lights grades floors kits
python3 tools/gev2/legibility.py lights --time --serve /tmp/gev2/bundle/look --out /tmp/gev2/out/look/leg                  # with seconds per frame
python3 tools/gev2/legibility.py frame picture.jpg --mask mask.png --sheet phone.jpg                                       # one finished frame
python3 tools/gev2/sheets.py finals --cam tactical,hero --anim gev2/anim/gev2-spain.anim.json --play template/tactical/plays/gev2-spain.json --serve /tmp/gev2/bundle/look
python3 tools/gev2/sheets.py materials --style signatureV2 --anim gev2/anim/gev2-spain.anim.json --play template/tactical/plays/gev2-spain.json --serve /tmp/gev2/bundle/look
python3 tools/gev2/look_pages.py --frames /tmp/gev2/out/look/leg --out /tmp/gev2/out/look/sheets                            # 2000 px pages for the owner: 14 lights, 10 grades, 10 floors, 11 styles
tools/gev2/flick.sh signatureV2 tactical /tmp/gev2/bundle/look /tmp/gev2/out/look                                            # one second, still camera, blink.py
python3 -m pytest -q tools/tests/test_gev2_look.py
```
The measuring frame is the same spec with `"debug": "mask"` and the kits `maskO` / `maskX`; it must come from the same bundle as the picture (same poses).
Adding a look: new entry in `STYLES` that spreads `E2A_COURT`, then `legibility.py styles --only <name> --cam tactical,hero`; it is ready when no
limit is broken in the tactical camera.
