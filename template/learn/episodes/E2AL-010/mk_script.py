#!/usr/bin/env python3
"""E2AL-010 script source -> script.json (line index = edit anchor). Keep the tagged prompt < 5,000 characters (one take).
Chapter titles are NOT spoken (the chapter cards carry them). CH = first line index of each chapter."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
T0 = 'tag:calm, confident, authoritative coaching tone'
T1 = 'tag:calm, clear coaching tone'
T3 = 'tag:calm, warm, confident close'
L = [
 # 1 Understanding the 2-2-1
 (T0, "The two-two-one press. Three lines, one job: slow the ball, push it to the sideline, and trap only when the trap is right."),
 (T1, "Two front-line defenders, D one and D two. Two second-line defenders, D three and D four. One safety, D five."),
 (T1, "The goals: control the ball, force it wide, protect the middle, take time off the clock, trap selectively, stay balanced."),
 (T1, "The diamond press attacks the inbound and traps the deep corner. The two-two-one lets the first pass in, traps nearer half court, and stays deeper."),
 (T1, "Neither is safer by definition. They ask different questions."),
 # 2 Roles
 (T1, "The front line. D one and D two influence the first pass, contain the ball, protect the middle, and call the trap."),
 (T1, "The second line. D three and D four guard the lanes in between, set the sideline trap, shift on reversals, and close the middle."),
 (T1, "The safety. D five stays deep: no long passes, no easy baskets. Read, talk, and move up only as the ball moves up."),
 (T1, "One system. Five jobs. The same rules on both sides of the floor."),
 # 3 First line
 (T1, "The front line sets up near the free-throw line, inside the receivers. The catch is allowed. The middle is not."),
 (T1, "An arm's length away, hips to the sideline, inside foot forward. Pressure, without reaching."),
 (T1, "On a reversal, the front line moves together. One takes the ball, the other drops to the middle."),
 (T1, "Why not chase? D one jumps at the ball, the gap opens, and one pass through the middle beats two defenders."),
 # 4 Sideline trap
 (T1, "Up the sideline, D one stays on the inside hip."),
 (T1, "Near half court, D three steps up and cuts off the sideline, D one closes from behind. The trap arrives with the dribble."),
 (T1, "D three in front, D one on the middle side, knees close. No split, no way back to the middle."),
 (T1, "Hands up, no reaching, no contact. The sideline helps you, and the offense has eight seconds to cross."),
 (T1, "And talk. Trap. Ball. Rotate."),
 (T1, "Unsupported: D three leaves too early, and the pass up the line is wide open."),
 # 5 Rotations behind the trap
 (T1, "Behind the trap, three defenders guard the passes that hurt."),
 (T1, "D two drops into the middle lane: the pass that beats any trap."),
 (T1, "D four drops to the frontcourt middle: the diagonal pass and the weak side."),
 (T1, "D five shades ball side, still the deepest: the pass up the line, and the basket."),
 (T1, "The pass back is allowed: it goes away from the basket."),
 (T1, "Every pass moves every job: ball, middle, next pass, basket."),
 # 6 Reacting to offensive solutions
 (T1, "One: the safety pass back. The front line sprints back up, the second line resets. Contain, no trap."),
 (T1, "Two: the reversal. D two takes the ball, D one drops to the middle, D four steps up, D three slides inside."),
 (T1, "Three: the middle. The nearest second-line defender stops the ball, the front line sprints back below it."),
 (T1, "Four: up the sideline. D five stops the ball. If D four has the basket and D three is close, trap again. If not, contain."),
 (T1, "Five: the long pass. D five stays between ball and basket and delays, while everyone sprints back."),
 (T1, "A second trap needs support. Without it, balance wins."),
 # 7 Selective vs constant
 (T1, "You don't have to trap every ball handler."),
 (T1, "Containment: slow the ball, push it wide, burn the clock, trap only a bad dribble."),
 (T1, "Aggressive: trap every sideline catch, more risk, more turnovers."),
 (T1, "Your goals, your personnel, the opponent and the game decide."),
 (T1, "The risk: an unnecessary trap leaves one defender against two, and the offense finds the open man."),
 # 8 Transition into half court
 (T1, "Ball past the second line, moving forward: the press is over."),
 (T1, "Basket first. Then stop the ball. Then the most dangerous player."),
 (T1, "Talk. The front line becomes the top of a two-three zone. The second line and D five become the back three."),
 (T1, "Stop pressing with foul trouble, tired legs, or an offense that has solved it."),
 # 9 Common mistakes
 (T1, "One. Front line too wide. Fix: stay connected."),
 (T1, "Two. An open middle. Fix: someone always owns it."),
 (T1, "Three. The second line traps too early. Fix: arrive with the dribble."),
 (T1, "Four. Silence. Fix: call trap, ball, rotate."),
 (T1, "Five. A safety too high. Fix: deeper than the deepest attacker."),
 (T1, "Six. Chasing the ball. Fix: protect space first."),
 (T1, "Seven. A slow reversal. Fix: move on the pass, not the catch."),
 (T1, "Eight. Pressing a broken press. Fix: sprint back."),
 (T1, "Nine. Reaching fouls. Fix: move your feet."),
 # 10 When to use it
 (T1, "Use it to control tempo, disrupt the offense, burn shot clock, and pressure while staying balanced."),
 (T1, "It punishes poor decisions and changes a game's rhythm."),
 (T1, "The price: the middle, quick reversals and long passes beat it. It is tiring. And broken, you defend outnumbered."),
 (T1, "Not safer. Not better. A tool for the right moment."),
 # 11 Complete game situations
 (T1, "Possession one. The ball goes wide."),
 (T1, "D one and D three trap, D two reads the pass. Turnover."),
 (T1, "Possession two. Controlled pressure, no trap."),
 (T1, "The ball crosses late, and the defense is already in its two-three."),
 (T1, "Possession three. A quick pass through the middle breaks the press."),
 (T1, "D five stops the ball, everyone sprints back, and the defense recovers."),
 (T3, "Protect the middle. Keep your lines. Push the ball to the sideline. Trap selectively. Rotate together. Protect the basket."),
 (T3, "E2A Learn. More than a game."),
]
CH = [0, 5, 9, 13, 19, 25, 31, 36, 40, 49, 53]
CHAPTERS = ['Understanding the 2-2-1 Press', 'Individual Defensive Responsibilities', 'Controlling the First Line', 'The Sideline Trap',
            'Rotations Behind the Trap', 'Reacting to Offensive Solutions', 'Selective Trapping vs Constant Pressure',
            'Transition Into Half-Court Defense', 'Common Mistakes', 'When to Use the 2-2-1 Press', 'Complete Game Situations']
s = {'id': 'E2AL-010', 'title': 'The 2-2-1 Full-Court Press',
     'note': 'E2A Learn 010. ONE continuous Nathaniel take (eleven_v4, no voice settings, prompt limit 5,000 characters). The edit generator finds each line by its index.',
     'chapters': [{'n': i + 1, 'title': t, 'line': CH[i]} for i, t in enumerate(CHAPTERS)],
     'lines': [list(x) for x in L]}
json.dump(s, open(os.path.join(D, 'script.json'), 'w'), indent=1)
