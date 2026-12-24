import json
# E2AL-017 The Read and React Offense. Chapter titles are NOT spoken: the chapter cards carry them.
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; E='tag:clear, emphatic'; D='tag:clear, decisive'
L=[
['tag:calm, confident, clear coaching tone',"The read and react offense. No memorized play can predict every defense. So we teach players to read, and to react."],
# 1 introduction (1)
[C,"In European basketball, coaches talk about basketball IQ. It is not talent. It is decision making."],
[C,"The defense always gives you something. A player with IQ sees it first, and takes it."],
[S,"We start from a simple five-out structure, and build a system of reads."],
# 2 principles vs set plays (4)
[C,"A set play tells every player where to go. It works, until the defense takes the first option away."],
[C,"Principles tell players what to do when the defense moves. Same start, different answers."],
[C,"The guard wants to pass to the wing. If the wing is denied, he cuts backdoor."],
[C,"If the pass is caught and the passer's defender relaxes, the passer cuts in front for a give and go."],
[C,"If the defender jumps to the ball, the passer cuts through, and everyone fills the open spots."],
[S,"Three defenses, three answers. Nothing is forced. The defense decides, and we react."],
# 3 spacing (10)
[C,"Everything starts with correct spacing. Five players on the perimeter, four to five meters apart."],
[C,"Two wings, two corners, and the ball at the top. The paint stays empty, for drives and cuts."],
[C,"When the ball moves, the spacing moves with it. Each player keeps a passing line."],
[S,"Good spacing makes every help defender travel further."],
# 4 pass and cut (14)
[C,"Pass and cut. The first rule: after a pass, you move."],
[C,"The guard passes to the wing. His defender turns his head to follow the ball."],
[C,"That is the moment. The passer cuts in front, and the return pass arrives on time."],
[E,"The cut starts with the pass, not before. The timing creates the advantage."],
# 5 filling empty spaces (18)
[C,"Filling empty spaces. Every cut leaves a hole, and a teammate fills it."],
[C,"This time, the defender jumps to the ball. So the cutter keeps going, and clears to the weak-side corner."],
[C,"The corner lifts to the wing. The wing fills the top. Five-out again, in two seconds."],
[S,"Now the ball can be reversed. Fill the space behind the cutter, never the space he is cutting to."],
# 6 denial (22)
[C,"Reading defensive denial. The defender overplays the passing lane, his hand in the line."],
[C,"Do not fight for the ball. Take him one step up, then cut hard behind him to the basket."],
[C,"The passer reads the cut. A bounce pass, away from the defender."],
[C,"The corner stays deep, so his defender cannot help. Denial becomes a layup."],
# 7 penetration (26)
[C,"Reacting to dribble penetration. When the ball goes to the rim, everybody moves."],
[C,"The ball-side wing slides down, into the helper's blind spot."],
[C,"The weak-side wing moves to the top, behind the drive, as a safety outlet."],
[C,"The corners stay wide and deep. Their defenders must choose: help, or stay home."],
[S,"If nobody helps, the driver finishes. Nothing is fixed: every reaction depends on the defense."],
# 8 drive and kick (31)
[C,"Drive and kick. The drive pulls a defender out of position."],
[C,"The wing's defender helps. The driver sees it, and kicks the ball out before he is stopped."],
[C,"The shooter is already set, hands ready, feet behind the line."],
[E,"The closeout is late. Catch, and shoot."],
# 9 extra pass (35)
[C,"The extra pass. A good shot can become a great shot."],
[C,"This time, the defense rotates. The corner defender closes out to the wing."],
[C,"That leaves the corner. One more pass, and the shot is open."],
[S,"Do not take the first shot. Make the defense run one more time."],
# 10 combining reads (39)
[C,"Combining reads. One possession, several decisions, at game speed."],
[C,"Pass to the wing. The defender jumps to the ball, so the passer cuts through."],
[C,"The spots are filled, and the ball is reversed to the top."],
[C,"The drive. The help comes from the wing, and the ball is kicked out."],
[C,"The corner defender rotates up. Extra pass, and an open three."],
[S,"Nobody called a play. Five players read the same defense, and reacted together."],
# 11 mistakes (45)
[D,"Common mistakes."],
[D,"Moving without purpose. The weak-side wing drifts into the lane, and brings his defender. Stay in your space: the kick-out is open."],
[D,"Cutting into an occupied space. Two players, one spot. One defender guards both. Cut to the empty space, and let teammates fill."],
[D,"Poor timing. The cut comes before the passer is ready, and the defender recovers. Cut when the passer can see you."],
[D,"Forcing the first shot. The drive meets two defenders. Kick it out, and the shot gets better."],
[D,"Ignoring defensive reactions. The wing is denied, but keeps asking for the ball. The pass is stolen. Read it, and cut backdoor."],
# 12 key takeaways (51)
[S,"Space the floor. Pass and cut. Fill the empty spot. Read the denial. React to every drive. Make the extra pass."],
[S,"Read the defense, and let it decide for you."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-017','title':'The Read and React Offense','note':'E2A Learn 017. ONE continuous Nathaniel take (eleven_v4, no voice settings). Chapter titles are on the cards, not spoken. The edit generator finds each line by its index.','lines':L},open('script.json','w'),indent=1)
print(len(L), sum(len(x[1].split()) for x in L))
