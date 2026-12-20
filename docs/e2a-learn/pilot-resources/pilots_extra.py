# Schema v2 fields for the five pilot lessons of CP-02 (night V002): prerequisites, coach guide, and per-drill time and
# success criterion. Kept separate so the reviewed pilot content in pilots_data.py is not rewritten.
EXTRA = {
 'E2AL-001': {
  'prerequisites': ['The 2-3 Zone Defense (E2AL-002): know what each zone defender does', 'Catch-and-shoot and pivot footwork'],
  'coach_guide': {'when': 'When your team first meets a zone, after players can catch, face and pass with two hands.',
                  'simplify': '5v0 gap shifts on the coach\'s call, then only the top two defenders live.',
                  'harder': 'Live 2-3 at full intensity, add a shot clock and require the ball to touch both sides before a shot.'},
  'drills': [('6 min', 'Five clean shifts in a row on the coach\'s call.'), ('8-10 min', '7 of 10 correct high-post reads.'),
             ('10-12 min', 'Offense scores or gets a clean look in 6 of 10 possessions.')]},
 'E2AL-002': {
  'prerequisites': ['Defensive stance and closeouts (E2AL-016)'],
  'coach_guide': {'when': 'As a change-of-pace defense once players can close out under control and talk.',
                  'simplify': 'Shell on the pass with no shots (5v0 attackers walking the ball), then 5v4.',
                  'harder': 'Live 5v5 against high-post flashes and skips; score stops in a row.'},
  'drills': [('6-8 min', 'All five in the right spot on five consecutive passes.'), ('8 min', 'Triangle defenders stop 6 of 10 high-post or short-corner catches.'),
             ('10-12 min', 'Three consecutive stops wins the round.')]},
 'E2AL-003': {
  'prerequisites': ['Pick and Roll Defensive Coverages (E2AL-004)', 'Legal stationary screens'],
  'coach_guide': {'when': 'With players who already read basic pick-and-roll coverages; ideal for point guards and bigs together.',
                  'simplify': '3v0 timing (ball screen, roll, back screen, pop), then two passive defenders.',
                  'harder': 'Live 3v3 reads, then 5v5 where the defense may switch or tag.'},
  'drills': [('6 min', 'Ten repetitions with the back screen arriving as the roller passes.'), ('8-10 min', '7 of 10 correct reads.'),
             ('10-12 min', 'Offense wins the 10-possession game.')]},
 'E2AL-004': {
  'prerequisites': ['Help Defense & Rotations (E2AL-009): the low man and the tag'],
  'coach_guide': {'when': 'Before choosing a team pick-and-roll rule for the season or for one opponent.',
                  'simplify': 'One coverage at a time in 2v2 (drop first), coach calls it out loud.',
                  'harder': '4v4 with tags and recoveries, then 5v5 game plan with coverages changing by scouting.'},
  'drills': [('8 min', 'Correct coverage executed in 8 of 10 calls.'), ('8-10 min', 'No uncontested roll and no open kick-out in 6 of 10.'),
             ('12 min', 'Defense wins the game-plan scrimmage.')]},
 'E2AL-007': {
  'prerequisites': ['None: a foundation offensive lesson', 'Attacking Defensive Closeouts (E2AL-020) pairs well'],
  'coach_guide': {'when': 'Early in the season, before set plays: spacing is the base of every action.',
                  'simplify': '5v0 drive and slide on the coach\'s call (middle or baseline).',
                  'harder': '4v3 help punisher, then 5v5 where spacing violations are turnovers.'},
  'drills': [('6 min', 'Every player in the right spot on 5 consecutive calls.'), ('8 min', 'Offense keeps the advantage within two passes in 7 of 10.'),
             ('10-12 min', 'Zero spacing violations in a 10-possession game.')]},
}
