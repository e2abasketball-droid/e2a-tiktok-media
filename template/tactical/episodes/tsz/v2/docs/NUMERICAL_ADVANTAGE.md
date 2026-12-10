# E2A Dynamic Numerical Advantage (reusable component)

Created 8 Dec 2026 for Triple Screen Zone Overload V2. Opt-in: nothing changes for episodes that do not use it.

## Files
- `template/src/t3d/advantage3d.tsx`: floor overlay `numAdvantage` (Tactical3D overlays, `ov3`).
- `template/src/t3d/Tactical3D.tsx`: screen item `advCount` (the "2 VS 1" counter).
- Example: `template/tactical/episodes/_gen-tsz-reel-v2.py` helpers `adv()` and `count()`.

## Rule: the advantage is validated, never deduced
The component does not decide whether an advantage exists. It only draws the players the episode declares.
The play generator or validator must prove it first. In TSZ this is `tools/tsz_validate.py`: X3 is the nearest defender to both O3 and O2 at the decision state, and every other defender is either screened or still recovering.
Never declare an advantage by counting players inside a polygon.

## Overlay `numAdvantage`
```json
{"type":"numAdvantage","from":15.9,"to":19.9,
 "attackers":["O3","O2"],"defenders":["X3"],"helpers":["X2","X5","X1"],
 "style":"area","links":true,"ball":true,"pad":0.85,"areaOpacity":0.2,
 "at":{"rings":0,"def":0.55,"links":0.7,"area":0.75,"helpers":0.75},
 "focus":["O3"]}
```

### Fields
- **attackers**: green tracking rings. They appear one after another, 0.25 s apart, with a small pop.
- **defenders**: red rings for the defenders who must answer the attackers.
- **helpers**: thin white rings for defenders who are recovering. They are shown, never erased or crossed out.
- **style**:
  - `area` (default; chosen version A): a translucent green surface, floor-anchored. It is the padded and smoothed hull of the attackers, the defenders and optionally the ball, with an edge band.
  - `triangle` (version B): thin connections between all the players plus a very light fill.
  - `both`: area and triangle together.
- **links**: dashed red dilemma lines from each defender to each attacker. They grow in over time.
- **focus**: keeps only the listed attackers at full strength. Use it for sequential read comparisons.
- **at**: appearance time of each element, in seconds from the overlay start.

The overlay is recomputed every frame from the real positions. It follows the players and survives rewinds.

## Counter `advCount`
```json
{"type":"advCount","from":15.6,"to":19.9,"players":["O3","O2","X3"],"nA":2,"nD":1,"sub":"NUMERICAL ADVANTAGE","dx":-40,"dy":-330,"size":150}
```
- Placed at the projected centroid of the players.
- Clamped to the IG/TikTok safe zone: x between 260 and W−260, y between 300 and H−520.
- Navy pill with a gold border. The attacker number is green, "VS" is white, the defender number is red.

## 3 vs 2 and 4 vs 3
Pass more ids, for example `attackers:["O2","O3","O5"], defenders:["X3","X5"]` with `nA:3, nD:2`.
- The links connect each defender to each attacker. Above 3 vs 2, set `links:false` to keep the picture clean.
- The area hull adapts automatically.
- Validate first, as above.

## Recommended sequence (as used in TSZ V2)
1. Recall the screens with small numbers.
2. Green rings on the attackers.
3. Red ring on the defender, plus the dilemma lines.
4. The area.
5. The counter.
6. An editorial micro-freeze of 0.3 to 0.6 s while the voice continues (in TSZ V2 the play time is held for 0.5 s).
