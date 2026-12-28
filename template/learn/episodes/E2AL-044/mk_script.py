import json
# E2AL-044 Defending the Spain Pick and Roll. Chapter titles are NOT spoken: the chapter cards carry them.
C='tag:calm coaching'; S='tag:slower teaching'; D='tag:decisive'
L=[
# 0 introduction (0)
['tag:calm, confident, clear coaching tone',"A ball screen at the top. A back screen behind it. Three threats at once."],
[C,"The Spain pick and roll, from the defense's side: recognize, talk, choose."],
# 1 understanding the defensive problem (2)
[C,"First, at game speed."],
[C,"Threat one: the ball handler, coming off the screen."],
[C,"Threat two: the rolling big, diving to the rim."],
[C,"Threat three: the back screener. He screens the big's defender, then pops behind the arc."],
[S,"The back screen hits the defender who must stop the roll. His teammate must choose: the roller, or the shooter."],
[D,"One defender cannot guard two actions. The answer must be collective."],
# 2 early recognition and communication (8)
[C,"Recognize it early: a big walks up to screen, a player waits on the weak-side block."],
[C,"When he lifts toward the lane, the back screen is coming."],
[C,"Three defenders talk. The ball defender calls the screen, the big's defender calls the coverage."],
[C,"The back screener's defender calls the back screen, loud and early."],
[C,"The low man listens too: he may protect the rim."],
# 3 drop (13)
[C,"Option one: drop, with clear rules."],
[C,"The big's defender drops early, below the back screen, so it hits nothing."],
[C,"The ball defender fights over the top and pressures from behind."],
[C,"The back screener's defender stays attached, ready for the closeout."],
[C,"The roll is covered. The pop is covered."],
[D,"The limitation: the pull-up jumper."],
# 4 switching the back screen (19)
[C,"Option two: switch the back screen."],
[C,"The back screener's defender takes the roller. The big steps out to the shooter."],
[C,"Called early, the new defender gets between the roller and the rim."],
[C,"The big recovers with high hands. No open three."],
[D,"The price: a smaller defender on the roller. Help must come early."],
# 5 switching the entire action (24)
[C,"Option three: switch the entire action."],
[C,"Switch the ball screen, then the back screen. Three defenders, three new assignments."],
[C,"Every switch is called. Stay in front of your new man."],
[S,"It needs similar sizes, quick feet and constant talk."],
[D,"The risk: mismatches everywhere, and one missed call means an open player."],
# 6 aggressive ball pressure (29)
[C,"Option four: pressure the ball. Hedge or blitz the screen."],
[C,"Two defenders trap the ball. The back screen hits nobody."],
[C,"Behind the trap, four defend three. The back screener's defender sinks to the short roll."],
[C,"The pass out goes over the top, and the defense recovers."],
[D,"But a quick pass to the short roll beats it. The low man steps up, and the corner opens."],
# 7 low-man responsibilities (34)
[C,"When the first defenders are occupied, the low man protects the basket."],
[C,"He leaves the corner as the roller turns, not after the catch."],
[C,"He meets the roller early, outside the restricted area."],
[C,"Then he recovers to his shooter with a controlled closeout."],
[C,"X-out: the high helper takes the corner, the low man the next pass."],
# 8 defending secondary actions (39)
[C,"A good offense adjusts."],
[C,"The slip: the screener leaves early. The big's defender, already low, stays with him."],
[C,"A late back screen: talk and step around it. No contact, no advantage."],
[C,"The short roll: meet him at the free-throw line, before he turns."],
[C,"A mismatch post-up: front it, help from the top."],
[C,"The extra pass: sprint, and close out under control."],
# 9 common mistakes (45)
[D,"No communication. The back screen surprises the big's defender."],
[C,"The right way: call it early, and the drop is already low."],
[D,"Two defenders on the roller. The shooter is left alone."],
[C,"The right way: one takes the roll, one stays with the pop."],
[D,"After the hedge, nobody tags the roller."],
[C,"The right way: tag until the big recovers."],
[D,"Forgetting the shooter. The corner defender helps too far."],
[C,"The right way: one step to help, then back to the corner."],
[D,"A wrong switch. Both defenders jump to the shooter."],
[C,"The right way: the call decides. One goes out, one stays in."],
[D,"Late weak-side help. The roller is already at the rim."],
[C,"The right way: the low man leaves early."],
[D,"An uncontrolled closeout. One fake, and he drives past."],
[C,"The right way: short steps, high hands, stay in front."],
# 10 choosing a defensive strategy (59)
[C,"So, which coverage?"],
[C,"Drop, with a rim protector, against a weak pull-up shooter."],
[C,"Switch the back screen when sizes are similar."],
[C,"Switch everything, with versatile defenders who talk."],
[C,"Hedge or blitz a dangerous ball handler, if your rotations are sharp."],
[S,"Weigh the shooters, the roller, the spacing and your communication. No coverage is always right."],
# 11 complete game situations (65)
[C,"Four possessions, at game speed."],
[C,"One: drop. Roll and pop covered, a contested pull-up."],
[C,"Two: switch everything. Every call made, no advantage."],
[C,"Three: blitz. A quick short roll, and the corner three is open."],
[C,"Four: back-screen switch. The roller seals the smaller defender, help is late."],
# summary (70)
[S,"Recognize it early. Talk. Choose a coverage that all five know. Protect the rim, recover to shooters, defend it together."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-044','title':'Defending the Spain Pick and Roll','note':'E2A Learn 044. ONE continuous Nathaniel take (eleven_v4, no voice settings). Chapter titles are on the cards, not spoken. The edit generator finds each line by its index.','lines':L},open('script.json','w'),indent=1)
# ElevenLabs prompt: tag only when it changes
out, last = [], None
for tag, text in L:
    t = tag[4:]
    out.append((f'[{t}] ' if t != last else '') + text); last = t
prompt = '\n\n'.join(out)
json.dump({'model_id': 'eleven_v4', 'voice_id': '9rR45HW0vcBmpCbkc4m9', 'generations_count': 1, 'prompt': prompt,
           '_note': 'leave voice_settings unset (the approved V3 take used the connector defaults); never re-run a call to retry'}, open('params.json', 'w'), indent=1)
print(len(L), sum(len(x[1].split()) for x in L), len(prompt))
