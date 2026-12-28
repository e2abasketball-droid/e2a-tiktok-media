#!/usr/bin/env python3
"""E2AL-008 V7 (owner brief 28 Dec 2026, deep tactical rebuild): the NEW narration lines -> patch_v7.json (ONE Nathaniel
take, eleven_v4, no voice settings; never regenerate). The lines that stay correct are reused from the 8 Dec take
(script.json) and the 20 Dec V4 patch (patch_v4.json); the order of the whole lesson is in _voice_v7.py (SEQ)."""
import json, os
T = 'tag:calm, clear coaching tone'
S = 'tag:slower, confident teaching'
L = [
 # 0  ch2: the two low defenders are the key
 (T, "The key is the two low defenders. They have to guard the corners, the low post and the rim, help on every drive, and stop every cut inside. Our job is to give them more than they can guard."),
 # 1-3  ch3: the overload
 (T, "So overload one side. One player in the high post. One in the low post on the strong side. One in the strong-side corner. One on the strong-side wing, and one on the weak-side wing."),
 (T, "Now the two low defenders face the corner, the low post and the high post, all on one side. Too many threats for the space they can control."),
 (T, "When the ball changes sides, rebuild it. The low post crosses the lane, the corner runs the baseline to the new corner, and the overload is back on the new strong side."),
 # 4-10  ch4: why the corners matter + example 1 + example 2
 (T, "The corner is where a three-two breaks. A pass to the corner pulls a low defender out of the paint. Now the other low defender has to guard the post and the rim alone."),
 (T, "Example one. The corner drives the baseline, and the post holds his spot, so the passing lane stays clear."),
 (T, "The drive forces the other low defender to help. Hit the post."),
 (T, "The post catches and pivots. The whole defense collapses into the paint, and the weak-side wing is alone. Pass to the weak side. Open three."),
 (T, "Example two. This time the wing defender runs down to the corner. The top line is stretched, and the high post is empty, so the post fills it."),
 (T, "The ball goes into the high post, and the low post seals his defender. Now the top defender has two threats: the high post, and the wing."),
 (T, "He sinks to protect the inside. Kick it back out. Open three."),
 # 11-14  ch5: the high-low game
 (T, "When one inside player catches, the other one reacts right away. Never stand still after a catch."),
 (T, "If the high post catches, he is a threat to shoot and a threat to pass inside. The low post seals, or cuts into an open lane to the rim. Here the low defender steps up, so the low post goes behind him."),
 (T, "If the low post catches, the high post cuts into the open space, away from his teammate's path, and the shooters hold their passing lanes."),
 (T, "And if there is no shot and no inside pass, skip it to the weak-side wing. The zone is still shifted. Attack before it recovers."),
 # 15  ch6: the screen on the bottom defender (patch_v4 lines 5 and 7-12 are reused around it)
 (T, "An inside player sets a legal screen on that low defender, and stands still, while a teammate runs the baseline into the corner. The ball gets there first."),
 # 16  ch7: the read after the flash (replaces line 26 of the 8 Dec take)
 (T, "Now read the low defenders. If one steps up, the other has to guard the short corner, so the short corner stays where he is, and the pass goes straight to the open corner. If the weak side sinks, find the shooter. If nobody comes, attack the space."),
 # 17-20  ch10: possessions two and three
 (T, "Possession two. The ball goes into the high post, and the low post cuts to the rim. Both low defenders and the weak-side wing close in to stop the inside pass."),
 (T, "That is the advantage. The high post skips it to the weak-side wing, the closeout is late, and he scores."),
 (T, "Possession three. The corners stay filled. The ball reverses, the low post crosses and screens the bottom defender, and the corner runs the baseline into the new corner."),
 (T, "The other inside player dives to hold the second low defender. Nobody can reach the corner. Catch, shoot, score."),
 # 21  summary
 (S, "Overload one side. Attack the corners. Occupy the high post and the low post, and connect them. Screen the bottom defender. Skip the ball when the zone collapses, and punish every rotation."),
]
d = {'id': 'E2AL-008-V7-patch', 'flow': 'lines',
     'note': 'E2AL-008 V7 voice patch (owner brief 28 Dec 2026). ONE Nathaniel take, never regenerate. Line ids in the fitted words: 57 + index.',
     'lines': [list(x) for x in L]}
json.dump(d, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'patch_v7.json'), 'w'), indent=1)
print(len(L), 'lines', sum(len(t.split()) for _, t in L), 'words', sum(len(t) for _, t in L), 'chars')
