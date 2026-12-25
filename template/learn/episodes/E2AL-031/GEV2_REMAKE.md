# E2AL-031 V3 — remake on Graphics Engine V3 (Learn bridge), 25 Dec 2026

Owner 25 Dec 00:48Z: remake every E2A LEARN video not yet on the new engine, fixing errors. Thread "Rehacer Learn 031".

- Base: bridge branch claude/project-thread-76rupw @ 2323892a (frozen engine V3 + learnPins + mux without -shortest)
  + the V2 episode files from claude/project-thread-pyjhn7 (a0161ac6). Same Nathaniel take, no new voice (0 cr).
- Audio: `_voice.py` + voice-dynamics with the COMMITTED music.mp3 (do not run e2a_music.py) + the limiter line of
  `_audio.sh` -> public/e2al031/mix.final.wav (gitignored). fit/voice-dynamics reports byte-identical to V2.
- Plays are regenerated in a worktree of pyjhn7 (it has the shared learn/lib + learn/tools that 76rupw lacks), then
  plays.py, plays-index.json and e2al031.props.json are copied here.

## V3 fixes (errors found)
| Fix | Where |
|---|---|
| Corner spacers/shooters stood ON or INSIDE the FIBA corner line (6.6 m): 6.70 base, 6.55 (ghost, scram, screenmm, double, force), 6.43-6.50 (kick/g3 cut), 6.10 (fronted post). Now 6.95 for every corner spot (kick cut ends at 6.95; double lift spot 6.85, 3.65 = 7.16 m from the rim). | plays.py `CORNER` (set on HIGH_OFF + switchkit.POST from the episode, shared kit untouched) |
| Baseline cut (middle drive, low man helps): the weak-side wing O4 stood still. Owner off-ball rule 20 Dec: the wing fills the vacated corner. O4 now drops to the corner. | plays.py baseline() |
| Name cards (11 'name' titles) covered the top-left corner/wing players on the wide gev2 cameras. Now `place: 'right'` (right column over the crowd, 460 px, right-aligned). | _gen-e2al031.py + opt-in in src/gev2/learn/LearnLayer.tsx (b85b5a61) |
| Layup travel (baked feet): slip and g1 caught in the air then landed L,R,L = 3 steps. Catch moved onto the first plant (0-step), pass t0/t1 shifted together so the flight is kept. | fix_layups.py (post-pass after _gen, before the bridge) |
| Fronted post: X3 (low man) 6.6 m from O3 after the corner fix (validate_man "defence active"). Help spot -0.4 -> -1.0 (still behind the post, lob gone). | plays.py front_post() |

Known, not fixed: the post layups (seal, g2, front) keep the V2 footwork; a power dribble (037 recipe) gave a double bounce 0.1-0.25 s apart in the V3 ball engine, worse than the original.

Timing: shot `at` unchanged except 10-g2r +5 ms; remaps move <= 43 ms (longer corner passes). Voice/captions unchanged.
Validators (worktree): validate_man 269/269, test-play 341/341, three_sec 0 streaks > 3 s, spacing 0, ballhandling 0.

## Render
Order: `_gen-e2al031.py` (worktree) -> `python3 fix_layups.py e2al031.props.json` -> bridge.
`python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-031/e2al031.props.json --out /tmp/e031h --mix template/public/e2al031/mix.final.wav`
then `run.sh --segment 600 --budget 1500 --keep` (resumes with kept frames). Do not render on the old /tmp/e031 bodies.
