#!/usr/bin/env python3
"""E2AL-035 script source -> script.json (one Nathaniel take, prompt <= 5,000 characters incl. tags).
The 1-3-1 Half-Court Trap (Defense / Press Defense). Differs from E2AL-013 (1-3-1 zone, contain): trapping rules,
pressure triggers and rotations behind the trap. Rules kit: learn/lib/trap131.py (shared with E2AL-036).
FIBA wording checked against the 2024 Official Basketball Rules Interpretations (Art. 27-1, 28-3, 30-7)."""
import json, os
C = 'calm, clear coaching tone'
E = 'energetic, building intensity, clear'
O = 'calm, confident, authoritative coaching tone'
L = [
 (O, "The one-three-one half-court trap. Not a zone that waits. A zone that hunts."),
 (C, "Chapter one. Understanding the half-court trap."),
 (C, "Same five spots as our one-three-one zone, a different mission. The conservative zone protects the paint and contains. The trap picks up near half court, and attacks."),
 (C, "Its goals: stop comfortable organization, push the ball to the sideline, trap at the right moment, close passing angles, and force rushed decisions."),
 (C, "We trap selectively. The situation decides, not a painted area on the floor."),
 (C, "Chapter two. Individual responsibilities."),
 (C, "The chaser picks up the ball near half court and steers it. The wings trap on the sideline, and guard the passes down the line."),
 (C, "The middle defender owns the high post and the central lane. The baseline defender protects the basket and both corners."),
 (C, "One philosophy: two trap the ball, the three behind take the closest passes, and the farthest defender protects the rim."),
 (C, "Chapter three. Influencing the ball."),
 (C, "The chaser meets the ball just past half court, on its inside shoulder. Not to steal: to take away the middle and turn him to the sideline."),
 (C, "Close enough to pressure, far enough not to be beaten."),
 (C, "The ball-side wing waits below, out of sight, and the middle defender shades to the ball."),
 (C, "Chapter four. Trapping near half court."),
 (C, "The trigger: the dribbler turns his back, lowers his head, or picks up the ball near the sideline. Now the wing comes."),
 (C, "Low and under control, from the baseline side. The chaser seals the middle. Knee to knee, hands up, no reaching, no contact."),
 (C, "Look at the lines. Once both feet and the ball touch the frontcourt, the ball cannot go back. The centre line is a third defender, the sideline a fourth."),
 (C, "And a closely guarded player holding the ball has five seconds."),
 (C, "Behind the trap: the middle defender takes the middle lane, the baseline defender the pass down the line, the weak-side wing the rim."),
 (C, "Chapter five. Corner trapping."),
 (C, "A slow pass into the corner, and the wing and the baseline defender trap on the catch."),
 (C, "The middle defender fronts the post. The chaser denies the pass back out. The weak-side wing protects the rim."),
 (C, "An unsupported corner trap is a gift. If the post is open, one bounce pass beats two defenders."),
 (C, "Chapter six. Rotations behind the trap."),
 (C, "Two trap. Three guard four players, so they take the dangerous passes first."),
 (C, "A flash to the high post: the middle defender steps in front. A baseline cut: the baseline defender takes it."),
 (C, "A skip pass: the weak-side wing closes out short, and everyone slides. Move while the ball is in the air."),
 (C, "Chapter seven. Defensive anticipation."),
 (C, "The trap forces lobs and slow passes. You are already in the lane, and the ball hangs in the air."),
 (C, "Deflect it or catch it. If it beats you, recover to your area."),
 (C, "Now the gamble. The middle defender jumps the lane too early. The passer sees it, the high post is empty: layup."),
 (C, "Cannot get there without leaving your area? Do not go."),
 (C, "Chapter eight. When to abandon the trap."),
 (C, "The ball escapes. Stop trapping. Basket first: the nearest defender sprints to the rim."),
 (C, "The trappers sprint back. Talk: ball, help, corner. Find shooters, rebuild the zone."),
 (C, "A defense that keeps chasing gives up the easy basket."),
 (C, "Chapter nine. Common mistakes."),
 (C, "Trapping without support. The pass down the line is free. Trap only when the three behind are ready."),
 (C, "Leaving the high post open. The flash catches, the trap is beaten. Own the middle."),
 (C, "Poor approach angle. The wing comes from above, the dribbler turns back to the middle. Come from the baseline side."),
 (C, "A gap between the trappers. The dribbler splits it. Close the gap."),
 (C, "Losing the weak-side shooter. Skip pass, open three. See ball, see shooter."),
 (C, "Overcommitting. One missed gamble, four on three. Intercept only what you can reach."),
 (C, "Forgetting the basket. Everyone chases, nobody is home. When the trap breaks, first step back to the rim."),
 (C, "Chapter ten. Complete game situations."),
 (E, "Situation one. The sideline trap, at game speed."),
 (C, "The chaser turns the ball, the wing traps, the middle defender reads the lob. Picked off."),
 (E, "Situation two. The corner trap."),
 (C, "Slow pass, trap on the catch. Post fronted, wing denied, rim protected. Turnover."),
 (E, "Situation three. The offense escapes."),
 (C, "The ball escapes before the trap closes. No chasing: rim first, trappers sprint back, the zone rebuilds. Contested shot."),
 (C, "Strengths: it speeds up the offense, creates turnovers, sets the tempo. Limits: it gives up the weak side, demands fitness and talk, and patient passing teams punish it. Use it in moments, not all game."),
 (O, "Steer the ball. Trap with support. Protect the basket. And know when to let it go. E2A Learn. More than a game."),
]
s = {'id': 'E2AL-035', 'title': 'The 1-3-1 Half-Court Trap',
     'note': 'E2A Learn 035. ONE continuous Nathaniel take (eleven_v4, no voice settings, prompt limit 5,000 characters). The edit generator finds each line by its index.',
     'lines': [['tag:' + t, x] for t, x in L]}
D = os.path.dirname(os.path.abspath(__file__))
json.dump(s, open(os.path.join(D, 'script.json'), 'w'), indent=1, ensure_ascii=False)
