"""Scene context and documented exceptions (MASTER PROMPT v2 §22).

File: template/learn/episodes/<ID>/rules_context.json (created by tools/learn_rules/new_episode.py).

{
  "episode": "E2AL-061",
  "flags": {"corners": "required"},                      # system defaults for every play of the episode
  "scenes": {                                            # key = play key (props episode.plays) or play id or shot id
    "mistake-static": {
      "class": "intentional_mistake",
      "flags": {"corners": "empty"},                     # e.g. empty-corner pick and roll
      "allow": [{"rule": "FROZEN", "player": "O3", "t0": 1.0, "t1": 3.4,
                 "why": "the mistake taught: O3 stays in the corner and the help is free"}]
    }
  }
}

An exception only removes the named rule for the named player and/or time window, with a written reason.
It never disables a rule globally, never changes a threshold (the gate refuses vague exceptions: CONTEXT_INVALID).
"""
from .rules import RULES, Finding

CLASSES = ('correct', 'intentional_mistake', 'corrected', 'alternative', 'optional', 'possession', 'slowmo',
           'freeze', 'intro', 'summary')
NEEDS_PLAYER = {'FROZEN', 'DEF_NO_REACT', 'DRIBBLE_HAND', 'DEAD_BALL_TRAVEL', 'PAUSE_BEFORE_FINISH', 'DEF_EMPTY_SPACE',
                'SPEED', 'ACCEL', 'COLLISION', 'PASS_THROUGH', 'SCREEN_NO_EFFECT', 'NO_LOW_MAN', 'TELEPORT'}


class Context:
    def __init__(self, data=None):
        self.d = data or {}
        self.flags = dict(self.d.get('flags') or {})
        self.scenes = self.d.get('scenes') or {}
        self.problems = []
        for key, sc in self.scenes.items():
            cl = sc.get('class', 'correct')
            if cl not in CLASSES:
                self.problems.append(Finding('CONTEXT_INVALID', key, None, None, None, 'unknown class "%s" (use one of %s)' % (cl, ', '.join(CLASSES))))
            for a in sc.get('allow') or []:
                bad = self._bad_allow(a)
                if bad:
                    self.problems.append(Finding('CONTEXT_INVALID', key, a.get('player'), a.get('t0'), a.get('t1'), bad))

    @staticmethod
    def _bad_allow(a):
        r = a.get('rule')
        if r not in RULES or r == 'CONTEXT_INVALID':
            return 'unknown rule "%s"' % r
        if len((a.get('why') or '').strip()) < 12:
            return 'exception %s without a real reason (why)' % r
        if r in NEEDS_PLAYER and not a.get('player'):
            return 'exception %s must name the player it applies to' % r
        if not a.get('player') and not ('t0' in a and 't1' in a):
            return 'exception %s must name a player or a time window' % r
        if 't0' in a and 't1' in a and a['t1'] < a['t0']:
            return 'exception %s: t1 before t0' % r
        return None

    def scene(self, *keys):
        for k in keys:
            if k and k in self.scenes:
                return self.scenes[k]
        return {}

    def flags_for(self, *keys):
        f = dict(self.flags)
        f.update(self.scene(*keys).get('flags') or {})
        return f

    def apply(self, findings, *keys):
        """mark the findings covered by a valid exception of the scene; returns findings (same objects)"""
        sc = self.scene(*keys)
        allows = [a for a in sc.get('allow') or [] if not self._bad_allow(a)]
        for f in findings:
            for a in allows:
                if a['rule'] != f.rule:
                    continue
                if a.get('player') and a['player'] != f.player and a['player'] not in str(f.player or '').split('-'):
                    continue
                if 't0' in a and 't1' in a and f.t0 is not None:
                    if f.t0 < a['t0'] - 0.25 or (f.t1 if f.t1 is not None else f.t0) > a['t1'] + 0.25:
                        continue
                f.allowed = True
                f.why_allowed = '%s (%s)' % (a['why'], sc.get('class', 'correct'))
                break
        return findings
