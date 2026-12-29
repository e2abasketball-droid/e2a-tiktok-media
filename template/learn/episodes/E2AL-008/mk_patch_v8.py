#!/usr/bin/env python3
"""E2AL-008 V8 (owner review 29 Dec 2026): the NEW narration lines -> patch_v8.json (ONE Nathaniel take, eleven_v4, no voice
settings; never regenerate). Everything else is reused from the earlier takes; the order of the lesson is in _voice_v8.py (SEQ)."""
import json, os
T = 'tag:calm, clear coaching tone'
L = [
 # 0-4  ch3 the overload: ball on the strong wing, the high post at the elbow, the three passes from the corner, cut, skip-wait
 (T, "So overload one side. The ball is on the strong-side wing. One player in the low post, one in the strong-side corner, and the high post steps out to the elbow on that same side. The last player stays on the weak-side wing."),
 (T, "Now pass to the corner. The corner has three passes: inside low to the post, inside high to the elbow, and back out to the wing."),
 (T, "The two low defenders have to guard the corner, the low post and the elbow, all on one side. Too many threats for the space they can control."),
 (T, "When one inside player catches, the other one cuts right away."),
 (T, "If the ball is skipped to the weak-side wing, nobody moves yet. Wait until he attacks the closeout. Then rebuild on the new side: the low post crosses the lane, the high post moves to the new elbow, and the corner runs the baseline to the new corner."),
 # 5-6  ch4 high-low: the wing drifts into the open corner, or drives a fast closeout
 (T, "When the high post catches, the wing on the side of the open corner drifts down into it. Skip it to the corner. Catch and shoot."),
 (T, "If the closeout comes fast, shot fake, and drive right past it."),
 # 7-8  chapter titles in the new order
 (T, "Chapter four. The high-low game."),
 (T, "Chapter five. Attacking through the corners."),
 # 9  ch8: after the reversal the short corner rises
 (T, "After the reversal, he drives. The short corner does not stand still: he rises into the open space in the middle of the paint. The low defender has to step up to him, the help never arrives, and the corner is open. Catch and shoot."),
 # 10-12  ch10: possession two advantage, possession three at game speed, then the replay
 (T, "That is the advantage. The wing on the side of the open corner drifts into it. The high post skips it to the corner, the closeout is late, and he scores."),
 (T, "Possession three. Game speed first."),
 (T, "Now the replay. The corners stay filled. The ball reverses, the low post crosses and screens the bottom defender, and the corner runs the baseline into the new corner."),
]
d = {'id': 'E2AL-008-V8-patch', 'flow': 'lines',
     'note': 'E2AL-008 V8 voice patch (owner review 29 Dec 2026). ONE Nathaniel take, never regenerate. Line ids in the fitted words: 90 + index.',
     'lines': [list(x) for x in L]}
D = os.path.dirname(os.path.abspath(__file__))
json.dump(d, open(os.path.join(D, 'patch_v8.json'), 'w'), indent=1)
prompt = '[calm, clear coaching tone] ' + '\n\n'.join(t for _, t in L)
json.dump({'model_id': 'eleven_v4', 'voice_id': '9rR45HW0vcBmpCbkc4m9', 'generations_count': 1, 'prompt': prompt}, open('/tmp/v8/params.json', 'w'), indent=1)
print(len(L), 'lines', sum(len(t.split()) for _, t in L), 'words', len(prompt), 'chars')
