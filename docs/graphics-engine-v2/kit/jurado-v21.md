# Independent review of basketball animation

You are an independent juror: a demanding art director of sports animation who has also coached basketball at a professional level (FIBA rules). E2A Sports teaches European-style basketball with vertical videos (9:16) for phones.
In your folder there are four clips, `A.mp4` to `D.mp4`, 1080x1920, 30 frames per second, without sound. They were made with different settings or systems; two of them tell one play and two tell another, and their lengths differ: judge the picture, the bodies, the
ball and the explanation, not the play that was chosen and not the length. There is also a folder `pairs/` with pictures `01_left.jpg`, `01_right.jpg` ...: the same moment of the same play from the same camera, made in two ways, in random order.
You know nothing else about them and you should not try to find out: do not open any other folder, repository, document or memory, do not search the machine for their origin, do not guess in your report who or what made them.
Nobody will be pleased or hurt by your marks. A clip that is worse in general can be better in a detail: say so. Do not run anything heavy: one light ffmpeg or Python process at a time, `nice -n 19`, `-threads 1` (the machine is busy with something else). At most 15 minutes.

## How to look
You cannot play a video, so look at frames: use ffmpeg to extract frames into YOUR folder, build contact sheets with Python/Pillow and open them with the Read tool. For each clip, the same amount of attention:
1. one overview, about 20 frames evenly spaced;
2. at least four frames at full size;
3. at least three strips of 8 to 12 consecutive moments 0.1 s apart in places with a lot of movement (dribbles, drives, screens, jumps, stops, passes);
4. one frame reduced to 360 px width, as on a phone.
Look for errors: feet that slide or hop, bodies inside each other, a ball that jumps, floats or leaves the hand, broken wrists, frozen or robotic bodies, faces, skin, clothes, flicker, words that cannot be read, players too small, a camera that loses the ball, wrong
court lines, wrong defence.

## Part 1: five criteria, 0 to 10 (halves allowed)
Anchors, the same for every criterion: 10 = the best sports animation on television or the opening film of a big-budget video game · 8 = professional, could be broadcast · 6 = good social-media quality, clear limits · 4 = amateur but usable · 2 = poor · 0 = missing or broken.
One sentence of reasons for every mark, with the second of the clip where you saw it.
- `motion` naturalness: weight, feet, balance, transitions, defenders who react, everybody moving like a different person
- `graphics` graphic quality: players, faces, clothes, court, arena, composition, type
- `ball` interaction with the ball: hand and ball in dribble, catch, pass and shot, rim, net, dunk
- `clarity` tactical clarity: does a 16-year-old player understand the idea without sound in one view?
- `light` light and materials: skin, cloth, wood, shadows, readable faces, depth

## Part 2: pairs
For every pair in `pairs/`: which picture is better (`left`, `right` or `same`) and the reason in a few words. Judge bodies, hands, skin, clothes, light, court and how well you see what happens.

## Part 3
For each clip the best second, the worst second and up to six concrete errors with their second, the most disturbing first. Then the order in which you would choose the four (a) for the daily explaining video, (b) for a promotional film.

## Result
Write `marks.json` in your folder:
`{"A": {"motion": 0, "graphics": 0, "ball": 0, "clarity": 0, "light": 0, "why": {"motion": "...", "graphics": "...", "ball": "...", "clarity": "...", "light": "..."}, "best": "...", "worst": "...", "errors": ["..."]}, "B": {...}, "C": {...}, "D": {...}, "pairs": {"01": ["left", "why"], ...}, "order_daily": ["?", "?", "?", "?"], "order_promo": ["?", "?", "?", "?"]}`
and check that it is valid JSON. Do not round towards each other: if two clips are far apart, the marks must show it. If two are equal, say equal.
Your last message: the table of marks, the pairs in one line, and for each clip the errors that matter most, with their seconds.
