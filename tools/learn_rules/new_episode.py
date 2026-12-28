#!/usr/bin/env python3
"""Start a new E2A Learn video the MASTER PROMPT v2 way (28 Dec 2026).

    python3 tools/learn_rules/new_episode.py E2AL-061 "Title of the lesson"

Creates template/learn/episodes/<ID>/ with:
  PLAN.md             PHASE 1-2 of the mandatory pipeline (§23): the tactical questions of §02 to answer BEFORE any play
                      is written, the chapter list with its spoken introduction (§18), and the phase checklist
  rules_context.json  scene classes + documented exceptions (§22), empty: every rule applies until a scene says why not
Never overwrites a file that exists. Prints the commands of PHASE 5 (gate) and PHASE 6 (manual checklist).
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.dirname(HERE))
from learn_rules.rules import MANUAL_CHECKLIST  # noqa: E402

CHAPTERS = ['Introduction', 'Individual responsibilities', 'Rotations / Reads', 'Scenarios', 'Common mistakes',
            'Solutions', 'Complete possessions', 'Key principles', 'Summary']


def plan_md(ep_id, title):
    L = ['# %s: %s' % (ep_id, title), '',
         'Rules: `template/learn/MASTER_PROMPT.md` (E2A Learn MASTER PROMPT v2). Fill PHASE 1 before writing any play.', '',
         '## PHASE 1: tactical planning (§02, answer every line)', '',
         '- Pedagogical goal:', '- Offensive system:', '- Defensive system:',
         '- Responsibility of each player (O1-O5, X1-X5, for THIS system, §10: never copy D1-D5 from another defence):',
         '- Advantage we want to create:', '- Defender who must decide:', '- Expected defensive reaction:',
         '- Read of the attacker:', '- Why the pass / shot / drive exists:', '- How the action ends:',
         '- Scenes that show a mistake on purpose (which ONE rule they break, which player, when):', '',
         '## PHASE 2: script (§17, §18)', '',
         '| # | Chapter title (card) | Spoken introduction (must say the title) | Hold before the first action (0.8-1.2 s) |',
         '|---|---|---|---|']
    L += ['| %d | %s | | |' % (i + 1, c) for i, c in enumerate(CHAPTERS)]
    L += ['', '- Solutions are shown executed in video (never text / arrow / still only). No "FIXED" stamp: "The correction", '
          '"The right rotation", "Here\'s the adjustment", "What should happen"...',
          '- Outro: the approved E2AL-001 closing (`template/public/learn/outro/e2a-learn-outro-ref.wav`, tool '
          '`learn/tools/outro_standard.py`), voice never before the logo. Never regenerate it.', '',
          '## PHASE 3-4: animation, audio, graphics', '',
          '- [ ] plays from the kit; `play.ball_rules()`; `python3 tools/hand_rule.py apply` on every play (dribbling hand, §04)',
          '- [ ] indicators follow players (ov3 marker/ring/pin with `player`), never fixed coordinates for a moving player (§16)',
          '- [ ] one narrator take (Nathaniel); a change of meaning -> fix the line, never keep a wrong sentence (§17)', '',
          '## PHASE 5: automatic QA (§21, blocking)', '',
          '```bash',
          'python3 tools/learn_rules/gate.py episode template/learn/episodes/%s --audio --loudness' % ep_id,
          '```', '- [ ] verdict AUTO-PASS (0 open CRITICAL/MAJOR); every exception in rules_context.json has its reason', '',
          '## PHASE 6: visual and tactical review (mandatory, not automatable)', '']
    L += ['- [ ] §%s %s' % (s, c) for s, c in MANUAL_CHECKLIST]
    L += ['', '## PHASE 7: final render', '', '- [ ] master decoded end to end, duration, start, outro, loudness -14 LUFS / -1 dBTP, '
          'gate re-run on the final props, last 10 s STT', '- [ ] status: CANDIDATE until the owner approves (never "MASTER APPROVED" by Claude)', '']
    return '\n'.join(L)


def main():
    if len(sys.argv) < 2 or sys.argv[1].startswith('-'):
        print(__doc__)
        return 0 if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help') else 1
    ep_id = sys.argv[1]
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*', ep_id):
        print('invalid episode id: ' + ep_id)
        return 1
    title = sys.argv[2] if len(sys.argv) > 2 else ep_id
    d = os.path.join(REPO, 'template', 'learn', 'episodes', ep_id)
    os.makedirs(d, exist_ok=True)
    made = []
    files = {
        'PLAN.md': plan_md(ep_id, title),
        'rules_context.json': json.dumps({'episode': ep_id, 'master_prompt': 'v2.0', 'flags': {'corners': 'required'},
                                          'scenes': {}}, indent=1) + '\n',
    }
    for name, text in files.items():
        p = os.path.join(d, name)
        if os.path.exists(p):
            print('kept (exists): %s' % p)
            continue
        with open(p, 'w') as f:
            f.write(text)
        made.append(p)
    for p in made:
        print('created: %s' % p)
    print('\nnext: fill PLAN.md PHASE 1, then plays -> gate:\n  python3 tools/learn_rules/gate.py episode %s --audio' % os.path.relpath(d, REPO))
    return 0


if __name__ == '__main__':
    sys.exit(main())
