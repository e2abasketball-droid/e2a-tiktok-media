# COMPARISON: the engine of today's videos and Graphics Engine V2

> V2 against V2.1 (same play, same camera, same second): `BENCHMARK_RESULTS.md` §6 and `STATUS_V21.md`. This page is the engine of today's videos against V2.

Same play, same second, same camera. Measured on 23 December 2026. Where the old engine is better it says so.

**In short.** The new engine is better at feet, contact of bodies, hands of defenders, ball flight, size of the players who matter, court and light. The old engine is better at contrast of shirts
and ball in near pictures, preparation, the start of a render and an empty background. The hardest jolts of the body are the same in both. Faces in close-up and the nearest spectators of the new
engine still look like a game.

## 1. What was compared

| | old | new |
|---|---|---|
| source | newest production branch, `claude/project-thread-cjfmqm` (The Last Man V002/V003, Zone Overload V002, 20-21 Dec) | this branch |
| picture | `Tactical3D`, V3.3 athletes with every fix the plays ask for (`v33legs` too), `look2` of those reels (sport2 lights, premium athletes, ambient occlusion, 1.5x supersampling, ACES 0.97, fog 44-120), its own vignette, 1.02 contrast of its edit on the sheets | `Gev2Clip` / `Gev2Edit`, tier `PRODUCTION`, look `signatureV2` unless a label says another |
| graphics, titles | written exactly as the generators of those reels write them (`lm2_lib.py`, `_gen-lm2-plates.py`, `E2ACinematic`) | `vfx/`, `edit/` |
| plays | `gev2-spain`, `gev2-hammer`, `gev2-zone23`, `gev2-iso`, `gev2-rotation`: files of today's format, both engines read the same file | the same |
| camera | the same orbit keys: `src/t3d/camera3d.ts` is used by both | the same |

`python3 tools/gev2/compare.py old-bundle` rebuilds the old engine from its branch (46 s; the bodies come out byte for byte the same).

Limits, so that nobody reads more into the numbers than they say:

- The judges of bodies and ball were written while the new engine was built. They use one rule for both files and trust no label in a file, but they look for the faults the new engine set out to remove.
- Five plays made for this project, not the published videos.
- State of the engine: numbers of bodies, ball and framing from the motion files of 23 December, 07:08 UTC (contact of the screens and a real lob: Spain, hammer; the other three plays are those of
  05:51). The rows of the picture were measured on pictures of 03:55 and the looks of that morning. Whoever changes motion or looks later runs the commands again, the numbers do not follow by
  themselves.
- The Spain play was edited afterwards (the lob leaves at 3.48 s instead of 3.92 s). Its old bodies were measured with the play they were made from.
- The attack is white in the old engine and navy in the new one. The contrast rows compare what a viewer sees, not one shirt under two lights.
- The machine was shared by eight workers: seconds per frame are for comparing, not for planning.

## 2. Numbers

`N` = `python3 tools/gev2/compare_numbers.py`. Sums over the five plays, unless it says largest or mean.

| | old | new | better | command |
|---|---|---|---|---|
| **Bodies** | | | | |
| planted foot, largest drift | 25.8 cm | 1.5 cm | new | `N bodies` (`motion/slide.py`) |
| slides over 2 cm / over 4 cm (785 and 827 stances) | 46 / 21 | 0 / 0 | new | same |
| speed of the planted foot, largest mean of a play | 6.1 cm/s | 1.5 cm/s | new | same |
| feet inside each other, frames of all players | 2269 | 30 | new | same |
| shins crossing, frames | 447 | 9 | new | same |
| joints past their limit, frames | 37 | 0 | new | same |
| jumps of the whole body / of single bones | 0 / 148 | 0 / 14 | new | same |
| players completely still, player-seconds | 42.7 | 0.0 | new | same |
| two players moving as copies, largest share of time | 53 % | 13 % | new | same |
| bodies through each other, frames | 52 | 0 | new | `N bodies` (`motion/behaviour.py`) |
| contest: hand of the defender over his shoulder | 14 to 24 cm **below** | 47 to 54 cm above | new | same |
| pairs in step, largest share | 87 % | 76 % | new, a little | `N bodies` (`motion/slide.py`) |
| largest acceleration of the pelvis | 52.8 m/s2 | 65.0 m/s2 (one jolt of X5 at 7.5 s of `gev2-rotation`, in no film; 52.5 without it) | **old** | same |
| palm to ball while a player holds it, 90th percentile | 19.4 cm | 22.8 cm | **old** | same |
| largest jerk of a wrist (thousand m/s3) | 148 | 232 | **old** | same |
| **Ball** | | | | |
| errors / warnings (gravity, bounce, hands, travel, rim) | 62 / 29 | 0 / 6 | new | `N bodies` (`ball/validate.py`) |
| **Framing**, 15 shots, the same players who matter. Old automatic framing with its two rules: last zone reel (Zone Overload V002, one still frame, rim included) / nearest rule (The Point Guard V3, goes along) | | | | |
| height of a player who matters, mean | 11.0 % / 20.3 % of the frame | 26.2 % | new | `N framing` (`gev2-cam.mts check`) |
| the smallest of them, mean of the shots | 10.2 % / 18.0 % | 22.1 % | new | same |
| whole body in the frame, share of the time | 100 % / 97 % | 100 % | same / new | same |
| ball in the frame | 98 % / 79 % | 90 % | **old zone rule** / new | same |
| hidden behind others | 0.7 % / 2.3 % | 1.4 % | **old zone rule**, small / new, small | same |
| **Picture**, medians of finished pictures of both engines. Contrast = colour distance (CIE Lab) of the shirt or the ball to what lies directly beside it | | | | |
| two tactical pictures: attack / defence / ball | 29 / 44 / 26 | 38 / 46 / 33 | new, defence the same | `N pictures light-wide who` |
| seven near pictures: attack / defence / ball | 49 / 55 / 62 | 27 / 38 / 57 | **old** | `N pictures light-close dribble crossover screen closeout shot finish` |
| the worst near case | attack 4 (white shirt on pale wood, `screen`) | attack 3 (navy shirt before the stands, `dribble`) | none | same |
| floor lines at 360 px, tactical / near (lightness steps) | 22 / 16 | 20 / 26 | same / new | same |
| numbers at 360 px, tactical / near | 70 / 63 | 71 / 74 | same / new | same |
| crushed pixels | 0.0 % | 0.7 %, at most 3.1 % | **old**, small | same |
| blown pixels | 0.0 % | 0.0 % | same | same |
| **Cost** | | | | |
| rendering, the same 14 moving pictures 1080x1920, one job directly after the other (load 3 to 4) | 1.13 s/frame, 20 s with the start | 1.25 s/frame, 25 s with the start | **old**, a little | `N cost` |
| rendering, 31 still pictures of the sheets out of five plays, start included | 52 s | 82 s | **old** | `compare.py old-cells` / `new-cells` with an empty `cells/` folder |
| work before the first picture, one play | none | 39 s for bodies and ball, 3 to 8 s for the bundle | **old** | `time python3 tools/gev2/bodies.py gev2-spain --out DIR --jobs 1`, `scripts/gev2-bundle.sh` |
| files in `public` | 22 MB | 32 MB, and 2.0 to 2.4 MB per play | **old** | `du -sh template/public/players3d template/public/gev2` |
| lines of code: engine / tools of the engine | 17 740 / not counted | 7 910 / 26 900 | - | `wc -l` over `src/t3d`; `src/gev2`, `tools/gev2` |

## 3. What got worse, and what did not change

- **Shirts and ball stand out less in near pictures.** The lane is navy, boards and stands have colour, and the attack wears navy in `signatureV2`. A layup in front of
  the boards is the worst case (attack 69 to 8, ball 79 to 57). From the tactical camera nothing is lost. Way out: for low cameras under the basket take a look that
  dresses the attack in white (`cinematic3d` does) or put `kits` the other way round for the whole piece.
- **On a phone only `tacticalPro` passes everything** (sheet 11, the tactical picture at 360 px; our own limits: 18 for shirts, 25 for the ball): attack 43, defence 44, ball 32; in grey the teams still pass (28 and 26), the ball does not (20).
  `signatureV2` keeps the teams apart (37 and 48) but the ball stays at 20 (old engine 15): mark it when it matters. In `cinematic3d` the navy defence disappears on the navy lane (15): hooks and
  finishes only. At 40 % brightness no look reaches 25 for the ball.
- **Hands are busier** (jerk 148 to 232) and **not nearer to the ball** (90th percentile 19 to 23 cm). Shots and layups are still the whole-body motion of V3.3
  (MOTION_V2.md, section 4), only hands, ball and landing are new.
- **The largest jolt of the pelvis is not smaller** (52.8 and 52.5 m/s2, and one of 65.0 in `gev2-rotation` that no film shows), and two players still move in step for 76 % of the time (87 % before).
- **Faces.** The old face has no eyes; the new one is a person, but in a close-up still a person from a game: painted stubble, dark eyes with little life.
- **Spectators near the sideline.** When the camera looks at a corner from the side the first rows are sharp and look like shop dummies (sheet players, face; sheet
  movement, catch). LOOK.md says no sharp close-ups of the crowd; a corner catch asks for a camera that has the floor or distant stands behind the player.
- **More things can get into the picture**: shot clock, banners, scoreboard, heads of the front row. Two cameras of these sheets had to move for that reason.
  The old hall had nothing that could. The score cube hid the whole play from the old wide framing (camera high behind the centre circle); since this comparison it is not
  drawn for such a camera (`Arena.tsx`).
- **The letters of the hall compete with words.** Boards, baseline and emblem carry text exactly where titles and labels stand in 9:16 (sheet type, chapter and player; the third chapter of the
  before/after video). Put the word in front of the crowd or of quiet wood, or lay a `shade` under it (EDIT.md). The old hall had no letters at all.
- **The smart camera pays for its size.** The rule of the last zone reel keeps the ball in the frame 98 % of the time, the smart camera 90 %: its detail shots look at a
  screen and leave the ball outside (mean of three shots: hammer 72 %, Spain 83 %). The shot before and after must say where the ball is.
- **Its plan is a draft.** The check only knows the faults it was taught: an earlier version put the scorer of the Spain play half behind a defender and passed. A person has to look at every
  automatic shot.
- **Rendering is not cheaper.** A moving frame costs about a tenth more (1.25 against 1.13 s). The start is heavier, because every play is a world to load: 31 single pictures from five plays
  took 82 s against 52 s. On the busy machine both needed up to 2.8 s per frame.
- **Preparation.** The old engine works out the bodies while it renders: one play file is enough. The new one needs the baked motion first (`tools/gev2/bodies.py`,
  2.0 to 2.4 MB per play) and a fresh bundle when anything in `public` changes. A play that is edited and not baked again shows the old movement.
- **More to look after**: 32 MB in `template/public/gev2`, a motion library made from the CMU database, bodies made from MakeHuman, Blender to build the athletes
  again (LICENSES.md; all of it may be used commercially). The old engine has 22 MB of its own players and none of that.

## 4. What the old engine does better: keep it

- **Every published or approved video stays in the old engine.** Nothing of it was changed: `git diff --name-status 1ce938d~1 HEAD` shows new files only. A correction there needs
  no baking and no new look.
- **White attack against dark defence** in low cameras: easier to find than the navy attack (section 3).
- **One still frame with everybody and the rim** for the first look at a set. The players are small (11 % of the frame), but nothing is missing. The new engine can film it
  too (preset `halfCourt`); a piece should not lose it.
- **An empty background.** Nothing competes with the play. For explanations the new engine has the same quality only in `tacticalPro`, not in the full hall.
- **Flat labels.** A white plate with navy letters is read at once on any ground. The new labels stand in the scene without a plate and need the darker floor or the
  dimmed picture around them.
- **Dashed lines for a possible pass**, on a dark line, are quiet and clear. Tip for old generators: `pass_arrow()` of `lm2_lib.py` gives the line two points only, and
  `ribbon()` in `overlays3d.tsx` switches dashes from point to point, so the line comes out whole or not at all, depending on its length. A point every 0.1 m gives the
  dashes (that is how the old picture on the sheet `graphics` is made).

## 5. The pictures

### 5.1 Sheets of the final report (for the owner, in Spanish)

`tools/gev2/compare_final.py` builds them in the E2A palette with Anton and Inter: 2,160 px wide, under 1.5 MB, ANTES in quiet blue, AHORA in gold, and at the foot of every
before / now sheet what is better and where the old engine wins.

```bash
cd template && scripts/gev2-bundle.sh /tmp/gev2/bundle/final && cd ..
export GEV2_LEG=/tmp/gev2/out/final/leg GEV2_FINAL=/tmp/gev2/out/final GEV2_COMPARE=/tmp/gev2/out/final/cmp
python3 tools/gev2/legibility.py styles --serve /tmp/gev2/bundle/final --out $GEV2_LEG      # frames for 09, the same with `lights` for 10
python3 tools/gev2/compare_final.py all --serve /tmp/gev2/bundle/final                      # or: 04 05 ...; finished pictures are kept
```

| sheet | shows |
|---|---|
| `01_jugadores` | whole body, face, dribbling hand, the five attackers |
| `02_pistas` | half court, basket, floor, hall; the court in the three final looks |
| `03_iluminacion` | one near and one tactical picture: old light, Signature, Cinematic, Tactical Pro, with the contrast of attack, defence and ball |
| `04_materiales` | jersey, skin, shoe, ball, net, floor from 1.4 to 2.5 m: the same crops |
| `05_movimiento` | eight poses in a row of a crossover drive (iso, O2, every 0.16 s) and of a defensive slide (zone, X4, every 0.12 s) |
| `06_camara` | four moments with the automatic framing of each engine; the only sheet with two cameras |
| `07_efectos` | ball in the air, screen contact, free player, attention |
| `08_representacion_tactica` | who has the ball and the roll (Spain), the help and the read (Hammer): the same idea drawn by both |
| `09_estilos` | the eleven styles, same frame, what each is for |
| `10_luces` | the fourteen light set-ups on one scene with their contrast figures (`legibility.py lights`) |
| `11_movil` | the tactical picture at 360 px, at 40 % brightness and in grey, old engine and the three final looks, with the figures of the same measure |

The figures on the sheets are measured while the sheet is built, never typed: contrast of 03 and 11 from the picture itself (`compare_numbers.py`, the same measure for both engines), 05 and 06 from
`compare_numbers.py bodies` and `framing`, 10 from the light laboratory. A sentence such as "the only look that passes" is printed only when it is true for the pictures on the sheet.

Bodies on the sheets of 07:30 UTC: 05, 07, 08 and the film with the last ones (contact in the screens, the higher lob), the others with those of 05:51 UTC (same players, shoes and looks).
The commands above, run once with the final bundle, bring the rest up to date: some 60 new pictures, about 7 minutes of rendering in holds of under a minute (estimated from 4.5 s per picture).
With `GEV2_COMPARE` on the folder of the last run its pictures of the old engine are used again; an empty folder adds about 50 of them.

One picture alone: `python3 tools/gev2/compare_final.py cells m-shoe [--old] [--dev]` (`--dev`: half size, cheap, to judge a camera). New bodies or looks: point `GEV2_ANIM` to them, make a
new bundle, run the sheets again. A picture is rendered again only when its bodies, play, camera, graphics or bundle changed.

**The film of the styles** `tools/gev2/pieces/styles_film.py`: the on-ball screen of the Spain play up to the catch of the lob in all eleven styles, the same three seconds, camera and bodies, one
look every six beats of cine-09, 33.6 s, 720 x 1280. The same time map for all on purpose: the eye compares looks only when nothing else changes. `--only signatureV2,hybridBroadcast` makes a part
of it, to look at a change without the whole film.

What did not work, so that nobody tries it again:

- a camera with typed coordinates for the film: it cut the ball handler; the solved camera (`gev2-cam.mts preset ... elevated` with a fixed direction) keeps everybody inside. Without a fixed
  direction the solver swings at 4 m/s;
- player tags right over the heads (they fall on the letters of the boards), at the feet (too dim on the wood) or as a `callout` (a third graphic next to the score bug and the name of the look:
  the lint refuses it). What reads: a label of the scene with a stem, beside the player on the dark stands, one player after the other;
- a camera from the middle of the court for the film: the score bug lies on the backboard and the emblem on the floor is cut by the lower edge. From 30° at the side, with 30 % of the height
  free above the basket, both are solved, and the clock of the hall and the clock of the bug show the same second. The defender who chases the ball belongs to the solved group: without him
  his shoe runs into the name of the look;
- the defensive slide of the iso (the attacker stands in front): the wing of the zone has nobody before him;
- all poses of a move in one picture: eight tiles with a camera that goes along can be compared, a pile of bodies cannot.

### 5.2 Working sheets (English, more moments)

All of them are built again from one command each, into `/tmp/gev2/out/compare/` (finished pictures are kept, so a second run costs nothing):

| sheet | shows | command |
|---|---|---|
| players | whole body, face, hands, five attackers | `python3 tools/gev2/compare.py sheet players` |
| movement | dribble, crossover, screen contact, closeout, shot, landing, catch, finish | `... sheet movement` |
| court | half court, floor, basket, hall | `... sheet court` |
| light | one picture, old and three final looks, near and tactical | `... sheet light` |
| camera | old automatic framing against the smart camera, three moments of three plays, all in the new engine | `... sheet camera` |
| graphics | ball and defender, roll, help, the read | `... sheet graphics` |
| effects | ball in the air, screen contact, free player, attention | `... sheet effects` |
| type | the promise, chapter, a player, the floor | `... sheet type` |

The moving comparison is `tools/gev2/pieces/before_after.py` (31.5 s, eight chapters). Its old half are pictures of the old engine on the same time map and the
same camera keys (`python3 tools/gev2/compare.py plates`), so the change in the middle of a chapter runs on without a jump.
`python3 -m pytest -q tools/tests/test_gev2_before_after.py` checks exactly that.

To compare another moment add one line to `cells()` in `tools/gev2/compare.py` (play, second, camera, what each engine draws) and name it in `SHEETS`.
