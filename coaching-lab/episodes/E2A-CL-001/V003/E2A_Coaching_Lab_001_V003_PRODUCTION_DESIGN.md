# Production design · V003 (deliverables B–F)

Engine: E2A Graphics Engine (`template/src/gev2`, three.js inside Remotion). **It is not Unreal Engine**: E2A has no Unreal project, so nothing here is a `.umap` or a Sequencer file. Everything below is source code and data in the repository and in the project ZIP.

## B. Training environment
File `template/src/gev2/TrainingHall.ts` (new, procedural, original). A performance centre with one full court:
light maple floor with navy lines and centre circle, timber slats and wall pads, a high window wall, roof beams with rows of lamps, wall-mounted lettering, a wall clock, ball racks, benches, a coaching board on wheels, a shelf with bibs. Its own light and picture grade (`trainingHall`). No crowd, no LED boards, no scoreboard.
Settings: `arena: {kind: 'training'}`, `clock`, `flip` (turns the hall when a play attacks the other basket, so the walls stay in the same real place). Furniture close to the camera is not drawn.

## C. Practice uniforms
File `template/src/gev2/kits.ts` and `Athlete.tsx`.
| Who | Wears |
|---|---|
| Attackers and the waiting group | grey sleeveless practice top, charcoal shorts, no number |
| Defenders | **gold bib** over a grey T-shirt, charcoal shorts |
| Coach | navy T-shirt with a small mark, grey shorts |
A bib stays with the person: when #4 and #5 attack in the 2v1 they are still the two in gold.

## D. Signature transition: "World shift"
`tools/gev2/pieces/training_lab.py` → `world_shift()`, picture part `template/src/gev2/edit/transitions.ts` (`worldShift`) and `post.ts` / `World.ts` (`front`).
The two worlds are two pictures with **the same bodies, the same frozen second of the play and the same moving camera**. A circle leaves the feet of the player who made the mistake and everything inside it is the practice court. Because the mask is computed from the floor position of each pixel, it follows the perspective, and nobody jumps, changes size or is drawn twice. A thin gold edge marks the front. No glitch, particles, neon, shake or zoom.
| Setting | V003 |
|---|---|
| start / complete | 3.70 s / 5.30 s |
| radius over time | table `FRONT`: slow around the player, then the whole room |
| centre | any player (`centre='O1'`) |
| title at the end | `E2A COACHING LAB · DRILL 001 · CONTINUOUS 3V2` on the wall |

## E. Coach character
The same skeleton and body system as the players, with his own face, grey hair, beard and clothes; he is cast as person 9 in every practice play. `tools/gev2/pieces/coach_signs.py` writes gestures into the finished bodies: `stop` (arm up, open palm) and `point` (arm and finger to a place on the floor).
What he does: feeds the ball and starts the rep (13.0), watches from the sideline (14.7), steps in with his arm up (24.1), shows where the defender has to be drawn (28.5), calls the next three (41.2), watches the last rep (45.8).

## F. Graphics
| Style | Where | Component |
|---|---|---|
| Big game title | only 0–3.5 s, `WASTED ADVANTAGE` | `L.title` |
| Wall title | end of the transition and the last shot | `drillTitle` |
| Compact panel (top left, label + 2–4 words) | all the practice | `trainingPanel` |
Red is used only for the error (the panel edge and the ring at 23.4–24.0), green edge for the correction. At most two graphics at a time. Subtitles: E2A Minimal White.

## Cameras
Game camera running in front of the ball · orbit during the shift · overhead with the three lanes · player level · **coaching perspective** (behind the coach's shoulder at the sideline) · elevated correction camera, used twice from the same place for the mistake and for the right rep · camera running with the player.

## Reuse in the next episode
| To change | Edit |
|---|---|
| clothes, arena, look of a world | `WORLDS` in `training_lab.py` |
| the transition | `FRONT`, and the times and centre in `world_shift(...)` |
| the drill | a copy of `cl001v3/plays.py` (people, places, marks, gestures) |
| the cut | a copy of `cl001v3/film.py` |
| the sound | `audio.py`: `START` puts the music's drop on the transition |
