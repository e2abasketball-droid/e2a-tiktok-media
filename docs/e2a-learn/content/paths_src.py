"""E2A Learn learning paths (source). Steps are lesson ids ("E2AL-xxx") or assessment ids ("A-..."). content_build.py
refuses a path where a lesson appears before one of its prerequisites that is also in the path, or an assessment
appears before a lesson covering each of its concepts."""

P = lambda id, name, audience, age, position, description, steps: dict(
    id=id, name=name, audience=audience, age=age, position=position, description=description, steps=steps)

PATHS = [
    P('P-GUARD-FOUNDATION', 'Guard foundation', 'players', 'U14+', 'guards',
      'Move without the ball, space the floor, read closeouts and beat pressure: the first season for a guard.',
      ['E2AL-015', 'E2AL-007', 'E2AL-016', 'E2AL-020', 'A-SPACING-1', 'E2AL-041', 'A-OFFBALL-1',
       'E2AL-019', 'E2AL-036', 'A-PRESSURE-1']),
    P('P-WING-FOUNDATION', 'Wing foundation', 'players', 'U14+', 'wings',
      'Cutting, closeouts, using off-ball screens and defending them: the jobs of a modern wing.',
      ['E2AL-015', 'E2AL-041', 'A-OFFBALL-1', 'E2AL-016', 'E2AL-007', 'E2AL-020', 'A-CLOSEOUTS-1',
       'E2AL-030', 'E2AL-037', 'A-SCREENS-OFF-1', 'E2AL-009', 'E2AL-022', 'E2AL-048', 'A-SCREEN-DEF-1']),
    P('P-BIG-CORE', 'Big core', 'players', 'U16+', 'bigs',
      'Help, rim protection, pick and roll coverages, the short roll and post defense for interior players.',
      ['E2AL-016', 'E2AL-009', 'A-HELP-1', 'E2AL-004', 'A-PNR-DEF-1', 'E2AL-034', 'E2AL-028', 'E2AL-060',
       'A-POST-DEF-1']),
    P('P-YOUTH-COACH', 'Youth coach essentials', 'coaches', 'U12+', 'all',
      'The principles to teach first: off-ball movement, closeouts, spacing, help, transition and beating pressure.',
      ['E2AL-015', 'E2AL-016', 'E2AL-007', 'E2AL-020', 'A-SPACING-1', 'E2AL-019', 'E2AL-009', 'A-HELP-1',
       'E2AL-038', 'A-TRANSITION-1']),
    P('P-ADVANCED-COACH', 'Advanced coach: game plans', 'coaches', 'U16+', 'all',
      'Coverages, Spain pick and roll, mismatches, special zones, the elevator and the diamond press, ending with '
      'coaching-decision questions.',
      ['E2AL-004', 'A-PNR-DEF-1', 'E2AL-003', 'E2AL-034', 'A-PNR-OFF-1', 'E2AL-044', 'E2AL-060', 'E2AL-013',
       'E2AL-023', 'E2AL-029', 'A-ZONE-ADV-1', 'E2AL-037', 'E2AL-005', 'A-ADVANCED-COACH-1']),
    P('P-ZONE-ATTACK', 'Zone attack', 'players', 'U14+', 'all',
      'From the 2-3 to the matchup zone: gaps, high post, short corner, skip passes and screens against zones.',
      ['E2AL-001', 'E2AL-008', 'E2AL-051', 'A-ZONE-32-122-1', 'E2AL-014', 'A-ZONE-131-1', 'E2AL-023', 'E2AL-029',
       'A-ZONE-ADV-1']),
    P('P-PRESS-BREAK', 'Press break', 'players', 'U14+', 'all',
      'Spacing, ball protection, half-court traps and zone presses: get the ball up the floor and punish the trap.',
      ['E2AL-007', 'E2AL-019', 'E2AL-036', 'A-PRESSURE-1', 'E2AL-006', 'E2AL-011', 'A-PRESS-BREAK-1']),
    P('P-PICK-AND-ROLL', 'Pick and roll complete', 'players', 'U16+', 'all',
      'Both sides of the ball screen: coverages, Spain, short roll, handoffs, Horns and the Hammer.',
      ['E2AL-009', 'E2AL-004', 'A-PNR-DEF-1', 'E2AL-003', 'E2AL-034', 'A-PNR-OFF-1', 'E2AL-047', 'E2AL-056',
       'A-DHO-1', 'E2AL-044', 'E2AL-050', 'E2AL-021', 'A-HORNS-HAMMER-1']),
    P('P-MAN-DEFENSE', 'Man-to-man defense', 'players', 'U14+', 'all',
      'Closeouts, help and rotations, off-ball screens, denial, pick and roll, post defense and transition.',
      ['E2AL-016', 'E2AL-009', 'A-HELP-1', 'E2AL-022', 'E2AL-048', 'A-SCREEN-DEF-1', 'E2AL-004', 'A-PNR-DEF-1',
       'E2AL-028', 'E2AL-060', 'A-POST-DEF-1', 'E2AL-038', 'A-TRANSITION-1']),
    P('P-ZONE-PRESS-DEFENSE', 'Zone and press defense for coaches', 'coaches', 'U14+', 'all',
      'Install the 2-3 and the 1-3-1, understand how they are attacked, then add the diamond press.',
      ['E2AL-016', 'E2AL-009', 'E2AL-002', 'E2AL-001', 'A-ZONE-23-1', 'E2AL-013', 'E2AL-014', 'A-ZONE-131-1',
       'E2AL-038', 'E2AL-005', 'A-PRESS-DEF-1']),
]
