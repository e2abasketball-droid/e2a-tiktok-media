import json
# E2AL-052 Defensive Rebounding and Box-Out Principles. Chapter titles are NOT spoken: the chapter cards carry them.
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; D='tag:clear, decisive'
L=[
# 0 intro (0)
['tag:calm, confident, clear coaching tone',"Great defense. A tough, contested shot. It misses."],
[C,"And the offense gets the ball back."],
[S,"A defensive possession is not over until we secure the rebound. All five players."],
# 1 finishing (3)
[C,"Twenty seconds of good defense: help, rotate, contest."],
[C,"Then nobody finds a body. The shooter's teammate walks in, and scores."],
[C,"A second chance erases all the work before it."],
[S,"Forcing a miss is half the job. The rebound finishes it."],
# 2 recognizing (7)
[C,"The shot goes up. Now, four things."],
[C,"First, identify the threat: who is coming to the glass?"],
[C,"Second, keep the basket in your awareness, without turning to watch it."],
[C,"Third, get to legal position, between your player and the rim."],
[C,"Fourth, do not ball-watch. The ball will come down. The opponent is already moving."],
# 3 box-out (12)
[C,"The box-out is a sequence."],
[C,"Locate your opponent. See him, step toward him."],
[C,"Make contact with your back and forearm, legally, inside your cylinder."],
[C,"Wide base, low hips, arms up. Hold the space."],
[C,"Then release, and pursue the ball."],
[D,"Boxing out does not allow holding, pushing, or displacing an opponent."],
[D,"Wrong: hands grab the jersey. Or arms push him out of the way. Foul."],
[C,"Right: body contact, feet moving, hands free for the ball."],
# 4 interior (20)
[C,"Now the interior player: bigger, stronger, closer to the rim."],
[C,"Win early. Meet him before he gets deep position."],
[C,"Get low: leverage beats size."],
[C,"Seal with your hips, and keep your feet moving to stay in front."],
[C,"And you are not alone. A teammate digs in, and helps finish the play."],
[S,"Size matters. Timing, position, and effort matter more."],
# 5 weak side (26)
[C,"Weak-side rebounding."],
[C,"Many missed shots come off away from the shot side."],
[C,"So the weak-side defenders have big jobs."],
[C,"The low helper finds the nearest threat, and holds the paint."],
[C,"A shot from the corner, a shot from the wing, a shot from the top: each creates different angles."],
[S,"But the rebound direction is probability, not certainty. Box out first, then read the ball."],
# 6 long (32)
[C,"Long rebounds."],
[C,"A three-pointer can come off long, toward the free-throw line or the wing."],
[C,"The perimeter defender contests, then finds the shooter, and boxes out."],
[C,"Guards: hold the elbows and the free-throw line area."],
[D,"Releasing early into transition leaves the long rebound to the offense."],
[S,"Finish the rebound first. Then run."],
# 7 rotations (38)
[C,"After rotations, your original player may be somewhere else."],
[C,"After a pick and roll, the guard may be inside the roller."],
[C,"After help defense, the helper takes the nearest threat."],
[C,"After a switch, the small defender fights early, and a teammate helps."],
[C,"After a closeout, find the shooter, then get back to the glass."],
[C,"After an X-out, the nearest body is your assignment."],
[S,"The rule: box out the nearest threat to the rim. Talk, and claim him."],
# 8 securing (45)
[C,"The ball is in your hands. Not done yet."],
[C,"Two hands. Chin it. Elbows out, legally."],
[C,"Land balanced on two feet, and protect the ball from the reach."],
[C,"Pivot, and look up the floor."],
[C,"Find the outlet: the guard on the sideline, ahead of the defense."],
[S,"Secure first. Then outlet. Then attack."],
# 9 mistakes (51)
[D,"Watching the shot without finding an opponent."],
[D,"Fix it: find a body first."],
[D,"Turning to the rim too early."],
[D,"Fix it: contact first, then turn."],
[D,"Pushing or holding. Foul."],
[D,"Fix it: legal body contact, hands free."],
[D,"Assuming a teammate will get it."],
[D,"Fix it: every player rebounds."],
[D,"Leaving the weak-side threat open."],
[D,"Fix it: the low helper claims him."],
[D,"Leaking out early."],
[D,"Fix it: rebound, then run."],
[D,"Outlet before the ball is secure. Turnover."],
[D,"Fix it: chin it, land, then pass."],
# 10 games (65)
[C,"Four possessions, five on five. First, an interior box-out."],
[C,"The post player seals the big. The ball comes off, and he secures it."],
[C,"Second, a perimeter shot from the wing."],
[C,"It comes off long to the weak side. The weak-side guard is there."],
[C,"Third, after a rotation."],
[C,"Help, rotate, closeout, contest. Each defender boxes the nearest threat."],
[C,"Fourth, a failed box-out."],
[D,"The defender ball-watches. The offense rebounds, and scores."],
[C,"Now the corrected version. Find, hit, hold, and the defense secures it."],
[S,"Find a body. Make legal contact. Hold the space. Pursue the ball. Secure it. Outlet. Five players, every possession."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-052','title':'Defensive Rebounding and Box-Out Principles','note':'E2A Learn 052. ONE continuous Nathaniel take (eleven_v4, no voice settings). Chapter titles are on the cards, not spoken. The edit generator finds each line by its index.','lines':L},open('script.json','w'),indent=1)
print(len(L), sum(len(x[1].split()) for x in L))
