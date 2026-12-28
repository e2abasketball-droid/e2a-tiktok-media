"""Catalogue of the E2A Learn automatic rules (MASTER PROMPT v2 §21) and the finding record.

Every rule has: id, MASTER PROMPT section, category (A ball, B movement, C tactics, D visual, E audio), severity
(CRITICAL / MAJOR / MINOR, §24) and kind:
  deterministic  the data proves the error (a pass that starts before the ball reaches the passer, a missing file)
  heuristic      a strong signal measured with thresholds; it can be wrong, a person confirms it (never a guarantee)
Rules that cannot be measured from the data are in MANUAL_CHECKLIST (mandatory visual review, §21 last paragraph).
"""

RULES = {
    # A. BALL
    'DRIBBLE_HAND':     ('04', 'A', 'MAJOR', 'heuristic', 'dribble hand disagrees with the E2A hand rule (drive side / away from the defender) for most of the hold'),
    'HAND_SNAP':        ('04', 'A', 'MAJOR', 'deterministic', 'the ball changes hands with no animated crossover (instant switch)'),
    'BALL_ORPHAN':      ('04', 'A', 'MAJOR', 'deterministic', 'nobody owns the ball outside a pass, dribble, shot or rebound'),
    'CATCH_EARLY':      ('07', 'A', 'MAJOR', 'deterministic', 'the receiver holds the ball before the pass arrives'),
    'PASS_FROM_NONHOLDER': ('07', 'A', 'CRITICAL', 'deterministic', 'a pass leaves from a player who does not have the ball'),
    'PASS_THROUGH':     ('07', 'A', 'MAJOR', 'heuristic', 'a flat pass flies through a player (not lobbed, not an interception)'),
    'PASS_SPEED':       ('07', 'A', 'MAJOR', 'heuristic', 'pass flight speed physically implausible (too fast, or a floating ball)'),
    'DEAD_BALL_TRAVEL': ('05', 'A', 'MAJOR', 'heuristic', 'the holder moves too far with a dead ball (after the catch or the last bounce)'),
    # B. MOVEMENT
    'TELEPORT':         ('05', 'B', 'CRITICAL', 'deterministic', 'a player jumps position between two samples'),
    'SPEED':            ('05', 'B', 'MAJOR', 'heuristic', 'running speed above a basketball sprint'),
    'ACCEL':            ('05', 'B', 'MAJOR', 'heuristic', 'acceleration / braking physically impossible (no transition)'),
    'COLLISION':        ('05', 'B', 'MAJOR', 'heuristic', 'two players overlap outside a screen / contact action'),
    'CIRCLE':           ('05', 'B', 'MINOR', 'heuristic', 'artificial circular movement (turns >= 1.5 laps in 3 s)'),
    'PAUSE_BEFORE_FINISH': ('05', 'B', 'MAJOR', 'heuristic', 'the driver stops before the layup (artificial pause)'),
    'FROZEN':           ('03', 'B', 'MAJOR', 'heuristic', 'a player stays still while the ball moves and nothing justifies it'),
    'DEF_NO_REACT':     ('08', 'B', 'MAJOR', 'heuristic', 'a defender does not react to a pass / drive in his area'),
    # C. TACTICS
    'PAINT_CROWD':      ('06', 'C', 'MAJOR', 'heuristic', 'three or more attackers in the paint'),
    'SAME_SPOT':        ('06', 'C', 'MAJOR', 'heuristic', 'two attackers occupy the same space outside a screen'),
    'CORNER_EMPTY':     ('06', 'C', 'MAJOR', 'heuristic', 'both corners empty during a drive in a system that needs them'),
    'NO_LOW_MAN':       ('09', 'C', 'MAJOR', 'heuristic', 'no defender protects the rim while the ball drives at it'),
    'NUMBERS_LABEL':    ('11', 'C', 'MAJOR', 'heuristic', 'an NvM label on screen does not match the players really involved'),
    'SCREEN_NO_EFFECT': ('12', 'C', 'MAJOR', 'heuristic', 'a screen touches nobody (the screener is far from every defender)'),
    'DEF_EMPTY_SPACE':  ('08', 'C', 'MINOR', 'heuristic', 'a defender guards empty floor far from every attacker, the ball and the rim'),
    # D. VISUAL
    'OV_UNKNOWN_PLAYER': ('16', 'D', 'MAJOR', 'deterministic', 'an overlay names a player who is not in the play'),
    'OV_OUTSIDE_SHOT':  ('16', 'D', 'MINOR', 'deterministic', 'an overlay window falls outside its shot'),
    'OV_PREMATURE':     ('16', 'D', 'MINOR', 'deterministic', 'a pass line is shown before the passer has the ball (premature highlight)'),
    'TEXT_OVERLOAD':    ('16', 'D', 'MINOR', 'heuristic', 'more than 3 text items on screen at once'),
    'MISTAKE_NO_SOLUTION': ('14', 'D', 'MAJOR', 'deterministic', 'a MISTAKE is not followed by its correction shown in video'),
    'FIXED_WORD':       ('17', 'D', 'MINOR', 'deterministic', '"FIXED" used as a stamp / repeated wording for solutions'),
    'TRIGGER_DUP':      ('20', 'D', 'MINOR', 'heuristic', 'a highlight lights up while the narration says something else (word-match sync)'),
    # E. AUDIO
    'CHAPTER_NO_VOICE': ('18', 'E', 'MAJOR', 'heuristic', 'a chapter card is not introduced by the narration'),
    'CHAPTER_HOLD':     ('18', 'E', 'MINOR', 'heuristic', 'the next action starts too soon after the chapter card (< 0.8 s)'),
    'VOICE_GAP':        ('19', 'E', 'MINOR', 'heuristic', 'accidental silence in the narration (> 6 s with no word)'),
    'DUP_WORD':         ('19', 'E', 'MINOR', 'heuristic', 'the same word twice in a row (duplicated syllable / splice)'),
    'OUTRO_EARLY':      ('19', 'E', 'MAJOR', 'deterministic', 'the outro voice starts before the logo appears'),
    'OUTRO_MISSING':    ('19', 'E', 'MAJOR', 'deterministic', 'no outro item / the closing line is not spoken'),
    'AUDIO_FILE':       ('19', 'E', 'CRITICAL', 'deterministic', 'the voice/mix file is missing, silent or shorter than the edit'),
    'OUTRO_REF':        ('19', 'E', 'MAJOR', 'deterministic', 'the approved E2AL-001 outro reference file is missing or changed (sha256)'),
    'AUDIO_LOUDNESS':   ('19', 'E', 'MINOR', 'deterministic', 'the mix is outside -14 LUFS +-1 LU or true peak above -1 dBTP'),
    'LEGACY_QA':        ('21', 'D', 'MAJOR', 'deterministic', 'error of the existing QA scanner learn_qa.py (V001-V005), confirmed by its own detector'),
    'LEGACY_QA_SUSPECT': ('21', 'D', 'MINOR', 'heuristic', 'suspected error of learn_qa.py that needs a coach / a look'),
    'CONTEXT_INVALID':  ('22', 'D', 'MAJOR', 'deterministic', 'a scene exception is not specific (no rule, no player/window or no reason)'),
}

SEVERITY_ORDER = {'CRITICAL': 0, 'MAJOR': 1, 'MINOR': 2}

# §21 last paragraph: what cannot be verified reliably from the data -> mandatory review checklist (PHASE 6)
MANUAL_CHECKLIST = [
    ('02', 'The play teaches the right concept: pedagogical goal, systems, every player responsibility, the advantage and why the pass/shot/drive exists.'),
    ('03', 'All ten players take part in one collective action; a player who holds his spot has a tactical reason and an active posture.'),
    ('05', 'Foot sliding / feet walking while the body is still: check the rendered bodies (gev2 bench_v3.py drift/slides) and close-ups.'),
    ('05', 'Layup chain is continuous: drive, last bounce, gather, legal steps, take-off, finish, landing, balance.'),
    ('06', 'Spacing answers the system taught (empty-corner actions keep the corner empty on purpose).'),
    ('07', 'Ball reversals are fast enough to move the defence; extra pass shown when a better shot appears.'),
    ('08', 'Zone defenders protect real threats and re-organise after each reversal (not a return to the starting shape).'),
    ('09', 'Low man is the right player after every ball move; X-out direction follows the pass and the angles; no double recovery to one attacker.'),
    ('10', 'Press responsibilities (ball, trap, middle, weak diagonal, back pass, rim, first recovery) match THIS press; traps only where the system asks for them.'),
    ('11', 'Transition lanes, trailers and the numbers advantage are real.'),
    ('12', 'Screens are legal, set before contact and change the defender\'s path; coverage, low man and roller/popper reads are coherent.'),
    ('13', 'The zone attack targets the weak spots of THIS zone; two bigs never occupy the same space.'),
    ('14', 'Each mistake shows its real consequence; the solution is executed in video with the other players reacting.'),
    ('15', 'Complete possessions: coherent start, defensive reaction, read, resolution the viewer can follow.'),
    ('16', 'Labels follow the right player all shot long; arrows are real trajectories; no label covers the ball or a key player.'),
    ('17', 'Narration and picture tell the same action (ball, receiver, free player, helper, side, direction, numbers, indicator).'),
    ('19', 'Listen to the whole master: pronunciation, clicks, cut words, duplicated syllables, volume jumps.'),
    ('20', 'Highlights fire on their own event (not on a repeated word); later chapters still in sync after a local change.'),
    ('23', 'PHASE 7: exported master decoded end to end, duration, start, outro, no new error from the render.'),
]


class Finding:
    __slots__ = ('rule', 'where', 'player', 't0', 't1', 'detail', 'master', 'allowed', 'why_allowed')

    def __init__(self, rule, where, player=None, t0=None, t1=None, detail='', master=None):
        assert rule in RULES, rule
        self.rule, self.where, self.player = rule, where, player
        self.t0 = None if t0 is None else round(float(t0), 2)
        self.t1 = None if t1 is None else round(float(t1), 2)
        self.detail, self.master = detail, master
        self.allowed, self.why_allowed = False, ''

    @property
    def severity(self):
        return RULES[self.rule][2]

    @property
    def category(self):
        return RULES[self.rule][1]

    @property
    def kind(self):
        return RULES[self.rule][3]

    def as_dict(self):
        return {'rule': self.rule, 'section': RULES[self.rule][0], 'category': self.category, 'severity': self.severity,
                'kind': self.kind, 'where': self.where, 'player': self.player, 't0': self.t0, 't1': self.t1,
                'master': None if self.master is None else round(self.master, 2), 'detail': self.detail,
                'allowed': self.allowed, 'why_allowed': self.why_allowed}

    def __repr__(self):
        span = '' if self.t0 is None else (' %.2f-%.2f' % (self.t0, self.t1 if self.t1 is not None else self.t0))
        return '%s %s %s %s%s %s' % (self.severity, self.rule, self.where, self.player or '-', span, self.detail)
