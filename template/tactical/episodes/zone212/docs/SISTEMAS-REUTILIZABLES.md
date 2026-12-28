# Reusable systems added or extended (2-1-2 zone V1)

- **E2A Four-Read interface:** the screen item `{type: 'reads', labels, keys: [[anchor, index]]}` in `src/t3d/Tactical3D.tsx` (opt-in). It shows a row of 2–5 numbered tabs. Index ≥ 0 lights one tab and dims the others, −1 sets all tabs neutral, and 99 lights all of them (recap).
- **Zone configuration:** coverage scheme `'2-1-2'` in `src/t3d/coverage3d.tsx` (opt-in).
- **Defender Choice:** a freeze at the real branch point (ball in the air), plus `lockRing`, `focus` and a red tag on the defender who decides, plus the read tabs. Built in `tactical/episodes/_gen-zone212.py` (shot 05).
- **Space Reveal:** `tactical/episodes/_e2a_space_reveal.py`, reused unchanged for READ 2 (helper X5, cutter O5, passer O2).
- **Branch / rewind system:** branch plays with a shared common state (`tactical/specs/_gen-zone212.py`). NEST lets one branch continue another (KICK inside MIDDLE, identical knots). In the edit, each read opens with `rewind` plus RESET · SAME PASS, and the nested read rewinds only to O4's catch.
- **Validator:** `tools/zone212_validate.py` checks the common state, the identity of the nested branch, the branch truths, the causes of every defensive move, and the truth windows that gate every on-screen claim (`gate()`).
- **Smoothed tracks:** `smooth()` and `ramp()` in the play generator remove the velocity steps of piecewise-linear tracks.
