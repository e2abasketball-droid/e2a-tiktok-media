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
   leave a glow in the varnish that cannot be read and cannot win against a graphic.

Data: `court.varnish` = `{lobe, sheen, mirror}`: lobe 0.05 gloss, 0.075 satin (default), 0.12 to 0.2 matt; `sheen` = lamp streaks; `mirror` = strength of the
mirror image. `light.pool.lamps` = other lamp groups for a light set-up.

## 3. The E2A court
`court.identity`: `inlay` (thin gold line inside the key, round the centre circle, along the apron), `motto` (MORE THAN A GAME tone on tone in the paint,
fades out before the letters get smaller than a few pixels), `stain` (boards behind the three-point line darker: spacing reads at a glance),
`seams` (a giant ball round the centre logo; only for top views, see section 9). `court.logo`: `center`, `apron` (left and right of the baseline
lettering), `key`. The logo is always the 2026 file, never redrawn. `court.halo`: follow light on dark paint under every player.
The graphics layer lies above all of it; the contrast of motto and stain stays under the weakest graphic (motto 20 %, stain 13 %).

## 4. The house (`house: true` in an arena)
Two tunnels beside the basket, photographers and TV cameras on the baseline, table side (x > 0) with benches, staff, coaches and a scorer's table
with a light front, banners under the roof behind both baskets, a cube over the centre circle (not drawn when the camera is under or beside
it), roof steel that catches the lamps. Fans behind the basket wear navy, gold and white: an ordered background instead of confetti. Idle
motion of all people is a pure function of the clip time (sway, nod, claps, waves); after a made basket they get up for about three seconds.
Everything is E2A lettering or the logo: no sponsor, club or league marks.
