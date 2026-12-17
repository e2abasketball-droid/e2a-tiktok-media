# Reusable improvements from Break the Zone from Within (2026-12-06)

| Need (owner brief §25) | Reusable piece | How to use |
|---|---|---|
| Blue-disc diagram references | `diagram_tracker.py` `o_rule: "blue"` | config like `tools/reference/configs/btz.json` |
| 2D reconstruction of a zone | `overhead2d.py --zone '[["X2","X1","X3"],["X4","X5"]]'` + list of `--screen` | zone lines instead of man assignments; several screens |
| Zone-offence validator | `tools/btz_validate.py` | marks scr1/scr2, pass/catch 1-3, `zone.lines`; ball sequence, screen side + angle change, line crossing, off-ball timing, X4 reaction, catch behind the defender |
| Two defensive lines | `wall` overlay with `grid: false`, `h ≈ 0.42` | chains follow the live defenders (never static) |
| Break the first line | `wall` + `pass` + `open` + `crack` | hole opens where the real ball path crosses the chain |
| Consecutive screens | one `screen` panel per shot with its own `facing` (from the dump), chips SCREEN 1 → SCREEN 2 | screen 1 graphics never share the frame with screen 2 |
| Space freed by a defender | `gapReveal` with `trigger: {id: 'X4', dist: 1.0}` | appears only after the defender has really left |
| Attention on the receiver | `covLink` X2→O2, X4→O2 | short, during the catch only |
| Before / after structure | `covHull` with `base` = the frame before the inside catch | same overhead camera |
| Selective highlight | 2D `focus` vignette on the protagonist | strength 0.35–0.45, nobody disappears |
| Hook with vocal direction | script tags `commanding, urgent, coach interrupting` → `decisive, intriguing`; frozen zone + giant STOP at frame 0 | 1 take, no voice settings |
| Vertical camera set for a collective action | `_gen-btz-reel.py` CAM_HOOK / A / B / C / D / TOP | yaw 90 = basket right; C behind the passer shows both lines in depth |
| Tactical rewind | remap with a negative segment (`speeds(..., allow_rewind=True)`) + `rewind` tag | real reversed motion, 0.55 s |
