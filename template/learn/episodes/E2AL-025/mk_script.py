#!/usr/bin/env python3
"""E2AL-025 script source -> script.json (line index = edit anchor). Keep the tagged prompt < 5,000 characters (one take).
Chapter titles are NOT spoken (the chapter cards carry them). CH = first line index of each chapter."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
T0 = 'tag:calm, confident, authoritative coaching tone'
T1 = 'tag:calm, clear coaching tone'
T3 = 'tag:calm, warm, confident close'
L = [
 # 1 Introduction
 (T0, "The one-two-two full-court press. One defender on the ball, two wings, and two defenders deep. Its goal is not a steal. It is control."),
 (T1, "Unlike the one-two-one-one diamond, there is no middle interceptor and no early corner trap. Unlike the two-two-one, only one defender is in front."),
 (T1, "That second deep defender is the key. The long pass and the basket are always covered."),
 (T1, "Use it to slow the ball down, burn the eight-second count and the shot clock, and win turnovers when the offense gets careless."),
 # 2 Understanding the 1-2-2 formation
 (T1, "Three lines. The first line is D one, the point. He pressures the inbound and the first dribble."),
 (T1, "The second line is the two wings, D two and D three. They stop the ball on the sideline and set the traps."),
 (T1, "The back line is D four and D five. One takes the pass up the sideline. The other is the safety, and protects the basket."),
 (T1, "Every pass changes the jobs: who has the ball, who has the middle, who has the basket?"),
 # 3 Initial full-court positioning
 (T1, "After a made basket, the press sets before the inbound."),
 (T1, "D one stands in front of the inbounder, shaded to the middle. The wings sit at the free-throw line extended, inside the receivers."),
 (T1, "The back line is staggered. D five near half court, on the ball side. D four deeper than the deepest attacker."),
 (T1, "Every defender sees the ball and his area."),
 # 4 Responsibilities of the first defender
 (T1, "D one is the point of the press. His first job is the inbound."),
 (T1, "After the catch, he sprints to the receiver's middle shoulder, an arm's length away, and turns him towards the sideline."),
 (T1, "He never gives up the middle on the dribble."),
 (T1, "When the ball goes past him, he sprints back below the ball."),
 # 5 Responsibilities of the second line
 (T1, "The ball-side wing is the wall. He stops the dribble up the sideline, in front of the ball, with his feet."),
 (T1, "The weak-side wing drops into the middle lane. He guards the gap between the lines and reads the passer's eyes."),
 (T1, "A lazy pass to the middle is his steal."),
 (T1, "When the ball is reversed, the two wings swap jobs."),
 # 6 Responsibilities of the back line
 (T1, "The ball-side back defender plays up the line, and takes away the pass along the sideline."),
 (T1, "The weak-side back defender is the safety: in the middle, deeper than every attacker."),
 (T1, "They move as a pair. When the ball changes sides, they slide diagonally: one up the line, the other back to the basket."),
 (T1, "Never flat, never level. A flat back line gives up the pass behind it."),
 # 7 Influencing the inbound pass
 (T1, "The press starts before the ball is in play."),
 (T1, "D one shades the middle, arms high. The pass to the middle is gone. The pass to the corner is allowed."),
 (T1, "A catch near the baseline and the sideline is the best start for the defense."),
 # 8 Creating sideline traps
 (T1, "The trap happens on the sideline, before half court. The dribbler is pushed up the line, and the wing stops him."),
 (T1, "D three cuts off the sideline in front. D one closes from behind, on the middle side. Knees close, hands up, no reaching."),
 (T1, "Behind the trap, the help is ready. D two takes the middle, D five takes the pass up the line, D four owns the basket."),
 (T1, "The pass back is the only easy pass. It goes away from the basket, and the clock keeps running."),
 # 9 Defending ball reversals
 (T1, "The weakness of a single point is the reversal. The whole press must move together."),
 (T1, "D one crosses inside the ball. D two steps up to stop the new ball handler. D three drops into the middle."),
 (T1, "In the back line, D four steps up the line, and D five becomes the safety."),
 (T1, "If the reversal is fast, do not trap. Contain, push the ball wide again, and let the clock work."),
 # 10 Protecting the middle
 (T1, "The middle of the floor is where a press breaks."),
 (T1, "If the ball is caught there, the nearest back defender steps up and stops it, in front. No lunge."),
 (T1, "The wings pinch from behind, D one sprints back below the ball, and the safety stays home."),
 (T1, "Turn the ball back, or to the sideline. Never straight ahead."),
 # 11 Recovering into half-court defense
 (T1, "When the ball goes up the sideline, the ball-side back defender stops it, in front, and the trapper sprints back."),
 (T1, "The safety takes the basket, the weak wing takes the middle, and D one sprints to the weak side."),
 (T1, "The press is over when the ball crosses half court under control."),
 (T1, "Every defender keeps his line. The press becomes the one-two-two half-court zone: one top, two wings, two low."),
 # 12 Common mistakes
 (T1, "One. An easy middle pass. The weak wing stays wide, and the ball goes straight through. Fix: the weak wing owns the middle lane."),
 (T1, "Two. Trapping without support. Nobody takes the next pass. Fix: middle, up the line, and the basket, before you trap."),
 (T1, "Three. A flat back line. The long pass goes over both. Fix: stagger them, the safety deepest."),
 (T1, "Four. Overcommitting to one side. Everyone slides to the ball, and the reversal is wide open. Fix: the weak side stays in the middle."),
 (T1, "Five. Leaving the basket unprotected. The safety jumps a pass and misses. Fix: the deepest defender never gambles."),
 # 13 Key takeaways
 (T1, "Influence the inbound. Push the ball to the sideline. Trap there, before half court, and only with support."),
 (T1, "Own the middle, stagger the back line, and keep one defender between the ball and the basket."),
 (T3, "Control the tempo, take the clock, and take the turnovers they give you."),
 (T3, "E2A Learn. More than a game."),
]
CH = [0, 4, 8, 12, 16, 20, 24, 27, 31, 35, 39, 43, 48]
CHAPTERS = ['Introduction', 'Understanding the 1-2-2 Formation', 'Initial Full-Court Positioning', 'Responsibilities of the First Defender',
            'Responsibilities of the Second Line', 'Responsibilities of the Back Line', 'Influencing the Inbound Pass', 'Creating Sideline Traps',
            'Defending Ball Reversals', 'Protecting the Middle', 'Recovering Into Half-Court Defense', 'Common Mistakes', 'Key Takeaways']
s = {'id': 'E2AL-025', 'title': 'The 1-2-2 Full-Court Press',
     'note': 'E2A Learn 025. ONE continuous Nathaniel take (eleven_v4, no voice settings, prompt limit 5,000 characters). The edit generator finds each line by its index.',
     'chapters': [{'n': i + 1, 'title': t, 'line': CH[i]} for i, t in enumerate(CHAPTERS)],
     'lines': [list(x) for x in L]}
json.dump(s, open(os.path.join(D, 'script.json'), 'w'), indent=1)
