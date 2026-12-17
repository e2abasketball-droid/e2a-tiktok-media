# QC report — Project Triple Impact (2026-12-10)

## 1. Basketball (before any pixel)
- `tools/ti_validate.py`: **116/116 PASS** (human speed ≤ 7 m/s, acceleration ≤ 10 m/s², spacing ≥ 0.55 m, in bounds, one
  ball, pass speeds/lanes, 2+3 / 3+2 lines, 3-2 is not a 1-2-2, rim and wing counts, help in front, closeouts).
- `scripts/test-play.mts` generic tactical test on the 10 plays: **117/117**.
- Remap check (every shot): playback 0.25–1.0× real speed, freezes allowed, the only reverse play is the marked REWIND in A.

## 2. Technical (rendered masters)
| | A Transformation | B Coaching Challenge | C Basketball Experiment |
|---|---|---|---|
| Format | 1080×1920, 30 fps, H.264 yuv420p, AAC | same | same |
| Length | 40.00 s (1,200 fr) | 38.76 s (1,162 fr) | 40.25 s (1,207 fr) |
| Loudness | −14.0 LUFS, LRA 3.0, true peak −1.6 dBTP | −14.0, LRA 3.6, −1.7 | −14.1, LRA 3.5, −2.0 |
| Black frames | 0 | 0 | 0 |
| Render failures (tiled/dark) | 0 | 0 | see note C1 |
| Frozen-frame blinks | 0 | 0 (1 gold dip = the card pick, intended) | 0 |
| Framing check (required players in the safe area) | OK (hook: tight on the zone, corner O5 out by design) | OK; "SMALL" warning on 3 wide tactical shots | see C2 |
| Voice gaps (audio-gap-audit) | 0 artificial, 0 digital silence, 0 sync | 0 / 0 / 0 | 0 / 0 / 1 sync note (C3) |
| Ball-bounce SFX | none (bed rendered with --no-sfx) | none | none |

Notes
- C1: the flicker tool flags as "dark" the frames under the intended navy scrim of the lab tables (19.0–20.3 s, 33.9–37.4 s);
  checked by eye, they are not render failures.
- C2: first C render had tiny players in the full-screen overhead shots and the final comparison rendered as one view.
  Fixed (camera turned 90°, baseline on the right, players ~1.7× bigger; comparison split restored) and C re-rendered.
- C3: around "corners need attention" the word timings run ~0.3 s late; subtitles stay readable (group shown as a whole).
- B: the 1.8 s "THAT'S THE 2-3" broadcast shot showed an empty dark band at the bottom in the first render; camera
  raised and frames 0–799 re-rendered.

## 3. Owner-requested tests (internal, no real viewers available)
**First three seconds audit**
- A: frame 0 = the 2-3 with gold line bands and the numbers 2 / 3 + "ONE DEFENDER."; "one" (0.65 s) lands on the gold
  outline of X5; at "everything changes" (2.2 s) X5 starts to run up and the four others adjust. The promise is visible
  before 3 s.
- B: frame 0 = a live drive and layup, "+2" at the make, then a second possession on the other side labelled NEXT
  POSSESSION / AGAIN (1.45 s), freeze + YOUR CALL on "you" (2.7 s). Problem → question in under 3 s.
- C: frame 0 = overhead 2-3 with the packed paint (cyan) and "WHY DOESN'T EVERY TEAM DEFEND LIKE THIS?"; the ball reaches
  the wing at ~2.6 s with a red ring and a live distance to the late defender. The question and the hint of the trade-off are
  on screen by 3 s.

**Mobile, no sound** (watched at phone size, muted): the story is carried by titles/chips + subtitles in all three:
A "ONE DEFENDER. BIG DIFFERENCE." → "PROTECT THE BASKET" → "DANGER OUTSIDE?" → "MOVE ONE DEFENDER UP" → "THE 3-2" →
"PRESSURE WING SHOOTERS / WATCH THE CORNERS" → match cuts with "2-3 PROTECT THE BASKET / 3-2 PRESSURE THE WINGS".
B "THEY KEEP SCORING" → "YOUR CALL" → cards → "STOP THE DRIVE" → "WING SHOOTERS +3" → "CHANGE THE DEFENCE" → "LESS TIME TO
SHOOT / WATCH THE CORNERS" → "STRONG INSIDE TEAM? → 2-3 / DANGEROUS WING SHOOTERS? → 3-2". C: TEST 01 / TEST 02 labels +
lab tables. Weak point: small text on the lab tables (28 px labels) needs a pause to read.

**Beginner test (internal reading as a non-coach)**: the terms needed are 2-3, 3-2, wing, corner, closeout. "Closeout" is
never defined on screen; the picture (red/cyan distance line) carries it. Risk: a beginner may read "3-2" as a score in B's
"+2/+3" context; the cards say "3 UP · 2 DOWN" to prevent it.

**Creative differentiation**: different first frame, hook line, camera language (1 diagonal camera / 4 cameras / overhead +
stacked views), signature component (live morph / decision cards / lab tables), rhythm (14 / 13 / 9 shots), music
(cine_a / trap_a / drive_b) and cover. Same plays, conclusion, narrator, loudness, CTA.

**No-regression**: engine change = new opt-in screen items (`choice`, `blueprint`, `labTable`) and one optional `yaw` in the
edit library; episodes that do not use them render as before. TypeScript check: no errors in the changed files.

## 4. Known limits
- A/B: in the wide tactical frames the players are small (the 15 m width of the half court sets the scale in 9:16).
- Word timings come from the TTS alignment (not Scribe); a few words in C are ~0.3 s off.
- No perceptual listening by a person; mixes checked by meters and the gap audit only.
