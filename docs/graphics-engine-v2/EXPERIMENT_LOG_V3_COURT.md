# V3 · Floor and hall: test log

Question: what can change so that a viewer sees the difference in the WIDE views, where a player is 170 pixels high and the floor is more than half of the picture?
Reel used: `e2a-zone-offense-remaster` (frames 352, 430 = tactical view; 530, 690, 868, 955 = close). Same camera, players, pose and light in every pair. Read in stills.

| # | Test | Result | Kept |
|---|---|---|---|
| C1 | Plates of a portable floor (1.22 x 2.44 m, running bond, tone 0.05, joint 0.3) | Quiet, credible; hardly seen alone | yes |
| C2 | `courtMaple` instead of `courtMatt` in the tactical look | The biggest step in colour: beige card becomes maple | yes |
| C3 | Light banks in the varnish, strength 10, blur 0.075 per metre | Not visible | no |
| C4 | The same, strength 40, blur 0.035 | Clearly visible, too strong round the centre circle and under the subtitle | no |
| C5 | Strength 40, blur 0.02, banks 1.2 x 3 m | Hard white tiles | no |
| C6 | Strength 25 on `honeyMaple` | Too orange beside the ball | no |
| C7 | Strength 26, blur 0.028, cap 0.28 | Good on wood; the key stays dead because no bank hangs behind the baseline | no |
| C8 | Style `hybridV3` with the same floor, wide view | Greyer paint, darker stands, less contrast between teams and floor than `tacticalV21` with this floor | no |
| C9 | Two lobes (62 % clear top coat, 38 % satin) | Bright core with a soft edge, closer to a real floor | yes |
| C10 | Field of banks 16 x 34 m (also over the stands) | Key and apron shine too: the largest gain in the close finishes | yes |
| C11 | Paint broken by the boards like bare wood | Scratches of light on the blue | no |
| C12 | Paint five times smoother than wood | Whole, soft lights on the paint, as in a real arena | yes |
| C13 | Mirror image: cap 0.6, fade 1.6 m, share on paint 0.9 (close views) | Letters of the LED boards and legs come back in the floor | yes |
| C14 | Mirror fade 3 m | Faces and stands come back too, restless | no |
| C15 | Tilt of the boards fades when a board is only a few pixels wide | Second difference in time 11.1 -> 10.8 (V2.1 floor: 7.8, with a fifth less detail) | yes |
| C16 | Cap as a hard ceiling (steps C4 to C15) seen from above in the hook | A flat grey tile on the blue paint | no |
| C17 | Soft knee towards the cap, blur 0.06 to 0.08 | No tile, but the lights are gone | no |
| C18 | Soft knee, blur 0.045, strength 48 close and 36 wide | Lights with a core and a soft edge, on wood and on paint | yes |
| C19 | Stand of a professional basket (`ball/stand.ts`): tapered arm with lettering, two lower arms, gas spring, plates, bolts, aluminium frame, piping on the pads; navy #16305F | The black beam across the finishes is gone, but under the warm lamps this navy turns grey-black and the rails behind the glass cross the small square | changed |
| C20 | Same, arm #1C4A9C, cooler aluminium, no rail behind the small square | Reads as painted steel of the house from all four cameras; the chrome rod ends in one white pixel spot | changed |
| C21 | Same, rod goes into the arm, rougher chrome | No spot; same picture at 690, 868, 925, 960 and in the wide view; no measurable cost | yes |
| C22 | Lights as in C18, but over the paint seen from above (hook) and at eye level (second finish) next to the brief's own words ("avoid the look of a mirror or of a wet floor") | A haze on the blue paint from above and stripes like water in front of the shooter | changed |
| C23 | Same, strength 10, cap 0.3, varnish cap 0.45 | From above only a breath of light; at eye level two soft stripes, letters and legs still come back | yes (strength 12 and 14) |
| C24 | Same, strength 6, cap 0.24 | Clean, but the floor is nearly the one of V2.1 again | no |
| C25 | Court, board and ring measured on the picture (`tools/gev2/qc/scale.py`, 17 measures of the FIBA rules) | No edge more than 1 cm from the rule; the ring stands 8 mm high (its middle, not its top, is at 3.05) | kept as a test |
| C26 | Picture drawn at 1.5 and at 2 times the size and reduced (`px`) | Smoother net, hands, numbers and soft shadows without grain; 2 is only a little better than 1.5 | 1.5 for the wide views of a final |
| C27 | Three viewers who did not know which picture was which (30 answers, frames of the finished reel) read the lights of C23 on the blue paint and on the wood seen from above as fog, stains or a dirty lens, in 5 of 10 frames | The most repeated complaint about V3 | changed |
| C28 | No lights at all (`k: 0`) | Clean from above; at court level the wood loses its shine, which the same viewers praised | no |
| C29 | Lights on the wood only (`banks.paint: 0`) | The key is clean; from the high camera two pale patches stay on the wood behind the arc | changed |
| C30 | Wood only, and only as the camera goes down (`banks.paint: 0, banks.high: 0`; 52 to 60 degrees from above: none, 73 degrees: most of them, court level: all) | Clean floor in the tactical views and in the hook, shine of the wood in the low views. Looked at in frames 20, 60, 84, 160, 300, 390, 505 beside C23. A style that does not name the two keys draws the same bytes as before (frame 505). The inside finish of the reel, a raised camera over the key, still showed two pale patches on the paint (frame 850): redrawn with the two keys as well | yes |

**Values** (options of `CourtCfg`, off by default: a style that does not name them draws exactly as before)

- wide: `wood courtMaple, panels {tone .05, seam .3}, varnish {cap .42, fade 1.1, mirror 1, paint .8}, banks {k 14, blur .04, cap .3, hx .4, hy 1.1, field [16, 34], paint 0, high 0}`
- close: `panels {tone .05, seam .3}, varnish {cap .45, fade 1.3, mirror 1.1, paint .8}, banks {k 12, blur .035, cap .32, hx .4, hy 1.1, field [16, 34], paint 0, high 0}`

Both also take `arena {hoop: 'pro'}` (C21). They are in `tools/gev2/pieces/looks.json`; `tools/gev2/pieces/upgrade.py edit.json new.json --look v3` puts them on any finished edit.

Players hide the banks behind them (`uBody`, dark streaks from the feet towards the eye). The banks follow the house light (`power()`).
Open: the reflected banks are a regular grid, not the lamps of the truss that the camera can see in the roof.
