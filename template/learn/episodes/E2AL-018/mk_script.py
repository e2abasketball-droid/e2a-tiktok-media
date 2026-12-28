#!/usr/bin/env python3
"""E2AL-018 script source -> script.json (line index = edit anchor). Keep the tagged prompt < 5,000 characters (one take).
Chapter titles are NOT spoken (the chapter cards carry them). CH = first line index of each chapter."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
T0 = 'tag:calm, confident, authoritative coaching tone'
T1 = 'tag:calm, clear coaching tone'
T3 = 'tag:calm, warm, confident close'
L = [
 # 1 Introduction
 (T0, "The run and jump. Man-to-man pressure, a surprise switch, and one question for every defender: jump, trap, or recover?"),
 (T1, "This is not a zone press. In the one-two-one-one and the two-two-one, each defender guards an area. Here, each defender starts with a man."),
 (T1, "The zone presses wait for the ball in their traps. The run and jump creates the trap where the dribbler cannot see it."),
 (T1, "The goal is not a steal every time. It is a rushed decision, a lost second, and a defense that never breaks."),
 # 2 Principles
 (T1, "Four actions. Learn the difference."),
 (T1, "The jump switch: a teammate jumps into the dribbler's path, and the two defenders exchange men."),
 (T1, "The double-team trap: the jumper stops the ball, and the first defender stays. Two on the ball."),
 (T1, "The rotation: the defenders behind the ball move up, one man each, to take away the passes."),
 (T1, "And the recovery: when the action fails, everyone sprints back and finds a man. Not every switch ends in a trap."),
 # 3 Initial positioning
 (T1, "After a made basket, all five defenders pick up their men, full court."),
 (T1, "D one plays the receiver at an arm's length. The catch is allowed, but only wide."),
 (T1, "D two, ahead of the ball, sits off his man, in the dribbler's path. D three helps in the middle. D five stays deeper than the deepest attacker."),
 (T1, "D four faces the inbounder, then drops to the middle. The pass back is allowed: it goes away from the basket."),
 # 4 Influencing the ball handler
 (T1, "D one sits on the middle shoulder and pushes the dribbler towards the sideline."),
 (T1, "No reaching. No gambling. Move your feet, turn him, and make him dribble fast in one direction."),
 (T1, "Every hard dribble towards D two is a step into the trap."),
 (T1, "If he turns his back, or speeds up with his head down, the jumper is ready."),
 # 5 When to jump
 (T1, "Five signals tell the jumper: go."),
 (T1, "One. An uncontrolled dribble."),
 (T1, "Two. A change of direction that turns the dribbler's back to the jumper."),
 (T1, "Three. The dribbler loses his vision of the floor."),
 (T1, "Four. The ball approaches the sideline."),
 (T1, "Five. A teammate in the right spot: ahead of the ball, on the blind side, a few steps away."),
 (T1, "D two leaves when the dribbler is about four steps away, and arrives set: feet planted, square to the ball, no contact. D one runs to D two's man. That is the jump switch."),
 # 6 Creating traps
 (T1, "Now the trap. D two stops the ball, and D one does not leave."),
 (T1, "D one closes from behind, on the middle side. Knees close, hands up, no reaching. The sideline is the third defender."),
 (T1, "Both defenders arrive with their feet, not their hands. Contact is a foul, not a steal."),
 (T1, "The dribbler must stop. Now he needs a pass, under pressure, with the clock running."),
 (T1, "Trap when the dribbler is turned, near the line, and the help behind you is ready. If not, switch."),
 # 7 Rotating behind the pressure
 (T1, "A trap leaves one attacker open. The rotation decides which one."),
 (T1, "D five shades to the pass up the line, still the deepest. D four takes the middle lane."),
 (T1, "D three sinks to the weak side, between the ball and the basket."),
 (T1, "The open players are behind the ball, far from the basket. Those passes are allowed."),
 (T1, "Without a trap, the chain is the same: D three picks up D two's man, and D one runs to D three's man. Everyone moves up one man."),
 # 8 Anticipating passing lanes
 (T1, "The trapped player looks for three passes: up the line, the middle, and back."),
 (T1, "Read his eyes and the ball, not your man. Shoot the lane only when you can get there first."),
 (T1, "A lob up the line, D five steps in front. Turnover."),
 (T1, "Leave too early, and you open the pass behind you."),
 # 9 Protecting the basket
 (T1, "Whatever happens up the floor, one rule stays: somebody owns the basket."),
 (T1, "The deepest defender never jumps. He stops the long pass, and delays the two-on-one until help arrives."),
 (T1, "A turnover is a bonus. An easy layup is a failure of the whole system."),
 # 10 Recovering into half court
 (T1, "Sometimes the offense wins. A quick pass out of the jump, and the ball is past the first line."),
 (T1, "Recover. Sprint back, below the ball. Basket first."),
 (T1, "Stop the ball. The nearest defender takes the most dangerous player."),
 (T1, "Talk, find a man, and switch back to your own only when the ball is stopped."),
 (T1, "Seconds later, the run and jump is a half-court man-to-man."),
 # 11 Common mistakes
 (T1, "One. Jumping too early. The dribbler sees it and passes. Fix: leave when his head is down, arrive with the dribble."),
 (T1, "Two. Poor communication. The jumper goes, the defender behind him does not know. Fix: call jump, switch, trap."),
 (T1, "Three. Leaving an easy pass. The trap is set, but the middle is empty. Fix: someone always takes the next pass."),
 (T1, "Four. Failing to rotate. The jumper's man is wide open. Fix: everyone moves up one man."),
 (T1, "Five. Forgetting the basket. The safety jumps too. Fix: the deepest defender stays home."),
 # 12 Key takeaways
 (T1, "Pressure the ball, and push it towards a teammate."),
 (T1, "Jump on a signal, not on a guess. Switch, trap, or rotate, and say it out loud."),
 (T3, "Protect the passes, protect the basket, and when it fails, recover together."),
 (T3, "E2A Learn. More than a game."),
]
CH = [0, 4, 9, 13, 17, 24, 29, 34, 38, 41, 46, 51]
CHAPTERS = ['Introduction', 'Understanding the Run and Jump Principles', 'Initial Man-to-Man Positioning', 'Influencing the Ball Handler',
            'When to Execute a Jump Switch', 'Creating Traps', 'Rotating Behind the Pressure', 'Anticipating Passing Lanes',
            'Protecting the Basket', 'Recovering Into Half-Court Defense', 'Common Mistakes', 'Key Takeaways']
s = {'id': 'E2AL-018', 'title': 'The Run and Jump Press',
     'note': 'E2A Learn 018. ONE continuous Nathaniel take (eleven_v4, no voice settings, prompt limit 5,000 characters). The edit generator finds each line by its index.',
     'chapters': [{'n': i + 1, 'title': t, 'line': CH[i]} for i, t in enumerate(CHAPTERS)],
     'lines': [list(x) for x in L]}
json.dump(s, open(os.path.join(D, 'script.json'), 'w'), indent=1)
