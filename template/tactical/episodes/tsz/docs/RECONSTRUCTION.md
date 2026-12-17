# Tactical reconstruction (reference analysed only; nothing reused)
Reference: third-party Spanish coaching reel (screen recording of a story share, whiteboard with hand). Court: basket at top, ball starts left, overload right.

## Initial set (diagram metres, x<0 = left, y from baseline)
O1 top (-0.3, 9.6) ball · O2 right wing (5.6, 6.9) · O3 left wing (-5.5, 7.3) · O4 right corner (6.3, 1.3) · O5 left dunker (-2.65, 0.85)
Zone 2-1-2: X1 top-left (-2.1, 7.0) · X2 top-right (1.7, 7.0) · X5 middle (0, 3.9) · X4 low-left (-3.75, 2.4) · X3 low-right (3.6, 2.95). Validator: all spots within 0.22 m.

## Sequence (play seconds)
pass O1→O3 0.6–1.22 (X1 steps out, X2 to the middle, X5 shifts left) · O2↔O4 exchange (O2 to the corner 2.94) · SCREEN 1 O1 on X1 set 2.90 · SCREEN 2 O4 on X2 set 3.94 · O3 goes 4.29, uses screen 1 (5.27) and screen 2 (6.16), left wing → top → right wing · SCREEN 3 O5 blind screen on X5 (behind/right, angle >100°) set 5.91, contact 6.50 · DECISION STATE 7.476.

## ZONE_OVERLOAD_DECISION_STATE (data/ZONE_OVERLOAD_DECISION_STATE.json)
X3 is the nearest defender to both O3 (ball) and O2 (corner); every other defender is far (screened or recovering). The three plays are byte-identical up to this frame (validator check).

## Three reads
1. X3 stays with the corner → O3 pull-up. **Shown as +2**: O3's stop spot (reference) is INSIDE the arc (long two). No +3 invented.
2. X3 steps up → O3 draws him in → chest pass to O2 in the corner → corner three (+3 after the visible make). Pass never within 0.55 m of a defender.
3. X3 jumps out, the baseline opens → O2 baseline cut → bounce pass → layup (+2). E2A adaptation (the reference only drags the ball O3 → O2 → rim).

## Discrepancies / uncertainties
- Reference zoom/pan and the hand on the board hide some frames; exact spots ±0.5 m.
- Screen 3 contact geometry inferred from the diagonal bar (54–57 s of the reference).
- Read-3 finish and defensive rotations (X4 help, X5 recovery) are E2A choices.
Clips: E2A_TSZ_2D_reconstruction_{shoot,kick,cut}.mp4 (engine dumps, E2A palette).
