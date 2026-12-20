"""E2A Learn concept cards (source). `lessons` are NOT listed here: content_build.py derives them from the
`concepts` field of every lesson in pilot-resources (single source of truth). `extra_episodes` are masters without
a lesson yet whose title is about the concept (from E2A_LEARN_REGISTRY.json). Key points paraphrase the masters."""

C = lambda id, name, category, level, summary, key_points, glossary, extra=(): dict(
    id=id, name=name, category=category, level=level, summary=summary, key_points=list(key_points),
    glossary=list(glossary), extra_episodes=list(extra))

CONCEPTS = [
    # ---------------- offense: spacing, cutting, screens ----------------
    C('spacing-drive-kick', 'Spacing and drive-kick', 'Offense · spacing', 'Foundation',
      'Spacing creates driving lanes and makes one defender guard two; every drive is read by the four players '
      'without the ball.',
      ['Four to five metres between attackers, corners filled', 'Off-ball players move into clear passing lines when '
       'the ball is driven', 'Relocate into the defender\'s blind side when he turns his head', 'Do not move when '
       'you already have an open window'],
      ['spacing', 'drive-and-kick', 'relocation', 'dunker-spot', 'extra-pass'], ['E2AL-017']),
    C('attack-closeouts', 'Attacking closeouts', 'Offense · decision making', 'Intermediate',
      'The catch is a read: the closing defender\'s distance, speed, hands and feet decide shot, drive or pass.',
      ['Read the defender while the pass is in the air', 'Late closeout: catch and shoot in one motion',
       'Hard closeout: shot fake and go past', 'Second rotation: one more pass'],
      ['closeout', 'extra-pass', 'drive-and-kick']),
    C('off-ball-cuts', 'Off-ball movement and cutting', 'Offense · movement', 'Beginner',
      'Players without the ball create space and passing angles with purposeful cuts, timing and spacing.',
      ['Cut with purpose and timing, not constantly', 'Backdoor when the defender overplays', 'Use the V-cut to get '
       'open on the perimeter', 'Fill the spot a cutter leaves'],
      ['backdoor-cut', 'v-cut', 'relocation'], ['E2AL-017']),
    C('off-ball-screens-offense', 'Using off-ball screens', 'Offense · screens', 'Intermediate',
      'The cutter reads his defender and the screener reads the defense, so every screen has two possible threats.',
      ['Set up the defender before using the screen', 'Read the chase: curl, fade or pop', 'The screener becomes the '
       'second option', 'Keep the weak side spaced'],
      ['off-ball-screen', 'curl', 'back-screen'], ['E2AL-027']),
    C('stagger-screen', 'The stagger screen', 'Offense · screens', 'Intermediate',
      'Two consecutive screens for the same shooter; the shooter reads how his defender follows and the second '
      'screener reads the help.',
      ['Two screens in a row, for the same cutter', 'Read the defender: curl, fade or straight up', 'Second screener '
       'slips or pops when the defense cheats'],
      ['stagger-screen', 'off-ball-screen', 'curl']),
    C('elevator-screen', 'The elevator screen', 'Offense · screens', 'Advanced',
      'Two screeners side by side open a gap for the shooter and close it behind him like elevator doors.',
      ['Keep the gap between the screeners until the shooter arrives', 'Close the doors together, legally',
       'Finish with the best shot, not always the shooter\'s'],
      ['elevator-screen', 'off-ball-screen', 'horns']),
    C('iverson-cut', 'The Iverson cut', 'Offense · screens', 'Intermediate',
      'A cutter runs across the top through two screens to move the ball and the defense from one side to the other.',
      ['Two screens, one cutter, across the top', 'Read the defender: fight through, cheat or switch',
       'Flows into pick and roll or handoff'],
      ['iverson-cut', 'off-ball-screen', 'dho']),
    C('hammer-action', 'The Hammer action', 'Offense · actions', 'Intermediate',
      'A drive draws the weak-side helper; a back screen on that helper frees the corner shooter for the Hammer pass.',
      ['Spacing first: five players, five jobs', 'Screen the helper, not the shooter\'s man', 'The shooter fades to '
       'the corner as the pass is thrown over the defense'],
      ['hammer', 'back-screen', 'corner']),
    C('horns', 'The Horns offense', 'Offense · sets', 'Intermediate',
      'Two players at the elbows, two shooters in the corners and a ball handler at the top: a start for many actions.',
      ['Same alignment, many actions: pick and roll, flare, Spain', 'Read the coverage, then choose',
       'Keep the corners filled and the weak side low'],
      ['horns', 'elbow', 'flare-screen', 'spain-pick-and-roll']),
    C('dho', 'The dribble handoff', 'Offense · actions', 'Intermediate',
      'A dribble handoff combines a pass and a screen; the receiver reads his defender and the giver becomes a screener.',
      ['Timing: hand the ball as the cutter passes his defender', 'Receiver reads: turn the corner, reject or keep',
       'Chains into pin-downs, Iverson cuts and pick and roll'],
      ['dho', 'pick-and-roll', 'slip']),
    # ---------------- pick and roll ----------------
    C('pnr-offense-reads', 'Pick and roll offensive reads', 'Offense · pick and roll', 'Intermediate',
      'The ball handler and the screener read the coverage; the other three players space and punish help.',
      ['Read the big\'s depth and the guard\'s path', 'Roll, pop, slip or short roll against the coverage',
       'Shooters in the corners, a player in the dunker spot'],
      ['pick-and-roll', 'pop', 'slip', 'short-roll', 'dunker-spot']),
    C('spain-pnr', 'Spain pick and roll', 'Offense · pick and roll', 'Advanced',
      'A pick and roll plus a back screen on the roller\'s defender: three threats (ball, roller, popping back '
      'screener) at the same time.',
      ['Back screen on the blind side as the big turns to the roll', 'The back screener pops for the shot',
       'Recognise the clue: a player waiting on the weak-side block'],
      ['spain-pick-and-roll', 'back-screen', 'pick-and-roll', 'pop']),
    C('short-roll', 'The short roll', 'Offense · pick and roll', 'Advanced',
      'Against hedge, blitz or high coverage the screener catches in the middle and plays four against three.',
      ['Catch around the free-throw line, face the rim', 'Reads: shot, dunker spot, weak-side shooter',
       'Do not force: pivot and reset'],
      ['short-roll', 'blitz', 'hedge', 'dunker-spot']),
    C('pnr-coverages', 'Pick and roll coverages', 'Defense · pick and roll', 'Advanced',
      'Drop, at the level, hedge, switch, blitz and ICE each protect something and give something up; the choice '
      'depends on personnel and situation.',
      ['Drop protects the rim; hedge and at the level disrupt then recover', 'Switch keeps pressure, accepts mismatches',
       'Blitz forces the ball out; ICE keeps it out of the middle', 'One call, five players'],
      ['drop-coverage', 'at-the-level', 'hedge', 'switch', 'blitz', 'ice', 'tag']),
    C('low-man', 'The low man', 'Defense · help', 'Intermediate',
      'The lowest weak-side defender protects the rim, tags the roller and meets drives outside the restricted area.',
      ['Meet the ball or roller early, outside the restricted area', 'Tag, then recover to your shooter',
       'X-out with the high defender when two shooters are exposed'],
      ['low-man', 'tag', 'x-out', 'rotation']),
    # ---------------- man defense ----------------
    C('closeouts', 'Closeouts and defensive footwork', 'Defense · individual', 'Beginner',
      'Sprint, chop, high hand, under control: contest the shot without giving up the drive.',
      ['Sprint first, then short chopping steps', 'Tight with a high hand on a shooter, short on a non-shooter',
       'Close out from the middle, push the drive to the help'],
      ['closeout', 'rotation']),
    C('help-rotation', 'Help defense and rotations', 'Defense · team', 'Intermediate',
      'Five players defend as one: help, recover and rotate so the helper\'s man is always covered.',
      ['Ball-you-man: see ball and man', 'Gap help on middle drives, low man on baseline drives',
       'Rotate on the pass, the nearest defender takes the next pass'],
      ['help-side', 'gap', 'ball-you-man', 'stunt', 'rotation', 'low-man']),
    C('off-ball-screen-defense', 'Defending off-ball screens', 'Defense · screens', 'Intermediate',
      'Call the screen early, stay attached to the shooter and choose the route by the threat.',
      ['Call every screen, early and loud', 'Pistol stance: see ball and man', 'Chase the shooter; under only against '
       'a non-shooter', 'The screener\'s defender bumps, then recovers'],
      ['off-ball-screen', 'pistol-stance', 'top-lock', 'stagger-screen', 'curl']),
    C('denial-top-lock', 'Denial and top lock', 'Defense · individual', 'Intermediate',
      'Denial takes away a pass; top lock takes away a route by standing on the high side between man and screen.',
      ['Denial: hand and foot in the lane, react to the first step', 'Top lock: above the man, between him and the '
       'screen', 'The answer is the backdoor: the help must be there'],
      ['denial', 'top-lock', 'backdoor-cut', 'ball-you-man']),
    C('post-defense', 'Post defense and double teams', 'Defense · post', 'Intermediate',
      'Fight for position before the catch, kill the entry angle, and double with a plan for the rotation behind it.',
      ['Front, three-quarter or behind, depending on the post and the help', 'Ball pressure kills the entry angle',
       'Double on a trigger; rotate to the nearest threat'],
      ['post-defense', 'front', 'double-team', 'seal', 'lob']),
    C('scram-switch', 'Scram switch and mismatch defense', 'Defense · switching', 'Advanced',
      'Remove a dangerous post mismatch with an off-ball exchange before the entry, or prevent it with a pre-switch.',
      ['Read the threat first: not every mismatch needs an answer', 'Scram before the entry pass, never during it',
       'The initiator calls it and takes the post first'],
      ['scram-switch', 'mismatch', 'switch', 'post-defense'], ['E2AL-031']),
    C('transition-defense', 'Transition defense', 'Defense · transition', 'Intermediate',
      'Win the first two seconds: floor balance, sprint to the paint, stop the ball, find the shooters, match up.',
      ['Keep one or two back, above the ball, on every shot', 'Basket first, then ball, then the most dangerous '
       'player', 'Two-on-one and three-on-two: protect the basket and delay'],
      ['outlet', 'closeout', 'rebound']),
    # ---------------- zone defense ----------------
    C('zone-defense-principles', 'Zone defense principles', 'Defense · zone', 'Intermediate',
      'Zone defenders guard areas, move on the pass, protect the paint and finish every stop with the rebound.',
      ['Move while the ball is in the air', 'Protect the paint and the high post', 'Find a body and box out'],
      ['gap', 'high-post', 'box-out', 'rotation'], ['E2AL-012', 'E2AL-032', 'E2AL-040', 'E2AL-043', 'E2AL-057']),
    C('zone-2-3', 'The 2-3 zone', 'Defense · zone', 'Intermediate',
      'Two defenders up, three down: strong in the paint and on the boards, weaker at the high post and on the wings.',
      ['Keep the ball outside and the paint closed', 'The low defender takes the corner', 'Protect the high post'],
      ['high-post', 'short-corner', 'skip-pass', 'box-out']),
    C('zone-3-2', 'The 3-2 zone', 'Defense · zone', 'Intermediate',
      'Three up and two down pressures the perimeter and the high post, but must rotate more and gives up the glass.',
      ['Pressure the wings and the high post', 'A wing drops all the way when the ball goes to the corner',
       'Rebounding is the price'],
      ['high-post', 'short-corner', 'rotation'], ['E2AL-012']),
    C('zone-1-3-1', 'The 1-3-1 zone', 'Defense · zone', 'Advanced',
      'A pressing half-court zone: chaser on top, three across the free-throw line, one on the baseline; it traps '
      'corners and wings.',
      ['The baseline defender covers both corners', 'Trap the corners and the wings, deny the middle', 'Fly on the skip; '
       'rebounding is the price'],
      ['trap', 'interceptor', 'skip-pass', 'high-post'], ['E2AL-035']),
    C('zone-1-2-2', 'The 1-2-2 zone', 'Defense · zone', 'Intermediate',
      'One defender on top, two wings and two lows; the gaps are the slots, the seam between top and wing and the '
      'high post.',
      ['One-man front: attack with two guards in the slots', 'Gaps open only when the zone moves', 'Corner and '
       'baseline occupation stretch the lows'],
      ['slot', 'gap', 'high-post', 'short-corner'], ['E2AL-043']),
    C('matchup-zone', 'The matchup zone', 'Defense · zone', 'Advanced',
      'Every defender guards a player, but only inside his own area; it changes shape to match the offensive set.',
      ['Test: the cutter\'s defender follows, lets go and returns', 'Exchanges are the weak moment',
       'Treat it like man-to-man inside zone areas'],
      ['matchup-zone', 'overload', 'high-post', 'short-corner'], ['E2AL-024', 'E2AL-053']),
    # ---------------- zone offense ----------------
    C('zone-attack-principles', 'Attacking zones', 'Offense · zone attack', 'Intermediate',
      'Attack zones with gaps, the high post, the short corner, skip passes and cutters, not with perimeter passing '
      'alone.',
      ['Align in the gaps of the zone', 'Get the ball to the high post and the short corner', 'Skip passes and ball '
       'reversal make the zone move', 'Cut and fill: a static offense helps the zone'],
      ['gap', 'high-post', 'short-corner', 'skip-pass', 'ball-reversal', 'overload'],
      ['E2AL-033', 'E2AL-039', 'E2AL-042']),
    C('screening-vs-zone', 'Screening against zones', 'Offense · zone attack', 'Advanced',
      'Screen the zone defender who must cover the next pass, to create an overload or an open shot.',
      ['Screen a zone defender, not a man', 'Time the screen with the pass', 'Inside screens open the corner and '
       'the short corner'],
      ['off-ball-screen', 'overload', 'skip-pass'], ['E2AL-039']),
    # ---------------- press ----------------
    C('press-diamond', 'The 1-2-1-1 diamond press', 'Defense · press', 'Advanced',
      'Take time and space from the inbound to half court: sideline open, middle closed, trap with purpose.',
      ['D1 on the inbounder, two wings, D4 interceptor, D5 safety', 'Let the first catch happen wide, never in the '
       'middle', 'Trap knee to knee where the court gets small'],
      ['trap', 'interceptor', 'safety', 'inbound'], ['E2AL-059']),
    C('press-traps-rotations', 'Press traps and rotations', 'Defense · press', 'Advanced',
      'Every trap needs a rotation behind it: who pressures the ball, protects the middle, takes the nearest pass, '
      'protects the basket and recovers.',
      ['Arrive with the catch, not before it', 'Trap only when the middle is covered', 'When the press is broken, '
       'sprint back: basket, ball, most dangerous player'],
      ['trap', 'run-and-jump', 'interceptor', 'safety', 'rotation'],
      ['E2AL-010', 'E2AL-018', 'E2AL-025', 'E2AL-045', 'E2AL-054', 'E2AL-058']),
    C('press-break-principles', 'Breaking presses', 'Offense · press break', 'Intermediate',
      'Read the press first, inbound quickly, use the middle and the inbounder, and attack the numbers behind the trap.',
      ['Recognise the press before the inbound', 'Get the ball to the middle; the inbounder steps in', 'After the '
       'trap, attack the four-on-three'],
      ['inbound', 'outlet', 'trap'], ['E2AL-026', 'E2AL-046', 'E2AL-049', 'E2AL-055']),
    C('trap-escape', 'Escaping traps', 'Offense · press break', 'Intermediate',
      'Do not dribble into the trap; pivot, keep the ball high and pass before the trap closes.',
      ['Pass before the trap closes', 'Pivot and protect the ball, eyes up', 'Pass beyond the trap, then reverse'],
      ['trap', 'ball-reversal', 'outlet'], ['E2AL-026', 'E2AL-049']),
    C('ball-protection', 'Ball protection under pressure', 'Offense · press break', 'Foundation',
      'Against full-court man pressure the ball handler protects the ball and teammates create space and passing '
      'angles.',
      ['Ball handler: low, strong, eyes up', 'Teammates clear space and offer safe angles', 'Use V-cuts to get open '
       'for the inbound'],
      ['v-cut', 'inbound', 'denial']),
]
