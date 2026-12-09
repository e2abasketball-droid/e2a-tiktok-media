#!/usr/bin/env python3
"""E2AL-026 script source -> script.json (one Nathaniel take, prompt <= 5,000 characters incl. tags).
Breaking a 1-2-2 Full-Court Press (offence view of E2AL-025 "The 1-2-2 Full-Court Press")."""
import json, os
C = 'calm, clear coaching tone'
E = 'energetic, building intensity, clear'
O = 'calm, confident, authoritative coaching tone'
L = [
 (O, "Breaking a 1-2-2 full-court press. One defender in front, two in the middle, two deep. Beat the lines, not the players."),
 (C, "Chapter one. Introduction."),
 (C, "In E2A Learn twenty-five, we built the 1-2-2 press. Now we attack it."),
 (C, "There is no single play to memorize. Use principles: spacing, the middle, ball reversal, and passes between the lines. Read the defense, then choose."),
 (C, "Chapter two. Recognizing the 1-2-2 press."),
 (C, "One defender in front, near the inbounder. Two wings wait near the free-throw line extended. Two deep defenders protect half court and the basket."),
 (C, "Their plan: allow the first pass, push the ball to the sideline, and trap it with the point and the wing."),
 (C, "Count the lines. The space behind each line is where you want the ball."),
 (C, "Chapter three. Initial offensive alignment."),
 (C, "Five players, five spaces. The inbounder. Two receivers, high and wide. One player in the middle, between the first and second line. One player deep, to stretch the back line."),
 (C, "Width keeps the trappers apart. Depth keeps the deep defenders honest. The middle player gives the ball a way through."),
 (C, "Chapter four. Creating multiple inbound options."),
 (C, "The point defender can only guard one side. Two receivers, two outside options. He takes one, the other is open."),
 (C, "Add the middle flash, and a long option deep. The inbounder fakes, and passes away from the defender's hands. Five seconds. After a made basket, he may run the baseline to change the angle."),
 (C, "Chapter five. Attacking the first defensive line."),
 (C, "After the catch, the point and the wing come to trap. Do not wait for them."),
 (C, "Pass back to the inbounder, now on the court, and swing it. The point defender cannot cover both sides. The first line is beaten."),
 (C, "Chapter six. Using the middle of the court."),
 (C, "The middle is the weak spot of the press. From there you can pass to both sides, and forward."),
 (C, "Flash into the middle when the defenders commit to the ball. Catch, pivot, and face the court."),
 (C, "Chapter seven. Passing between defensive lines."),
 (C, "The best receiver stands in the gap: behind one line, in front of the next. Not behind a defender, in a passing lane."),
 (C, "Before the catch, scan. Look over your shoulder, find the deep defenders, then show your hands."),
 (C, "When the back line shifts to the ball, the far lane opens. A diagonal pass forward, thrown ahead of your teammate."),
 (C, "Chapter eight. Ball reversal."),
 (C, "The press shifts to the ball. Change sides before the trap closes, and the defense must run the whole width of the court."),
 (C, "Back, then across. Quick, sharp passes. Attack the weak side right away."),
 (C, "Chapter nine. Avoiding sideline traps."),
 (C, "The sideline is a sixth defender. Do not dribble into the corner it creates."),
 (C, "Pass before the trap closes. If it closes, stay calm. Pivot away, ball high, and find the outlet or the middle."),
 (C, "Chapter ten. Attacking the back line."),
 (C, "Two deep defenders guard half court. Catch in the middle, past the second line, and both must decide."),
 (C, "If one steps up, pass behind him. If they stay deep, dribble forward under control and make them commit."),
 (C, "Chapter eleven. Creating numerical advantages."),
 (C, "Every line you beat leaves defenders behind the ball. Three attackers against two defenders. Fill the lanes, keep the width."),
 (C, "Make a defender commit, then pass. Three on two becomes two on one. Layup."),
 (C, "Read the numbers. With an advantage, accelerate. Without it, slow down, keep the ball, and set up your offense."),
 (E, "Watch it at game speed."),
 (C, "Two options, the ball is in. Back, and across. Middle flash between the lines. Diagonal pass ahead. Three on two, one more pass, layup."),
 (C, "Against an aggressive press, the gaps are bigger: pass early and go deep. Against a passive press, be patient and use the middle. If the deep defenders step up, the space is behind them."),
 (C, "Chapter twelve. Common mistakes."),
 (C, "Dribbling into the trap. Pass before it closes, or reverse the ball."),
 (C, "Poor spacing. Two players in one space let one defender guard both. Spread out."),
 (C, "Ignoring the middle. Nobody between the lines. Put a player in the gap."),
 (C, "Forcing long passes. A lob over the press is a steal for the deep defender. Take the short pass first."),
 (C, "Receiving without scanning. The trap is already there. Look before the ball arrives."),
 (C, "Rushing after breaking the press. A quick contested shot wastes the advantage. No numbers? Set up the offense."),
 (C, "Chapter thirteen. Key takeaways."),
 (O, "Spread the floor. Give two options on the inbound. Use the middle. Pass between the lines. Reverse before the trap closes. Attack the back line with numbers, and know when to slow down."),
 (O, "Beat the press with passes, not dribbles. E2A Learn. More than a game."),
]
s = {'id': 'E2AL-026', 'title': 'Breaking a 1-2-2 Full-Court Press',
     'note': 'E2A Learn 026. ONE continuous Nathaniel take (eleven_v4, no voice settings, prompt limit 5,000 characters). The edit generator finds each line by its index.',
     'lines': [['tag:' + t, x] for t, x in L]}
D = os.path.dirname(os.path.abspath(__file__))
json.dump(s, open(os.path.join(D, 'script.json'), 'w'), indent=1, ensure_ascii=False)
