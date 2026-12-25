#!/usr/bin/env python3
"""E2AL-036 script source -> script.json (one Nathaniel take, prompt <= 5,000 characters incl. tags).
Breaking Half-Court Traps (offence; chapter 8 breaks the 1-3-1 half-court trap of E2AL-035).
FIBA Official Basketball Rules 2024 (valid 1 Oct 2024): Art. 23 out of bounds (the lines are out), Art. 25 travelling
(pivot foot; jump and land with the ball), Art. 27 closely guarded (holding, 5 s), Art. 30 ball returned to the backcourt
(the centre line is part of the backcourt)."""
import json, os
C = 'calm, clear coaching tone'
E = 'energetic, building intensity, clear'
O = 'calm, confident, authoritative coaching tone'
L = [
 (O, "Breaking half-court traps. Two defenders, one ball, and a sideline. See it early, stay calm, make them pay."),
 (C, "Chapter one. Understanding half-court traps."),
 (C, "Some defenses wait until you cross half court. Then they trap where the floor is small."),
 (C, "Four common places. The sideline near half court. The wing. The deep corner. And after a ball screen, when both defenders jump the ball."),
 (C, "Why there? The sideline and the baseline are out of bounds. Touch the line with the ball, and it is the other team's ball."),
 (C, "And once your team controls the ball in the frontcourt, you cannot take it back. The center line belongs to the backcourt. Step on it with the ball, and it is a violation."),
 (C, "So near half court, the ball handler has only half the floor. The defense uses the lines as extra defenders."),
 (C, "Chapter two. Recognizing the trap before it happens."),
 (C, "A trap is visible before it arrives. Watch the second defender."),
 (C, "He leaves his man and creeps toward the ball. His stance pushes you to the sideline. You hear the call. Your space gets smaller."),
 (C, "Read it early, and pass before the trap closes. A trap you avoid is easier than a trap you escape."),
 (C, "Chapter three. Maintaining a live dribble."),
 (C, "If you still have your dribble, you still have options."),
 (C, "Retreat dribble: two or three controlled steps back, away from the trap. Stay inside the lines, and stay off the center line."),
 (C, "Change direction, stay balanced, eyes up. Every step back opens a better passing angle."),
 (C, "But dribbling is not always the answer. When the angle is open, release the ball."),
 (C, "Chapter four. Ball protection and pivoting."),
 (C, "If the trap closes after you stop, protect the ball. High and tight, or low and away from their hands."),
 (C, "Keep your pivot foot down. Step through, step back, and turn to face the court. Lift the pivot foot before the release, and it is traveling."),
 (C, "Eyes up. Find the open teammate. Fake to move the hands, then pass. Holding the ball while closely guarded, you have five seconds."),
 (C, "No panic passes, and no jumping without a target. Jump and land with the ball, and it is traveling."),
 (C, "Chapter five. Creating support triangles."),
 (C, "Two defenders are on the ball, so somebody is open. Teammates must get there."),
 (C, "One player flashes to the middle. One comes to the sideline, ahead of the ball. One stays behind the ball as a safety, in the frontcourt. The weak side spaces for the reversal."),
 (C, "Static teammates let three defenders guard four. Moving teammates make the trap a gamble."),
 (C, "Chapter six. Passing out of a trap."),
 (C, "The defense decides the pass. If the gap between the trappers is open, pass through the middle."),
 (C, "If the middle is closed, use the nearby safety."),
 (C, "If the rotation is late, pass beyond the trap, up the sideline. Then reverse the ball to the weak side."),
 (C, "Avoid the long cross-court pass. It floats. The interceptor is waiting."),
 (C, "Chapter seven. Exploiting the four-on-three."),
 (C, "When the ball leaves the trap, two defenders are left behind it. Four attackers against three."),
 (C, "Attack right away. Catch in the middle, turn to the rim. Drive and kick. One more pass if the help arrives."),
 (C, "Look weak side. The last defender cannot guard two players."),
 (C, "If the defense recovers, the advantage is gone. Reset, and run your offense."),
 (C, "Chapter eight. Breaking a 1-3-1 half-court trap."),
 (C, "In E2A Learn thirty-five, the 1-3-1 traps the wing with the chaser and the wing defender."),
 (C, "Put a player in the middle, behind the chaser. Put two more on the diagonals: the short corner and the opposite slot."),
 (C, "Wing trap. Pass to the middle, and turn. Now the baseline defender must choose. Hit the short corner, or reverse to the weak side."),
 (C, "Watch the defense recover into shape. No shot? Swing it again."),
 (C, "Chapter nine. Common mistakes."),
 (C, "Dribbling into the corner. Pass before you get there."),
 (C, "Ending the dribble too early. Keep it alive until you have an angle."),
 (C, "Jumping without a pass. Stay on the floor and pivot."),
 (C, "Static teammates. Move to the ball and give a target."),
 (C, "Two players in the same outlet. One defender guards both. Spread out."),
 (C, "Forcing the pass. A lob over the trap becomes a steal."),
 (C, "Forgetting the center line. One step back across it is a backcourt violation."),
 (C, "Rushing the shot. You escaped the pressure. Now find the best shot."),
 (C, "Chapter ten. Complete game situations."),
 (E, "Three possessions at game speed."),
 (C, "Possession one. The guard reads the second defender and passes before the trap closes."),
 (C, "Possession two. A sideline trap closes. Pivot, the middle flash, and reverse."),
 (C, "Possession three. A corner trap. Pass out, four on three, one more pass, open shot."),
 (O, "Key takeaways. See the trap early. Keep your dribble while it helps. Pivot and protect the ball. Give the passer a triangle. Pass, then attack the numbers. And respect the lines."),
 (O, "Break the trap with your eyes, your feet, and your teammates. E2A Learn. More than a game."),
]
s = {'id': 'E2AL-036', 'title': 'Breaking Half-Court Traps',
     'note': 'E2A Learn 036. ONE continuous Nathaniel take (eleven_v4, no voice settings, prompt limit 5,000 characters). The edit generator finds each line by its index.',
     'lines': [['tag:' + t, x] for t, x in L]}
D = os.path.dirname(os.path.abspath(__file__))
json.dump(s, open(os.path.join(D, 'script.json'), 'w'), indent=1, ensure_ascii=False)
print(len(L), 'lines', sum(len(x.split()) for _, x in L), 'words')
