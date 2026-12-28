#!/usr/bin/env python3
"""E2AL-045 script source -> script.json (one Nathaniel take, prompt <= 5,000 characters incl. tags).
The 1-3-1 Three-Quarter Court Press (Defense / Press Defense). Differs from E2AL-013 (1-3-1 zone, contain) and E2AL-035
(1-3-1 half-court trap, pick-up past the centre line): this press picks the ball up at the far free-throw line, ALLOWS the
inbound, steers the ball up one sideline and traps BEFORE the centre line (backcourt), then falls back into the 1-3-1 zone.
Rules kit: learn/lib/press131.py (shared with E2AL-049). FIBA wording as E2AL-035 (2024 OBR / OBRI: Art. 17 throw-in 5 s,
27 closely guarded 5 s, 28 eight seconds, 30 ball returned to the backcourt, 33 cylinder / legal guarding position)."""
import json, os
C = 'calm, clear coaching tone'
E = 'energetic, building intensity, clear'
O = 'calm, confident, authoritative coaching tone'
L = [
 (O, "The one-three-one three-quarter court press. Let them inbound. Then take the court away."),
 (C, "Chapter one. Understanding three-quarter court pressure."),
 (C, "Full-court pressure starts on the inbound. Half-court pressure waits at the centre line. Three-quarter pressure lives in between: it picks up near the free-throw line, and attacks before half court."),
 (C, "Not our one-three-one zone, which contains. Not the half-court trap, which waits past the centre line."),
 (C, "We allow the inbound on purpose. It gives our five time to get organized."),
 (C, "Chapter two. The initial alignment."),
 (C, "One front defender at the free-throw line. Three across the middle, just before half court. One safety, deep."),
 (C, "The front defender turns the ball. The wings wait on the sidelines, and trap. The middle owns the centre."),
 (C, "The safety protects the basket and every long pass."),
 (C, "One philosophy for all five: show the sideline, take the middle, trap before half court, and protect the basket first."),
 (C, "Chapter three. Influencing the ball."),
 (C, "The front defender meets the catch on the inside shoulder, an arm's length away."),
 (C, "He does not reach. He takes away the middle, and turns the dribbler up the sideline."),
 (C, "Controlled pressure: fast enough to push, slow enough to stay in front."),
 (C, "The wing waits ahead, near half court. The middle defender slides to the ball side."),
 (C, "Chapter four. Creating the first trap."),
 (C, "The trigger: the dribbler is on the sideline, head down, near the centre line. Now the wing comes."),
 (C, "From the front, low and under control. The front defender closes from behind and seals the middle. Knee to knee. No gap."),
 (C, "Hands up, vertical: each defender owns his cylinder. Reaching or pushing is a foul."),
 (C, "The clock helps us: eight seconds to reach the frontcourt, five for a closely guarded player holding the ball. The sideline and the centre line trap with us."),
 (C, "And talk. The wing calls the trap. The others answer with their jobs."),
 (C, "Chapter five. Rotations behind the trap."),
 (C, "Two defenders trap. Three guard the closest passes."),
 (C, "The middle defender takes the pass to the centre. The safety moves up the line."),
 (C, "The weak-side wing drops to the basket and reads the diagonal."),
 (C, "The pass back is free. We give it. We never give the middle, or the basket."),
 (C, "Chapter six. Reacting to ball reversal."),
 (C, "The ball goes back, then across. Nobody chases it."),
 (C, "The front defender sprints across, inside the ball. The other wing steps up. The first wing drops to the middle."),
 (C, "The middle and the safety slide with the ball. Same shape, other side."),
 (C, "Fast reversal: contain, no trap. Shift while the ball is in the air."),
 (C, "Chapter seven. Protecting against long passes."),
 (C, "The safety is the last line. Always deeper than the deepest attacker, between the ball and the basket."),
 (C, "He reads the passer's eyes. A lob hangs, and he takes it."),
 (C, "If it is caught, he stops it in front and delays. Help sprints back."),
 (C, "Now the safety plays too high. One pass over his head, and it is a layup."),
 (C, "Chapter eight. Transition into half-court defense."),
 (C, "The ball crosses half court under control. The press is over."),
 (C, "Call it. Sprint back. Basket first, ball second, shooters third."),
 (C, "The same five slide into the one-three-one zone: front defender to the top, wings to the wings, middle to the high post, safety to the baseline."),
 (C, "Or your designated half-court system: same priorities, then match up."),
 (C, "Chapter nine. Common mistakes."),
 (C, "Pressing before everyone is organized. The safety is not home. Long pass, layup. Get set first."),
 (C, "Leaving the middle open. One pass to the centre, the press is broken. The middle defender never leaves it."),
 (C, "Unsupported traps. Nobody covers the sideline pass. Trap only when the three behind are ready."),
 (C, "Poor safety position. Too high, and the long pass is free. Stay deeper than the deepest attacker."),
 (C, "Slow reactions to reversal. The weak side is open. Shift on the pass."),
 (C, "Unnecessary fouls. Reaching from behind. Hands up, feet first."),
 (C, "Failure to recover. The press is broken, and everyone jogs. Sprint back, protect the basket."),
 (C, "Chapter ten. Complete game situations."),
 (E, "Situation one. The sideline trap."),
 (C, "Inbound allowed. Turned up the line, trapped before half court. The lob is picked off in the middle."),
 (E, "Situation two. Ball reversal."),
 (C, "Back, then across. The press shifts, no chasing, contain on the other side. Eight seconds."),
 (E, "Situation three. The press is broken."),
 (C, "A pass up the line beats the trap. The safety delays, everyone sprints back, the zone is set. Contested shot."),
 (C, "Use it to change the tempo, after a made basket, or against a weak ball handler. Its weaknesses: the middle, the long pass, and tired legs."),
 (O, "Show the sideline. Take the middle. Trap with support. Protect the basket. E2A Learn. More than a game."),
]
s = {'id': 'E2AL-045', 'title': 'The 1-3-1 Three-Quarter Court Press',
     'note': 'E2A Learn 045. ONE continuous Nathaniel take (eleven_v4, no voice settings, prompt limit 5,000 characters). The edit generator finds each line by its index.',
     'lines': [['tag:' + t, x] for t, x in L]}
D = os.path.dirname(os.path.abspath(__file__))
json.dump(s, open(os.path.join(D, 'script.json'), 'w'), indent=1, ensure_ascii=False)
w = sum(len(x.split()) for _, x in L)
print(len(L), 'lines', w, 'words')
