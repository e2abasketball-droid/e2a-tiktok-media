import json
# E2AL-007 European Spacing Principles. Chapter titles are NOT spoken: the chapter cards carry them.
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; E='tag:clear, emphatic'; D='tag:clear, decisive'
L=[
['tag:calm, confident, clear coaching tone',"European spacing. Not where to stand, but why players move, and how five players share the floor."],
# 1 why spacing matters (index 1)
[C,"Five defenders cannot cover the whole court. Spacing makes them choose."],
[C,"Here, the offense is crowded. Two players stand close together, and one defender guards both."],
[C,"Same defense, spaced floor. The driving lane opens, the passing angles are clean, and every helper must travel further."],
[S,"Spacing does not create the shot. It creates time to decide."],
# 2 alignments (5)
[C,"Five-out. Everyone on the perimeter, the paint empty for drives and cuts. The limit: no inside presence."],
[C,"Four-out, one-in. One big at the dunker spot occupies the rim protector, but he must stay out of the driving lane."],
[C,"Three-out, two-in. A high post and a low post. Strong inside, but the paint is busier."],
[S,"No alignment is better. It depends on your players, and what you want to create."],
# 3 dynamic (9)
[C,"Static spacing is a picture. Dynamic spacing is a reaction."],
[C,"When the ball moves, the spots move with it. Each player keeps a passing line."],
[C,"A teammate cuts, someone fills his space. A screen comes, the others make room."],
[S,"The defense helps, find the open window. Move with purpose, and stay balanced."],
# 4 middle penetration (13)
[C,"Middle penetration. The ball handler attacks the gap."],
[C,"The corners stay wide and deep, keeping their defenders out of the paint."],
[C,"The far wing slides behind the drive, as an outlet."],
[C,"The big moves into the space his defender leaves."],
[C,"If the big's defender steps up, the drop-off is open."],
[C,"If the wing's defender helps, the kick-out is open."],
[C,"If nobody helps, the driver finishes."],
[E,"Nobody runs toward the ball. That only brings another defender."],
# 5 baseline (21)
[C,"Baseline penetration. The driver beats his man along the baseline."],
[C,"The corner in his path lifts to the wing, and gives a pass back behind the drive."],
[C,"The big moves to the far side of the rim. If his defender steps up, the drop-off is open."],
[C,"The weak-side corner stays deep. His defender rotates onto the big, and the pass across the baseline is open."],
[D,"The mistake. The weak-side corner comes up toward the ball. One defender is close to both. The pass is gone."],
[C,"Stay deep, and the same help leaves a shooter open."],
# 6 drive kick extra (28)
[C,"Drive, kick, and extra pass. Penetration forces help. The help leaves a shooter."],
[C,"The closeout arrives. If it is late or short, shoot."],
[C,"If the defender flies at him, attack the closeout."],
[C,"If another defender rotates, make the extra pass."],
[S,"Each pass keeps the advantage, or makes it bigger."],
# 7 weak side (33)
[C,"The weak side is not resting. It keeps the help defenders busy."],
[C,"Stay at a useful distance: close enough for a pass, far enough that one defender cannot guard two."],
[C,"When your defender turns to the ball, relocate into his blind side. Punish too much help."],
[C,"Cut along the baseline when your defender turns his head, and arrive when the driver sees you."],
[D,"If the advantage is already there, do not move. Unnecessary movement brings your defender back."],
# 8 pick and roll (38)
[C,"The pick and roll. Two players run it, but five players decide it."],
[C,"Poor corner spacing. The corner stands too close, so the low defender helps on the roller and still guards him."],
[C,"Wide and deep, the corner pulls the help away, and the roller is free."],
[C,"The interior player must stay out of the roll lane. Here, he stands in the middle, and blocks the roller."],
[C,"At the dunker spot, he pins his defender, and the lane stays open."],
[C,"When the wing's defender helps, the wing relocates, and the kick-out is open."],
[S,"A pick and roll is a five-player action."],
# 9 mistakes (45)
[D,"Two players in one space: one defender guards both."],
[D,"Too close to the ball handler. Your defender is already helping."],
[D,"Cutting into the driving lane blocks your own teammate. Clear the lane."],
[D,"Moving toward the ball without purpose brings a defender with you."],
[D,"Standing still after a rotation. Relocate."],
[D,"The weak side too close. One helper guards two. Stay wide."],
[D,"Too many bodies in the paint. Clear it."],
[D,"Passing without purpose. The defense stays set. Pass to create an advantage."],
# 10 game situations (53)
[C,"Possession one, at game speed."],
[C,"Middle drive, the help comes, kick-out, and the extra pass finds the open shooter."],
[C,"Possession two."],
[C,"Baseline drive. The corner lifts, the big moves away, and the weak-side corner stays deep for the open three."],
[C,"Possession three."],
[C,"Pick and roll. The low man tags the roller, the kick goes to the corner, and one more pass finds the shot."],
[S,"Occupy useful spaces. Keep your passing angles. React to penetration. Read the help. Stay balanced. Create the advantage, and keep it."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
# ---------------------------------------------------------------- V4 (owner review 16 Dec 2026)
# The original 60 lines come from the ONE 8 Dec take (never regenerated). V4 replaces / inserts 13 lines that come from ONE
# new Nathaniel take (patch_v4.json, 1,023 cr). src = ['orig', k] (index in the 8 Dec script) or ['v4', j] (patch line).
P = json.load(open('patch_v4.json'))['lines']
V4 = [('orig', k) for k in range(0, 3)] + [('v4', 0)] + [('orig', k) for k in range(4, 15)] + [('v4', 1)] + \
     [('orig', k) for k in range(16, 22)] + [('v4', 2), ('v4', 3), ('v4', 4), ('orig', 23)] + [('v4', j) for j in range(5, 11)] + \
     [('orig', k) for k in range(27, 42)] + [('v4', 11)] + [('orig', k) for k in range(43, 55)] + [('v4', 12)] + [('orig', k) for k in range(56, 60)]
L4 = [list(L[k]) if src == 'orig' else list(P[k]) for src, k in V4]
assert len(L4) == 65 and L4[24][1].startswith('Scenario A') and L4[47][1].startswith("When the wing") and L4[60][1].startswith('Baseline drive. The ball-side')
json.dump({'id':'E2AL-007','title':'European Spacing Principles','note':'E2A Learn 007. ONE continuous Nathaniel take (eleven_v4, no voice settings). Chapter titles are on the cards, not spoken. The edit generator finds each line by its index.','lines':L4,'src':[list(x) for x in V4],'lines_v3':L},open('script.json','w'),indent=1)
print(len(L4), sum(len(x[1].split()) for x in L4))
