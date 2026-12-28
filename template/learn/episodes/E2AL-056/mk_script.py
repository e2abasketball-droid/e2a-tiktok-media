import json
# E2AL-056 Defending the Dribble Handoff (defensive counterpart of E2AL-047). Chapter titles are NOT spoken: the cards carry them.
C='tag:calm coaching'; S='tag:slower teaching'; D='tag:decisive'
L=[
# 0 introduction (0)
['tag:calm, confident, clear coaching tone',"A big hands the ball to a guard on the move, and becomes a screen. Two threats in one second."],
[C,"The dribble handoff, from the defense's side: recognize, talk, choose."],
# 1 understanding the defensive problem (2)
[C,"First, at game speed."],
[C,"The receiver's defender must get past the giver's body."],
[C,"The giver's defender must stop the ball, without giving up the roll."],
[C,"The other three protect the lane, and stay connected."],
[S,"Like a pick and roll, but faster. The ball changes hands, and the screen is already there."],
# 2 early recognition (7)
[C,"A big dribbling at a wing, not at the rim, means a handoff is coming."],
[C,"The receiver sells down, plants, and comes up toward the ball."],
[C,"Talk before the exchange. The receiver's defender calls it: handoff!"],
[C,"The giver's defender calls the coverage: over, under, switch, or show."],
[C,"All five hear it before the ball changes hands."],
# 3 chasing over (12)
[C,"Coverage one: chase over the top."],
[C,"The receiver's defender stays high and squeezes between the giver and the receiver."],
[C,"He shrinks his body and stays attached, without holding."],
[C,"The giver's defender steps up into the driving lane, then back to the giver."],
[C,"One second of containment, and the chaser is back in front."],
# 4 going under (17)
[C,"Coverage two: go under."],
[C,"The receiver's defender steps below the giver, and meets the receiver on the other side."],
[C,"The giver's defender opens a path for him."],
[C,"It takes away the drive. Fine against a weak shooter."],
[D,"But against a dangerous shooter, going under gives up an open three."],
# 5 switching (22)
[C,"Coverage three: switch the handoff."],
[C,"The call comes early. The two defenders exchange assignments."],
[C,"The new ball defender jumps out and contains the first step."],
[C,"His teammate stays between the giver and the rim."],
[D,"The risk: a mismatch. A small defender on the big fronts the post, and the weak side helps."],
# 6 show or hedge (27)
[C,"Coverage four: show or hedge."],
[C,"The giver's defender jumps out hard in the receiver's path, and pushes him wide."],
[C,"The receiver's defender fights over the top and gets back in front."],
[C,"Then the hedge recovers to the giver, fast."],
[C,"Behind it, the low man tags the roller until everyone is home."],
# 7 denying (32)
[C,"Coverage five: deny the handoff."],
[C,"The receiver's defender jumps the route, between the receiver and the ball. No exchange."],
[D,"The risk is the backdoor cut."],
[C,"So the low man waits in the lane, ready to step in front of the cutter."],
[C,"And the giver's defender pressures the ball, so the pass is hard to make."],
# 8 the fake handoff (37)
[C,"Good offenses punish defenders who guess."],
[C,"The defender jumps the exchange, and the giver keeps the ball."],
[C,"The right way: the receiver's defender stays one step off until the ball changes hands."],
[C,"The giver's defender stays between the giver and the rim, ready for the drive."],
[S,"Read the hands. React when the ball moves, not before."],
# 9 consecutive actions (42)
[C,"Offenses also chain actions."],
[C,"Handoff into pick and roll: call it again, and use the coverage again."],
[C,"A re-screen: the chaser stays high, the big's defender stays level."],
[C,"A backdoor after the handoff: keep vision, and the helper steps in."],
[C,"A second handoff on the other side: talk, one action at a time."],
# 10 choosing the coverage (47)
[C,"So, which coverage?"],
[C,"Chase over against a great shooter."],
[C,"Go under against a non-shooter, and protect the lane."],
[C,"Switch with similar sizes and versatile defenders."],
[C,"Show or hedge against a dangerous driver, with sharp rotations behind it."],
[C,"Deny near the arc, with early help, to take the action away."],
[S,"Weigh the shooters, your defenders and the spot. No coverage is always right."],
# 11 common mistakes (54)
[D,"Switching without a call. Both defenders go to the ball."],
[C,"The right way: call it early. One out, one in."],
[D,"Reacting before the transfer. The defender jumps, and the giver keeps it."],
[C,"The right way: wait for the ball to change hands."],
[D,"Direct penetration. The receiver turns the corner into the lane."],
[C,"The right way: the giver's defender steps up and contains."],
[D,"Ignoring the fake. Everyone flies to the receiver."],
[C,"The right way: one defender always guards the ball."],
[D,"Losing the weak side. The helper watches the ball, and his man cuts behind."],
[C,"The right way: see your man and the ball."],
[D,"Illegal contact. The chaser grabs the receiver."],
[C,"The right way: move your feet. Hands off."],
[D,"No recovery after the hedge. The roller is free at the rim."],
[C,"The right way: hedge, then sprint back to your man."],
# 12 complete game situations (68)
[C,"Four possessions, at game speed, then the replay."],
[C,"One: chase over. The drive is contained, and the pull-up is contested."],
[C,"Two: switch. Every call made, and a tough jumper."],
[C,"Three: hedge. The giver slips behind it, and the low man is late."],
[C,"Four: deny. The backdoor comes, and the low man steps in front of the cutter."],
# summary (73)
[S,"Recognize it early. Talk before the exchange. React to the ball, not the fake. Defend it together."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-056','title':'Defending the Dribble Handoff','note':'E2A Learn 056. ONE continuous Nathaniel take (eleven_v4, no voice settings). Chapter titles are on the cards, not spoken. The edit generator finds each line by its index.','lines':L},open('script.json','w'),indent=1)
out, last = [], None
for tag, text in L:
    t = tag[4:]
    out.append((f'[{t}] ' if t != last else '') + text); last = t
prompt = '\n\n'.join(out)
json.dump({'model_id': 'eleven_v4', 'voice_id': '9rR45HW0vcBmpCbkc4m9', 'generations_count': 1, 'prompt': prompt,
           '_note': 'leave voice_settings unset (the approved V3 take used the connector defaults); never re-run a call to retry'}, open('params.json', 'w'), indent=1)
print(len(L), sum(len(x[1].split()) for x in L), len(prompt))
