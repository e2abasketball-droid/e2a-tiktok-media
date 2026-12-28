#!/usr/bin/env python3
"""E2AL-058 script source -> script.json (one Nathaniel take, prompt <= 5,000 characters incl. tags).
The 2-1-2 Three-Quarter Court Press (Defense / Press Defense). ONE specific E2A version (learn/lib/press212.py): the front
pair picks up at the far free-throw line and ALLOWS the inbound, the central interceptor guards the lanes between the lines
and traps from the FRONT on the trigger (sideline, before half court) with the ball-side front defender; the weak front
defender replaces him in the middle; the two deep defenders NEVER trap (ball-side = up the line, weak side = basket); the
press falls back into the half-court 2-1-2 zone. Differs from E2AL-010 (2-2-1: front + second-liner trap, ONE safety) and
from a 2-1-2 half-court zone (no traps, waits in the half court). FIBA wording as E2AL-045 (Art. 28 eight seconds,
33 cylinder)."""
import json, os
C = 'calm, clear coaching tone'
E = 'energetic, building intensity, clear'
O = 'calm, confident, authoritative coaching tone'
L = [
 (O, "The two-one-two three-quarter court press. Two in front. One in the middle. Two at home."),
 (C, "Chapter one. Understanding the pressing structure."),
 (C, "Two front defenders pick up near the free-throw line. One central interceptor guards the middle. Two deep defenders stay home."),
 (C, "Controlled pressure. We allow the inbound, we never chase, we take the middle away, and we trap only on the trigger."),
 (C, "Not the two-two-one press, which keeps one safety. Not the two-one-two zone, which waits in the half court."),
 (C, "This is our version. Other coaches use other rules. All five must play the same ones."),
 (C, "Chapter two. Front-line responsibilities."),
 (C, "The front pair starts inside the receivers, close enough that nobody dribbles between them."),
 (C, "The ball-side defender meets the catch on the inside shoulder. Arm's length, no reach. He turns the ball to the sideline."),
 (C, "His partner sinks into the middle and closes the central driving lane."),
 (C, "And they talk. Ball. Help. Middle."),
 (C, "Chapter three. The central interceptor."),
 (C, "The middle defender lives between the lines. Every forward pass must get past him."),
 (C, "He reads the passer's eyes. When a pass floats, he jumps it."),
 (C, "Controlled interceptions: he only goes when he is sure. If not, he stops the ball in front."),
 (C, "When the ball moves on, he recovers to the middle first."),
 (C, "Chapter four. The two deep defenders."),
 (C, "The deep pair protects the basket. Always deeper than the deepest attacker."),
 (C, "Ball side reads the pass up the sideline. Weak side guards the basket and the diagonal."),
 (C, "They never both leave. If one steps up, the other drops to the rim."),
 (C, "They see everything: they call the cutters early."),
 (C, "Chapter five. Creating selective traps."),
 (C, "The trigger: sideline, head down, near the centre line. Now the middle defender comes."),
 (C, "From the front, low and under control. The front defender closes from behind and seals the middle. Knee to knee. No gap."),
 (C, "Hands up, vertical. Reaching is a foul. The sideline, the centre line and the eight seconds trap with us."),
 (C, "Behind the trap, three adjust. The weak front defender takes the middle."),
 (C, "Ball-side deep takes the pass up the line. Weak-side deep takes the basket."),
 (C, "The pass back is free. We give it. Never the middle. Never the basket."),
 (C, "Chapter six. Responding to ball reversal."),
 (C, "Back, then across. Nobody chases."),
 (C, "The shape slides while the ball is in the air. The new ball-side front defender meets it. His partner sinks."),
 (C, "The interceptor and the deep pair slide too. Same shape, other side."),
 (C, "Chasing destroys the spacing. One defender out of line, and the gaps open."),
 (C, "Chapter seven. Defending central progression."),
 (C, "The offense wants the ball behind the front line."),
 (C, "If it gets there, the middle defender stops it in front. No lunge."),
 (C, "The front pair digs from behind and sprints back below the ball. The deep pair holds the basket."),
 (C, "The weak spot: during a trap, the middle belongs to a teammate who is still arriving. Quick passes find that gap."),
 (C, "Chapter eight. Transition into half-court defense."),
 (C, "The ball crosses half court under control. The press is over."),
 (C, "Call it. Sprint back. Basket first, ball second, shooters third."),
 (C, "The same five shrink into the two-one-two zone. The front pair at the top, the interceptor in the middle, the deep pair low."),
 (C, "The press is finished. Protect the paint."),
 (C, "Chapter nine. Common mistakes."),
 (C, "Front defenders too far apart. The dribbler splits them. Stay close enough to help."),
 (C, "An open middle. The interceptor drifts to the ball, and one pass breaks the press. He never leaves the middle."),
 (C, "Unsupported traps. Nobody covers the pass up the line. Trap only when the three behind are ready."),
 (C, "Poor depth. Both deep defenders play high. One pass over the top: layup. One always stays home."),
 (C, "Gambling. The interceptor jumps a pass he cannot reach. Now the offense has numbers. Go only when sure."),
 (C, "Delayed recovery. The press is broken, and everyone jogs. Sprint back, protect the basket."),
 (C, "Chapter ten. Complete game situations."),
 (E, "Situation one. Controlled pressure."),
 (C, "Inbound allowed. Turned, contained, reversed, nobody chases. The offense crosses late, and the zone is waiting."),
 (E, "Situation two. The sideline trap."),
 (C, "Turned up the line, trapped before half court. The pass to the middle is picked off."),
 (E, "Situation three. The central attack."),
 (C, "A flash behind the front line. The middle defender stops it, the deep pair holds, the front sprints back. Contested shot."),
 (C, "Compared with the two-two-one: it traps with a second-line defender and leaves one safety. The two-one-two traps with the interceptor and keeps two at home."),
 (C, "Less risk, more control. Its weakness: the gaps behind the front line."),
 (O, "Two in front. One in the middle. Two at home. Trap with support. E2A Learn. More than a game."),
]
s = {'id': 'E2AL-058', 'title': 'The 2-1-2 Three-Quarter Court Press',
     'note': 'E2A Learn 058. ONE continuous Nathaniel take (eleven_v4, no voice settings, prompt limit 5,000 characters). The edit generator finds each line by its index.',
     'lines': [['tag:' + t, x] for t, x in L]}
D = os.path.dirname(os.path.abspath(__file__))
json.dump(s, open(os.path.join(D, 'script.json'), 'w'), indent=1, ensure_ascii=False)
w = sum(len(x.split()) for _, x in L)
print(len(L), 'lines', w, 'words')
