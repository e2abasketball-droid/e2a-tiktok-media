# E2A TRIPLE IMPACT — Creative research (2026-12-10)

Concept: **2-3 zone vs 3-2 zone — where the players stand and when each one is useful.** Three independent 9:16 reels on the
same teaching points (A Transformation = normal Reel, B Coaching Challenge = Trial 1, C Basketball Experiment = Trial 2).

Status labels: **[DATA]** read from Metricool (brand 7681319, read-only) · **[SOURCE]** read from a coaching source ·
**[HYPOTHESIS]** creative reasoning, not proven · **[AUDIT]** internal check of our own files.

## 1. What our own data says (Metricool, IG Reels, 10 Nov – 10 Dec 2026) [DATA]

127 IG reels exported read-only (views, reach, average watch time, 3-second skip rate, shares, saves, comments, likes).
Metricool does not tell trial reels and normal reels apart, so every figure mixes both. 119 reels had ≥ 1,000 views.
Rough grouping by caption keywords (manual rule, may misclassify a few reels):

| Group (≥ 1k views) | n | Median views | Median 3 s skip rate | Median avg watch | Median shares / 1k reach |
|---|---|---|---|---|---|
| Zone OFFENCE ("break / beat / attack / punish the zone") | 23 | 86,113 | 46.1 % | 14.6 s | 20.5 |
| Zone DEFENCE explainers | 5 | 39,177 | 48.9 % | 13.4 s | 17.3 |
| Pick-and-roll | 27 | 29,169 | 42.2 % | 14.8 s | 16.6 |
| Other | 64 | 21,968 | 40.7 % | 15.0 s | 10.1 |

Top 10 by views:

| Date | Views | Skip 3 s | Avg watch | Opening line |
|---|---|---|---|---|
| 15 Nov | 3,555,172 | 35.7 | 15.7 | One pick-and-roll. Two screens. |
| 3 Dec | 2,460,421 | 47.1 | 14.6 | The 2-3 zone looks safe... until these TWO screens hit. |
| 19 Nov | 2,076,583 | 36.5 | 15.5 | One pick-and-roll. Two screens. This is Spain. |
| 29 Nov | 1,776,343 | 36.6 | 17.2 | Stop passing around the 2-3 zone. |
| 2 Dec | 1,218,931 | 49.5 | 17.3 | STOP passing around the 2-3 zone. |
| 3 Dec | 1,137,632 | 35.9 | 15.3 | Two screens. Three ways to score. |
| 15 Nov | 1,047,077 | 34.8 | 14.9 | One pick-and-roll. Two screens. |
| 29 Nov | 988,451 | 35.9 | 16.2 | One catch. Three ways to punish a 2-3 zone. |
| 5 Dec | 385,654 | 45.9 | 13.0 | One pass. Watch the whole zone shift. |
| 1 Dec | 354,607 | 29.8 | 22.9 | HOW WAS THAT NOT A FOUL?! |

Patterns that the data supports (correlation only, small groups, no causal claim):
1. Zone **offence** reels have had higher median views than zone **defence** explainers (86k vs 39k, n = 23 vs 5). This
   project is a defence comparison, so the topic starts from the weaker group. Earlier direct examples: "If only ONE defender
   moves" 39k; its trial "One moves or five?" 253k; "A 3-2 zone is a wall" 86k; "1-3-1 explained" 17k.
2. Many top openings use a **number contrast** ("One X. Two Y.", "One catch. Three ways"). Version A's line "Move one defender
   and everything changes" uses the same device.
3. The highest-view reels sit at 35–37 % three-second skip; most reels sit at 40–50 %. We cannot say why from this data.
4. Shares per 1k reach are highest in zone-offence reels; "One pass. Watch the whole zone shift." had 22.1.

Not supported by the data, so not claimed: any retention forecast, any "this version will win", any effect of music or camera.

## 2. Tactical sources (read for teaching accuracy, nothing copied into the reels) [SOURCE]

- basketballforcoaches.com, 2-3 zone page (read through the user's browser; the cloud DNS blocks it): two guards near the
  elbows, forwards just outside the blocks, centre in the middle of the key; strength = it "protects the paint"; main
  weakness = good outside shooting, the trade-off made to pack the paint; corners are covered by the forwards (bumping).
- Same site, 3-2 zone page: three players across the free-throw line, wings deny the wings, the middle player denies the
  high post; the top of the key is NOT pressured (the difference from a 1-2-2); the two posts are responsible for the
  corners; noted weaknesses: penetration and rotations "especially to the corners".
- coachesclipboard.net, 3-2 zone offence page: "Attack this zone from the corners"; the low defender covers the corner.

Nuance kept in every version: the 3-2 puts more defenders near the **wings**, it does not "stop shooters"; the scripts say
"more pressure on wing shooters, but the corners need attention", which is what the sources describe.

## 3. How these became the plays (E2A_ZONE_COMPARISON_MASTER) [AUDIT]

`tactical/specs/_gen-ti.py` builds ten plays on ONE shared offence (O1 top, O2/O3 wings, O4/O5 corners); only the
defence changes. States A–I + M2M are saved in `tactical/episodes/ti/states/TI_STATES.json`.
`tools/ti_validate.py` = 116/116 PASS; the generic tactical test (`scripts/test-play.mts`) = 117/117. What it proves:
- 2-3: 3 defenders within 3.5 m of the rim at the set, 0 on the wings; 3-2: 2 near the rim, 2 on the wings; the 3-2 is not
  a 1-2-2 (nobody pressures the top), the middle player sits on the free-throw line.
- Rim attack: in the 2-3 the low defenders help while X4 stays home, so the kick-out meets a 1.2 m closeout; in the 3-2 the
  corner post has to step up to help, so the same kick-out meets a 4.3 m closeout.
- Wing catch: 2-3 closeout from the elbow = 2.0 m at the catch (contested three); 3-2 wing defender is 1.0 m away at the
  catch, the ball swings to the corner and the post runs 3.0 m to close out.
- Human limits: peak speed ≤ 7 m/s, acceleration ≤ 10 m/s², no body overlap, in-bounds, one continuous ball.

## 4. Creative direction per version [HYPOTHESIS]

| | A — Transformation | B — Coaching Challenge | C — Basketball Experiment |
|---|---|---|---|
| Promise | One move changes the defence | You are the coach | A fair test: only the defence changes |
| Hook frame | 2-3 with live 2 / 3 numbers, X5 outlined | A real layup + "+2", then again | Overhead 2-3 packing the paint, ball to the wing |
| Camera | One elevated diagonal camera (same scale) | 4 cameras (broadcast, high, tight, diagonal) | Near-overhead + stacked comparison views |
| Signature effect | Live zone morphing (real play) | Decision cards 2-3 / 3-2 + freeze YOUR CALL | Blueprint mode + lab table of measured distances |
| Rhythm | 14 shots, calm | 13 shots, fast, +2 / +3 scores | 9 shots, methodical |
| Music | cine_a (cinematic) | trap_a (energetic) | drive_b (modern) |
| Length | 40.0 s | 38.8 s | 40.25 s |

Principles used from general short-form practice (no third-party footage or edit copied): answer the hook visually in the
first 3 s, one visual idea per moment, text that works without sound, end on a question that invites a comment.
