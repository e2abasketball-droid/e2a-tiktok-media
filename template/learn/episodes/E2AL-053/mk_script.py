import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../tools'))
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; D='tag:clear, decisive'; R='tag:rising energy'
# E2AL-053 The 2-3 Matchup Zone Defense: the advanced, practical continuation of E2AL-024 (same E2A 2-3 matchup family,
# learn/lib/matchup.py), written as ONE explicit rulebook (RULES.md). 10 chapters, no spoken chapter titles (silent
# chapter cards in the pauses). The edit generator finds each line by its index.
L=[
[C,"You know what a matchup zone is. Now, we make one work. Every assignment, every exchange, every screen."],
# ch1 structure (1-4)
[C,"Lesson twenty-four built the idea. This is the playbook: one two-three matchup, with exact rules."],
[C,"We start in a two-three. Two guards up top, three on the back line."],
[C,"A traditional two-three guards space. The shape slides with the ball."],
[C,"The matchup copies the offense. Every defender takes a man in his area."],
# ch2 rules (5-11)
[C,"Matchup rules vary between coaches. These are the E2A rules: one good answer, not the only one."],
[C,"Rule one: match the top. Against two guards, X1 and X2 take one each. Against one guard, X1 takes the point, X2 the right wing, and X3 steps up."],
[C,"Rule two: the back line matches inside out. The nearest defender takes the post, the others take the corners."],
[C,"Rule three: pressure the ball. One pass away, on the line. Two passes away, in the paint."],
[C,"Rule four: follow cutters to the lane line, then hand them off. Rule five: switch off-ball screens by area. Fight over ball screens."],
[C,"Rule six: someone always owns the rim, and the high post."],
[C,"Rule seven: talk. Every match, exchange and screen is called."],
# ch3 alignments (12-16)
[C,"Five-out. No post. The top three match the perimeter. X4 and X5 take the corners."],
[C,"The weak-side corner defender sinks to the rim, ready for the skip."],
[C,"Four-out, one-in. X1 and X2 take the guards, X4 the post, X3 and X5 the wings."],
[C,"Three-out, two-in. X1, X2 and X3 match the perimeter. X4 and X5 take one post each."],
[C,"Different sets, one balance: five matched, the rim protected, the weak side in the paint."],
# ch4 cutters (17-21)
[C,"A perimeter cut. The wing passes and cuts. X3 follows him to the lane line."],
[S,"Yours! Got him! The back line takes him, and X3 picks up the player who fills his area."],
[C,"A baseline cut. The back line owns the baseline: X4 follows him across, and hands him to X5."],
[C,"A high-post flash is different. No hand-off at the high post: his defender goes with him, ball side."],
[C,"Follow while he stays in your area, or cuts toward the ball. Hand him off when he enters a teammate's area, after the call."],
# ch5 screens (22-26)
[C,"Ball screens. The guard fights over the top. The screener's defender shows, then recovers."],
[C,"A pin-down. The cutter comes up into the wing's area, so the wing defender takes him. The corner defender stays with the screener."],
[C,"A baseline screen. X5 calls the switch early and picks up the runner. X4 stays home, on the screener."],
[S,"Same read every time: the screener's defender takes the cutter, the screened defender takes the screener. Nobody chases."],
[C,"And the call comes before the screen arrives."],
# ch6 high post / interior (27-30)
[C,"The high post catches. His defender is tight, between ball and rim."],
[C,"The guards drop into the lanes. The back line pinches."],
[C,"High-low. The low post seals. His defender fights to the high side, and the weak side sinks behind him, against the lob."],
[C,"Five jobs: the ball, the high post, the high-low, the rim, and the skip."],
# ch7 recovery (31-34)
[R,"Penetration. The nearest back-line defender steps up and stops the ball."],
[C,"Everyone rotates one spot. On the kick-out, we recover and match again."],
[C,"After a lot of cutting, it looks like man-to-man."],
[S,"But the zone never leaves. Areas are filled, the weak side sinks, the rim is protected. In doubt? Find the man in your area, and call him."],
# ch8 counters (35-39)
[C,"Overload. Four on one side. The top slides over, and one defender holds the weak side, in the paint."],
[C,"The skip pass. The weak-side defender closes out short, and everyone moves on the air."],
[C,"Quick cuts. The passer's defender jumps to the ball, so the cut goes behind him."],
[C,"Consecutive screens. Each one gets its own call, and its own switch."],
[D,"Miss one call, and the shooter is open."],
# ch9 mistakes (40-46)
[D,"Unclear assignments. Two on one man, and nobody on the shooter."],
[D,"Two defenders follow one cutter. The filler is open."],
[D,"Abandoning the interior. Nobody behind the post, and the lob is easy."],
[D,"No call on the screen. The shooter comes off free."],
[D,"Excessive chasing. He follows all the way, and his area is empty."],
[D,"No recovery. After the drive, the balance is gone, and the skip is open."],
[D,"Wrong rebounding assignments. Two box out the same player, and his teammate rebounds."],
# ch10 game situations + comparison (47-53)
[C,"Possession one: continuous cutting."],
[S,"In the replay: every cutter followed, called, and handed off. The rim is never empty."],
[C,"Possession two: a pin-down, switched by area, then a ball screen, over the top, show and recover."],
[C,"Possession three: stop the drive, rotate, recover, and match again on the reversal."],
[S,"The traditional two-three guards space, and slides. The matchup guards a man in each area, copies the set, and hands off cutters with a call."],
[C,"One system among many. Choose your rules. Make every defender say them."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-053','title':'The 2-3 Matchup Zone Defense','note':'E2A Learn 053. ONE continuous Nathaniel take (eleven_v4, no voice settings). The edit generator finds each line by its index.','lines':L},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'script.json'),'w'),indent=1)
import narrator
p=narrator.build_prompt(L)
print(len(L), 'lines', sum(len(x[1].split()) for x in L), 'words', len(p), 'prompt chars')
# ---------------------------------------------------------------- V3 (owner review 20 Dec 2026)
# The original lines come from the ONE 10 Dec take (never regenerated; V2 drop of "Lesson twenty-four built the idea." kept).
# V3 replaces 4 lines (24 baseline screen read early, 29 high-low, 42 mistake #3, 48 replay) and inserts the spoken fix of
# each of the 7 mistakes (line ids 54-60, after lines 40-46) from ONE new Nathaniel take (patch_v3.json, 561 cr, flow
# 6IJzLOR2iohhOHNQaBCR node eQsK3OZrbQO0TTehEEnT gen mYTOGHLnyuHaJDPOxAkX). Line ids of the original lines are unchanged
# (the edit generator keeps its indices); 'order' is the timeline order, 'src' says which take each id comes from.
P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'patch_v3.json')))
L3 = [list(l) for l in L]
L3[1][1] = "This is the playbook: one two-three matchup, with exact rules."      # V2 drop
SRC = {k: ['orig', k] for k in range(len(L))}
for j, (kind, k) in enumerate(P['map']):
    if kind == 'replaces':
        L3[k] = list(P['lines'][j]); SRC[k] = ['v3', j]
    else:
        L3.append(list(P['lines'][j])); SRC[54 + (k - 40)] = ['v3', j]
ORDER = []
for k in range(len(L)):
    ORDER.append(k)
    if 40 <= k <= 46:
        ORDER.append(54 + (k - 40))
assert len(L3) == 61 and len(ORDER) == 61
json.dump({'id': 'E2AL-053', 'title': 'The 2-3 Matchup Zone Defense', 'note': 'E2A Learn 053 V3. Line ids: 0-53 original order (4 replaced), 54-60 the spoken fixes of mistakes 1-7. Timeline = order.',
           'lines': L3, 'order': ORDER, 'src': [SRC[k] for k in range(len(L3))], 'lines_v1': L},
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'script.json'), 'w'), indent=1)
print('V3', len(L3), 'lines', sum(len(L3[k][1].split()) for k in ORDER), 'words')
