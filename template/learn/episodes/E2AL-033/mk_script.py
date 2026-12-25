import json
# E2AL-033 How to Attack a Box-and-One Defense (offense view of E2AL-032). Chapter titles are NOT spoken: the chapter cards carry them.
# Coach frame shared with E2AL-032: target scorer O2, chaser X1; box X2 top-left, X3 top-right, X4 low-left, X5 low-right.
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; E='tag:clear, emphatic'; D='tag:clear, decisive'
L=[
# intro (0)
['tag:calm, confident, clear coaching tone',"One defender follows your best scorer everywhere. The other four play zone."],
[C,"That is the box-and-one: built to take one player away, and make the other four beat it."],
[S,"So don't force the ball to your star. Make the defense pay for every player it ignores."],
# 1 recognizing (3)
[C,"First, recognize it. Watch your scorer's defender."],
[C,"Send him through the lane. If only his man follows him all the way, it is a box-and-one."],
[C,"Four defenders hold a box. One chaser denies every catch."],
[S,"Don't force every possession through him. It has become four against four, inside a zone."],
# 2 attacking the four-player zone (7)
[C,"A box has gaps. Your job is to stand in them."],
[C,"One player in the high post, in the middle of the box."],
[C,"One in the short corner, behind the low defender."],
[C,"One in the corner, where the box cannot reach."],
[C,"One high, one low: never two players in the same gap."],
[C,"Then reverse the ball. Every pass moves the box, and the gaps grow."],
[S,"Until the scorer or his chaser gets involved, this is four on four against a zone. Play it like one."],
# 3 decoy (14)
[C,"Your scorer does not need the ball to hurt the defense."],
[C,"He relocates weak side, and his chaser has to go."],
[C,"He runs the baseline, corner to corner. The chaser follows, through the low defenders' space."],
[C,"Now the ball side has more room."],
[E,"Purposeful movement beats demanding the ball. Every cut drags a defender away from the action."],
# 4 screener (19)
[C,"Now use your scorer as a screener."],
[C,"A legal screen: feet wide, arms in, still before contact."],
[C,"Read the defense. If the chaser helps on the cutter, the scorer pops open."],
[C,"If he stays attached, the zone defender takes the cutter alone, and a gap opens."],
[C,"If they exchange, the scorer slips to the rim before it is complete."],
# 5 high post and high-low (24)
[C,"The high post is the softest spot in the box."],
[C,"Catch at the free-throw line and face up. Both top defenders pinch in."],
[C,"If nobody steps up, it is an open shot."],
[C,"If a low defender steps up, hit the short corner behind him."],
[C,"If the other low defender slides over, throw the high-low to the rim."],
[C,"And if the top defender sinks, kick it out to the weak-side shooter."],
# 6 overloads (30)
[C,"Overload one side: wing, corner and short corner, with the scorer pulling his chaser along."],
[C,"One low defender cannot guard the corner and the short corner. Someone has to choose."],
[C,"The chaser is busy with the scorer, so the gap opens for a teammate."],
[S,"If the box shifts and takes it away, don't force it. Reverse the ball."],
# 7 freeing the scorer (34)
[C,"Sometimes your scorer needs a touch. Earn it, don't force it."],
[C,"A stagger: the chaser fights over both screens, the top defender bumps and recovers."],
[C,"A backdoor cut, when the chaser overplays the denial."],
[C,"Screen the chaser himself, and make the zone decide who takes the scorer."],
[C,"Or relocate after help, into the space behind a collapsing box."],
[S,"None of this is automatic. The chaser fights, the zone helps. Read it."],
# 8 secondary creators (40)
[C,"It is designed to stop one player. So the other four must create."],
[C,"A guard drives the gap between the top defenders, draws two, and kicks to the corner."],
[C,"The big catches at the elbow, and hits a cutter on the baseline."],
[E,"When three players can create, a defense built for one stops working."],
# 9 common mistakes (44)
[D,"Forcing passes to the scorer. The chaser jumps the lane. Turnover."],
[C,"The right way: move the ball, and let the scorer move without it."],
[D,"Four players standing and watching."],
[C,"The right way: cut, screen, and fill the gaps."],
[D,"Nobody in the high post. The box stays compact."],
[C,"The right way: put a passer at the free-throw line."],
[D,"Too much dribbling. The zone has time to recover."],
[C,"The right way: catch, look, pass. Dribble only with a purpose."],
[D,"Three players inside. No room to finish."],
[C,"The right way: one high, one low, everyone else spaced."],
[D,"A rushed, contested shot after one pass."],
[C,"The right way: reverse the ball, and take the open shot."],
# 10 complete game situations (56)
[C,"Three complete possessions."],
[C,"Possession one: the decoy."],
[C,"The scorer clears, the chaser follows. High-post catch, the low defender steps up, the short corner finishes."],
[C,"Possession two: the scorer screens."],
[C,"He screens the top defender. The chaser stays attached, the bump is late: catch and shoot."],
[C,"Possession three: patience."],
[C,"Reversal, drive, kick. The box shifts every time, until the chaser is caught on a screen, and the scorer is open."],
# summary (63)
[S,"Recognize it. Attack the four-man zone. Use your scorer to move and to screen. Own the high post. And let everyone create."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-033','title':'How to Attack a Box-and-One Defense','note':'E2A Learn 033. ONE continuous Nathaniel take (eleven_v4, no voice settings). Chapter titles are on the cards, not spoken. The edit generator finds each line by its index.','lines':L},open('script.json','w'),indent=1)
print(len(L), sum(len(x[1].split()) for x in L))
