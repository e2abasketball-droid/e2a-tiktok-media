# Press-break kit (gev2 V3) — reusable components

Built for **E2A_FULL_COURT_PRESS_BREAK_V001** (owner brief, 26 Dec 2026). They are opt-in: an edit uses them only by naming them, so older edits are unchanged.
Every floor painter measures the **drawn** bodies each frame (`c.foot`, baked feet, baked ball). A zone or line grows, shrinks and moves with the play, and nothing is typed by hand.

Court frame for full-court plays: x = −7.5..7.5, y = 0 (attacked baseline) to 28. The half-court line is y = 14, and it belongs to the backcourt (FIBA Art. 2.3).
Shots that draw backcourt graphics need `whole=True` in the Coaching Lab (`court.reach` 29.6), or the floor canvas stops at y = 15.6.

## Floor painters — `template/src/gev2/vfx/pressbreak.ts`

| painter | args | what it shows |
|---|---|---|
| `passLine` | `a`, `b` or `to: [ids]`, `state`: `open` / `blocked` / `future` / `done` / `auto`, `from`/`to` marks for `done`, `color`, `why` | The smart pass line. **open** is solid green with a ring at the receiver. **blocked** is red: the line stops at the defender who closes it and a bar marks that spot. **future** is green and dashed (it may come). **done** is solid and drawn with the ball between two marks. **auto** chooses open or blocked every frame from the measured free corridor (`passWindow`: defender distance, arms, ground covered). |
| `pressureZone` | `ball`, `d: [ids]`, `walls` (default on), `reach` | The trap area: hull of the handler and the closing defenders, plus the sideline and half-court line when they are within `reach` m. Those two lines are lit as "two more defenders". Red. |
| `openSpace` | `id` or `at`, `r` | Green open space around a receiver: a pool of light and a breathing ring. |
| `sideLoad` | `y0`, `y1`, `split` | Loaded side vs open side, counted every frame from the real defenders between y0 and y1. The side with more defenders is red and the other is green. Draws nothing when the count is even. |
| `pivotFoot` | `id`, `from`, `to` (marks), `limit` | The foot that stays down between two marks (measured from the baked feet) gets a fixed gold disc, and the free foot leaves a white arc. If the planted foot slides more than `limit` (0.12 m) the disc turns red, which means a travel. |
| `halfLine` | `id`, `dots`, `back` (mark) | The half-court line lights up. Both feet of the dribbler and the ball get dots: white while they are in the backcourt, green once past. When ball and both feet are over (FIBA 28.1.2), the line turns green. From the `back` mark, a ball that goes back over the line turns the line red (FIBA 30). |

Red is only for what goes wrong (a trap, a blocked pass, a violation). The engine lint asks for `args.why` on red items.

## Screen layers — `template/src/gev2/edit/pressbreak.tsx`

| layer | args | what it shows |
|---|---|---|
| `ruleClock` | `time: [[layer s, play s], ...]`, `from`, `stop` (play seconds), `limit` (8), `label`, `verdict: {at, text, bad}` | A round clock with `limit` ticks. It counts **play** seconds through the time map of the shot under it, so a slow motion slows the clock too. It holds and turns green at `stop`, and turns red at the limit. `film.py clock()` fills `time`, `from` (mark `eight_start` = throw-in catch, FIBA 28.1.1) and `stop` (mark `front`) from the play. |
| `recap` | `items: [{word, at}]`, `title`, `y`, `size` | Numbered lessons that come with the voice: a gold number block, the words, and a green check that draws itself. The current row is full and earlier rows step back a little. |

Lint zones (`edit/lint.ts`): `ruleClock` = free, `recap` = full.

## Where they are used
`template/tactical/episodes/pressbreak/fcp/film.py` (plays in `plays.py`, sound in `audio.py`).

## Validation status
- Validated in the V001 render: stills and the final QC.
- Not promoted to a default: they stay opt-in until the owner approves the video.
