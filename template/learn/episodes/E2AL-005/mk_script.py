#!/usr/bin/env python3
"""E2AL-005 script source -> script.json (line index = edit anchor). Keep the tagged prompt < 5,000 characters (one take)."""
import json, os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
T0 = 'tag:calm, confident, authoritative coaching tone'
T1 = 'tag:calm, clear coaching tone'
T2 = 'tag:sharper, energetic coaching tone'
T3 = 'tag:calm, warm, confident close'
L = [
 (T0, "The one-two-one-one diamond press. One purpose: take time and space from the offense, from the inbound to half court."),
 (T1, "After a made basket, we set the diamond. D one on the inbounder. D two and D three, the wings. D four, the middle interceptor. D five, the safety."),
 (T1, "The goals: force the ball to the sideline, trap it, close passing lanes, force hard decisions, break the rhythm, create turnovers."),
 (T1, "But it is not only about steals. Every second in the backcourt is a second the offense cannot use in the half court."),
 (T1, "D one. Pressure the inbounder, take away the middle, show the corner, then become the first trapper."),
 (T1, "D two and D three, the wings. Let the first catch happen wide, never in the middle. Trap with D one, then rotate with the ball."),
 (T1, "D four, the interceptor. Protect the middle first. Read the passer, never leave the middle to gamble."),
 (T1, "D five, the safety. Stay deep: nothing over the top, no easy baskets. Move up only as the press moves up."),
 (T1, "Roles vary between systems. What matters is one set of rules for all five."),
 (T1, "Before the inbound, D one shades the middle. The wings play the inside shoulder, and D four sits in the middle lane."),
 (T1, "Sideline open, middle closed. A cut to the middle? The wing beats him there."),
 (T1, "The wrong version: the wing plays behind, the receiver catches in the middle and sees the whole floor. The press is beaten."),
 (T1, "On the sideline, half the court disappears. That is why the middle comes first."),
 (T1, "The ball goes to the corner. D one and D two arrive with the catch. D two cuts off the sideline, D one takes away the middle."),
 (T1, "Short steps, low hips, knees together, so nobody splits it. Hands up, mirror the ball, use the sideline. No reaching: a foul releases the pressure."),
 (T1, "The other three never stand still. D four takes the pass up the line, D three rotates to the middle, D five stays deep."),
 (T1, "The best traps are where the court gets small: deep corners, the sideline, near half court, and just after crossing into the frontcourt."),
 (T1, "Once the offense has frontcourt status, FIBA rules do not let it return the ball to the backcourt. The half-court line becomes a defender."),
 (T1, "But an area is not an order to trap. Read the ball, the spacing, your support and the passes. If the trap risks an easy basket, contain."),
 (T1, "Every situation: who pressures the ball, who protects the middle, who takes the nearest pass, who protects the basket, who recovers."),
 (T1, "One: the pass back to the inbounder. D three pressures the ball, D one recovers to the middle, the diamond flips sides."),
 (T1, "Two: the pass up the sideline. D two chases, D four cuts it off: a second trap near half court. D one rotates to the middle."),
 (T1, "Three: the pass to the middle, the dangerous one. D four stops the ball without lunging, the trappers sprint back below the ball, D five protects the basket."),
 (T1, "Four: the skip pass. D three closes out and contains, D one sprints across, D four slides, D five shades over."),
 (T1, "Five: the long pass. D five stops the ball in front of the basket, without flying past, and delays while everyone sprints back."),
 (T1, "Good offense can beat a good press. Once the ball is past the trap and moving forward, it is over."),
 (T1, "Sprint back. Basket first, then the ball, then the most dangerous player. Talk, match up, recover into half-court defense."),
 (T1, "Three against two. D five protects the basket, D four stops the ball, and they delay until help arrives."),
 (T1, "The wrong version: two defenders keep chasing the ball, and nobody is home."),
 (T1, "One. A catch in the middle. Fix: deny the middle, give the sideline."),
 (T1, "Two. Trapping too early. Fix: arrive with the ball."),
 (T1, "Three. Trapping without support. Fix: trap only when the middle is covered."),
 (T1, "Four. Bad angles. Fix: cut off the sideline and the middle."),
 (T1, "Five. A gap in the trap. Fix: knee to knee."),
 (T1, "Six. An empty middle. Fix: someone always owns it."),
 (T1, "Seven. Gambling for steals. Fix: only what you can reach."),
 (T1, "Eight. A safety too high. Fix: deeper than the deepest attacker."),
 (T1, "Nine. Silent rotations. Fix: call the trap, the ball, the rotation."),
 (T1, "Ten. Pressing a broken press. Fix: sprint back."),
 (T1, "Eleven. Unnecessary fouls. Fix: move your feet, no reaching."),
 (T1, "Use it after made baskets and dead balls, against weak ball handlers or poor spacing, to raise the tempo, break a rhythm, or come back."),
 (T1, "The price: it is demanding, it risks easy baskets and fouls, and quick passing through the middle beats it. A tool, not an answer to every game."),
 (T1, "Possession one. Sideline, trap, interception."),
 (T1, "D one and D two trap with the sideline, D four reads the pass, turnover."),
 (T1, "Possession two. The offense escapes the first trap."),
 (T1, "The rotation is already there: second trap at half court, deflection."),
 (T1, "Possession three. Quick passing beats the press."),
 (T1, "The defense sprints back, stops the ball, and takes away the easy basket."),
 (T1, "Five principles. Protect the middle. Influence the ball to the sideline. Trap with purpose. Rotate together. Protect the basket."),
 (T1, "E2A Learn. More than a game."),
]
s = {'id': 'E2AL-005', 'title': 'The 1-2-1-1 Diamond Press',
     'note': 'E2A Learn 005. ONE continuous Nathaniel take (eleven_v4, no voice settings, prompt limit 5,000 characters). The edit generator finds each line by its index.',
     'lines': [list(x) for x in L]}
json.dump(s, open(os.path.join(D, 'script.json'), 'w'), indent=1)
