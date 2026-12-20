"""E2A Learn tactical glossary (source). Definitions follow the E2A Learn master narrations; where a definition
adds standard coaching wording that the masters do not say, the whole glossary stays REVIEW_REQUIRED (coach).

`match` is the regex used by `content_build.py scan` on the normalised narration (lowercase, punctuation and hyphens
replaced by spaces, one leading and trailing space). Episodes in glossary.json are the episodes whose CURRENT master
narration matches it (snapshot in glossary_scan.json). Never hand-edit episode lists: rerun the scan.
"""

TERMS = [
    # ---- pick and roll coverages -----------------------------------------------------------------------------
    dict(id='drop-coverage', term='Drop coverage', related=['pick-and-roll', 'hedge', 'at-the-level', 'low-man'],
         match=r' drop coverage| drop with clear rules| the drop is ',
         definition='Pick and roll coverage in which the screener\'s defender stays below the screen, between ball '
                    'and roller, while the ball handler\'s defender fights over the top and chases. Protects the rim; '
                    'gives up the pull-up and the pop.'),
    dict(id='hedge', term='Hedge', related=['drop-coverage', 'blitz', 'at-the-level', 'tag'],
         match=r' hedg',
         definition='The screener\'s defender jumps out above the screen and uses body and angle to force the ball '
                    'handler wide, then recovers to the roller while the low man tags.'),
    dict(id='at-the-level', term='At the level', related=['drop-coverage', 'hedge', 'short-roll'],
         match=r' at the level',
         definition='The big steps up to the level of the screen, not above it: he slows the ball, stays close to the '
                    'roller and retreats as soon as the guard is back. Between drop and hedge.'),
    dict(id='switch', term='Switch', related=['mismatch', 'scram-switch', 'pick-and-roll'],
         match=r' switch(es|ed|ing)? ',
         definition='Two defenders exchange assignments on a screen: the screener\'s defender takes the ball, the ball '
                    'handler\'s defender takes the screener. Keeps pressure; the price is mismatches.'),
    dict(id='blitz', term='Blitz', related=['hedge', 'trap', 'short-roll', 'low-man'],
         match=r' blitz',
         definition='Both pick and roll defenders trap the ball above the screen, shoulder to shoulder. Takes the ball '
                    'out of the best player\'s hands and accepts four against three behind it.'),
    dict(id='ice', term='ICE', related=['pick-and-roll', 'drop-coverage'],
         match=r' ice ',
         definition='Coverage for side pick and rolls: before the screen arrives, the ball handler\'s defender jumps to '
                    'the top side and takes away the middle, sending the ball toward the baseline and the big.'),
    dict(id='pick-and-roll', term='Pick and roll', related=['short-roll', 'pop', 'slip', 'drop-coverage'],
         match=r' pick and roll',
         definition='Two-player action: a teammate sets a ball screen, the ball handler uses it and the screener rolls '
                    'to the rim (or pops, slips or short-rolls) to create two problems for two defenders.'),
    dict(id='short-roll', term='Short roll', related=['pick-and-roll', 'blitz', 'hedge', 'dunker-spot'],
         match=r' short roll',
         definition='The screener rolls only into the free space around the free-throw line and catches the pocket '
                    'pass in the middle, playing four against three behind a trap, hedge or high coverage.'),
    dict(id='pop', term='Pop (pick and pop)', related=['pick-and-roll', 'drop-coverage', 'ghost-screen'],
         match=r' pick and pop| pops? | popping ',
         definition='Stepping away from the action to an open perimeter spot to catch: the screener in a pick and '
                    'pop (punishes a big who is too deep in drop), or a cutter popping out off a screen.'),
    dict(id='slip', term='Slip', related=['pick-and-roll', 'switch', 'hedge'],
         match=r' slip(s|ped|ping)? ',
         definition='The screener leaves early, before or without contact, and cuts to the rim. Used when defenders '
                    'jump out early or prepare to switch.'),
    dict(id='ghost-screen', term='Ghost screen', related=['slip', 'pop', 'switch'],
         match=r' ghost',
         definition='The screener runs in as if to screen, then pops out before contact, creating hesitation between '
                    'two defenders, especially against switching teams.'),
    dict(id='re-screen', term='Re-screen', related=['pick-and-roll', 'switch', 'ice'],
         match=r' re screen',
         definition='The screener sets the screen again, from a new angle, after the first screen; the same two '
                    'defenders must communicate again.'),
    dict(id='spain-pick-and-roll', term='Spain pick and roll', related=['pick-and-roll', 'back-screen', 'horns'],
         match=r' spain',
         definition='Pick and roll with a third player who sets a back screen on the roller\'s defender as he drops; '
                    'the back screener then pops for the shot. Three threats at once.'),
    # ---- help defense ---------------------------------------------------------------------------------------
    dict(id='low-man', term='Low man', related=['tag', 'x-out', 'help-side', 'rotation'],
         match=r' low man',
         definition='The lowest weak-side defender. He protects the rim, meets drives and tags the roller, outside the '
                    'restricted area, then recovers.'),
    dict(id='tag', term='Tag', related=['low-man', 'hedge', 'pick-and-roll'],
         match=r' tag(s|ged|ging)? ',
         definition='A short, physical bump on the roller by a help defender (usually the low man) to slow him until '
                    'the screener\'s defender recovers.'),
    dict(id='x-out', term='X-out', related=['low-man', 'closeout', 'rotation'],
         match=r' x out',
         definition='Rotation when one defender is between two weak-side shooters: the high defender closes out to the '
                    'corner, the low man runs out to the wing, and their paths cross.'),
    dict(id='closeout', term='Closeout', related=['x-out', 'rotation', 'drive-and-kick'],
         match=r' closeouts?| close(s)? out',
         definition='Running from help to a player who catches the ball: sprint, then short chopping steps, high hand, '
                    'under control, so the shot is contested and the drive is contained.'),
    dict(id='gap', term='Gap (gap help)', related=['help-side', 'closeout', 'stunt'],
         match=r' gaps? ',
         definition='The space between two offensive players (or two zone defenders). Gap help: a defender steps into '
                    'the driving lane from the gap and recovers to his man.'),
    dict(id='help-side', term='Help side / weak side', related=['ball-side', 'low-man', 'ball-you-man'],
         match=r' weak side| help side',
         definition='The half of the floor away from the ball. Weak-side defenders sink toward the middle to help; '
                    'weak-side attackers relocate and cut.'),
    dict(id='ball-side', term='Ball side / strong side', related=['help-side', 'overload'],
         match=r' ball side| strong side',
         definition='The half of the floor where the ball is. Zone and man defenders shift toward it; the offense '
                    'loads or empties it to create advantages.'),
    dict(id='ball-you-man', term='Ball-you-man', related=['help-side', 'pistol-stance', 'denial'],
         match=r' ball (# )?you',
         definition='Off-ball position: closer to the ball than your man and between him and the basket, seeing the '
                    'ball and your man at the same time.'),
    dict(id='pistol-stance', term='Pistol stance', related=['ball-you-man', 'off-ball-screen'],
         match=r' pistol',
         definition='Off-ball stance with one hand pointing to the ball and one to your man, so the defender sees both '
                    'before and during an off-ball screen.'),
    dict(id='stunt', term='Stunt', related=['gap', 'closeout'],
         match=r' stunt',
         definition='A fake help step toward the driver that makes him hesitate, followed by an immediate return to '
                    'your own man.'),
    dict(id='rotation', term='Rotation', related=['low-man', 'x-out', 'closeout'],
         match=r' rotation| rotate',
         definition='The chain of defensive movements after help: each defender takes the next most dangerous player '
                    'so that the helper\'s man is covered.'),
    dict(id='scram-switch', term='Scram switch', related=['switch', 'mismatch', 'post-defense'],
         match=r' scram',
         definition='Off-ball exchange of assignments to remove a mismatch: a weak-side defender takes the post player '
                    'and the small defender runs out, before the entry pass, never during it.'),
    dict(id='mismatch', term='Mismatch', related=['switch', 'scram-switch'],
         match=r' mismatch',
         definition='A size or speed disadvantage after a switch: a big on a quick guard, or a small guard on a post '
                    'player.'),
    dict(id='denial', term='Denial', related=['top-lock', 'backdoor-cut', 'ball-you-man'],
         match=r' deny| denial',
         definition='Off-ball defense that takes away the catch: a hand and foot in the passing lane, so the scorer '
                    'never receives comfortably.'),
    dict(id='top-lock', term='Top lock', related=['denial', 'off-ball-screen', 'curl'],
         match=r' top lock',
         definition='The defender stands above his man, on the high side, between him and the screen, forcing him away '
                    'from it and toward the basket and the help.'),
    dict(id='front', term='Front (post defense)', related=['post-defense', 'lob', 'seal'],
         match=r' full front| fronting| front the post| fronts the post',
         definition='The post defender plays in front of the post player, between him and the ball, with weak-side '
                    'help behind against the lob.'),
    dict(id='box-out', term='Box out', related=['rebound'],
         match=r' box(es|ed|ing)? out',
         definition='After a shot, find the nearest opponent, make contact first and keep him behind you before going '
                    'to the ball.'),
    dict(id='double-team', term='Double team', related=['trap', 'post-defense'],
         match=r' double team',
         definition='Two defenders guard the ball handler (often in the post) to force a pass or a turnover; the other '
                    'three rotate behind it.'),
    # ---- spots ----------------------------------------------------------------------------------------------
    dict(id='high-post', term='High post', related=['elbow', 'short-corner', 'flash'],
         match=r' high post',
         definition='The area around the free-throw line, between the top and the back line of a zone. A catch there '
                    'makes the defense collapse.'),
    dict(id='short-corner', term='Short corner', related=['high-post', 'baseline'],
         match=r' short corner',
         definition='The baseline area between the lane and the corner three-point line, behind the zone\'s back line.'),
    dict(id='elbow', term='Elbow', related=['high-post', 'horns'],
         match=r' elbow',
         definition='Where the free-throw line meets the side of the lane. Horns places one player at each elbow.'),
    dict(id='slot', term='Slot', related=['gap', 'high-post'],
         match=r' slot',
         definition='The perimeter area between the top of the key and the wing; against a one-man front it sits in '
                    'the gap beside the top defender.'),
    dict(id='dunker-spot', term='Dunker spot', related=['short-roll', 'low-man'],
         match=r' dunker',
         definition='The spot along the baseline just outside the lane. A big there occupies the rim protector without '
                    'blocking the driving lane, and finishes dump-off passes.'),
    dict(id='baseline', term='Baseline', related=['short-corner', 'ice'],
         match=r' baseline',
         definition='The end line behind the basket; also the side of the floor a drive goes when it attacks along it.'),
    dict(id='corner', term='Corner', related=['short-corner', 'trap', 'skip-pass'],
         match=r' corner',
         definition='The area where the baseline meets the sideline: the shortest three, and the best place to trap.'),
    dict(id='wing', term='Wing', related=['slot', 'corner'],
         match=r' wing',
         definition='The perimeter area on each side between the top of the key and the corner; also the player who '
                    'occupies it.'),
    # ---- ball movement and cutting ---------------------------------------------------------------------------
    dict(id='skip-pass', term='Skip pass', related=['ball-reversal', 'overload', 'closeout'],
         match=r' skip pass',
         definition='A pass over the defense from one side of the floor to the other, skipping the player in between; '
                    'the natural answer to zones and traps.'),
    dict(id='extra-pass', term='Extra pass', related=['drive-and-kick', 'closeout'],
         match=r' extra pass| one more',
         definition='One more pass from an open player to a teammate who is more open, usually after a closeout.'),
    dict(id='ball-reversal', term='Ball reversal', related=['skip-pass', 'help-side'],
         match=r' reversal',
         definition='Moving the ball from one side of the floor to the other to make the defense shift and find the '
                    'weak side.'),
    dict(id='drive-and-kick', term='Drive and kick', related=['closeout', 'extra-pass', 'relocation'],
         match=r' drive and kick| kick out',
         definition='Penetration that draws help, followed by a pass out to the open perimeter player.'),
    dict(id='relocation', term='Relocation', related=['drive-and-kick', 'help-side'],
         match=r' relocat',
         definition='An off-ball attacker moves to a new open spot (often into the defender\'s blind side) when the '
                    'drive or the defender\'s head turn creates a window.'),
    dict(id='backdoor-cut', term='Backdoor cut', related=['denial', 'v-cut', 'flash'],
         match=r' backdoor| back door',
         definition='A cut behind an overplaying defender toward the basket.'),
    dict(id='v-cut', term='V-cut', related=['backdoor-cut'],
         match=r' v cut',
         definition='Take the defender in one direction, then change direction sharply to get open, forming a V.'),
    dict(id='flash', term='Flash', related=['high-post', 'short-corner'],
         match=r' flash(es|ed|ing)? ',
         definition='A quick cut into an open area (high post, middle, short corner) to receive the ball.'),
    dict(id='seal', term='Seal', related=['post-defense', 'mismatch', 'front'],
         match=r' seal',
         definition='An attacker pins his defender with his body (often after a switch or a roll) to create a clear '
                    'passing lane.'),
    dict(id='lob', term='Lob', related=['front', 'seal'],
         match=r' lob',
         definition='A high pass over the defense, often to a post player who is fronted or to a cutter behind the '
                    'defense.'),
    dict(id='overload', term='Overload', related=['ball-side', 'skip-pass'],
         match=r' overload',
         definition='Putting more attackers on one side of the floor than the defense has there, usually four on the '
                    'ball side and one on the weak side.'),
    dict(id='high-low', term='High-low', related=['high-post', 'seal'],
         match=r' high low',
         definition='Pass from a player at the high post to a teammate sealing low.'),
    # ---- screens and actions -------------------------------------------------------------------------------
    dict(id='off-ball-screen', term='Off-ball screen', related=['stagger-screen', 'flare-screen', 'pin-down'],
         match=r' off ball screen| screener',
         definition='A screen set for a player without the ball so he can get open to catch.'),
    dict(id='stagger-screen', term='Stagger screen', related=['off-ball-screen', 'curl'],
         match=r' stagger',
         definition='Two consecutive off-ball screens set one after the other for the same cutter.'),
    dict(id='flare-screen', term='Flare screen', related=['off-ball-screen', 'horns'],
         match=r' flare',
         definition='Screen whose angle sends the cutter away from the ball, to the open wing, for a skip pass.'),
    dict(id='pin-down', term='Pin-down', related=['off-ball-screen', 'stagger-screen'],
         match=r' pin down',
         definition='Off-ball screen set toward the baseline so a player can come up to the perimeter to catch.'),
    dict(id='back-screen', term='Back screen', related=['spain-pick-and-roll', 'hammer'],
         match=r' back screen',
         definition='Screen set behind a defender, on his blind side, so the cutter can go to the basket.'),
    dict(id='curl', term='Curl', related=['stagger-screen', 'top-lock'],
         match=r' curl',
         definition='The cutter wraps tightly around the screen toward the basket when his defender trails him.'),
    dict(id='iverson-cut', term='Iverson cut', related=['off-ball-screen', 'elbow'],
         match=r' iverson',
         definition='Off-ball action: one cutter runs across the top of the floor through two screens, moving from one '
                    'side to the other while his defender fights through both.'),
    dict(id='elevator-screen', term='Elevator screen', related=['off-ball-screen', 'horns'],
         match=r' elevator',
         definition='Two screeners stand apart, the shooter runs between them, and they close together like elevator '
                    'doors behind him.'),
    dict(id='hammer', term='Hammer action', related=['back-screen', 'drive-and-kick', 'corner'],
         match=r' hammer',
         definition='A drive pulls the weak-side helper into the paint; a teammate back-screens that helper and the '
                    'shooter fades to the corner for the Hammer pass over the defense.'),
    dict(id='horns', term='Horns', related=['elbow', 'flare-screen', 'spain-pick-and-roll'],
         match=r' horns',
         definition='Set with two players at the elbows, two shooters in the corners and the guard at the top; many '
                    'actions start from it.'),
    dict(id='dho', term='Dribble handoff (DHO)', related=['pick-and-roll', 'switch'],
         match=r' dribble handoff| a handoff| the handoff| handoffs',
         definition='The ball handler dribbles toward a teammate and hands him the ball, screening his defender at the '
                    'same time.'),
    # ---- zone and press ------------------------------------------------------------------------------------
    dict(id='matchup-zone', term='Matchup zone', related=['overload', 'gap'],
         match=r' matchup zone| matchup defense| the matchup changes| 2 3 matchup| two three matchup',
         definition='Zone in which every defender guards a player, but only inside his own area: he follows a cutter, '
                    'then lets him go and returns.'),
    dict(id='trap', term='Trap', related=['double-team', 'interceptor', 'blitz'],
         match=r' trap',
         definition='Two defenders close on the ball handler together, knee to knee, to force a bad pass or a '
                    'turnover, usually using the sideline, the corner or the half-court line.'),
    dict(id='run-and-jump', term='Run and jump', related=['trap', 'rotation'],
         match=r' run and jump',
         definition='A pressing switch: a defender leaves his man to jump the dribbler, and the team rotates behind '
                    'him.'),
    dict(id='interceptor', term='Interceptor', related=['trap', 'safety'],
         match=r' interceptor',
         definition='The press or zone defender who protects the middle and reads the passer\'s eyes to jump floating '
                    'passes.'),
    dict(id='safety', term='Safety', related=['interceptor', 'trap', 'outlet'],
         match=r' safety',
         definition='The player who stays back behind the play. In a press, the deepest defender, deeper than the '
                    'deepest attacker so nothing goes over the top; on offense, the safety outlet behind a drive.'),
    dict(id='inbound', term='Inbound', related=['outlet', 'trap'],
         match=r' inbound',
         definition='Putting the ball into play from out of bounds; against presses the inbounder becomes a fifth '
                    'attacker once he steps in.'),
    dict(id='outlet', term='Outlet pass', related=['inbound', 'box-out'],
         match=r' outlet',
         definition='The first pass after a defensive rebound or against pressure, to start the attack.'),
    dict(id='sink', term='Sink', related=['help-side', 'gap'],
         match=r' sink(s|ing)? ',
         definition='A defender moves toward the paint or the gap, away from a man who is far from the ball.'),
    dict(id='spacing', term='Spacing', related=['drive-and-kick', 'relocation', 'dunker-spot'],
         match=r' spacing| five out| four out',
         definition='Distances between attackers (four to five metres) that keep driving lanes open and make one '
                    'defender unable to guard two.'),
    dict(id='post-defense', term='Post defense', related=['front', 'double-team', 'seal'],
         match=r' post defense| post up| three quarter (# )?(high side|front)',
         definition='Guarding a player near the basket: front, three-quarter or behind, with weak-side help and '
                    'ball pressure to kill the entry angle.'),
    dict(id='rebound', term='Defensive rebound', related=['box-out', 'outlet'],
         match=r' rebound',
         definition='Securing the missed shot after the box-out; a defensive stop ends only with the ball in your '
                    'hands.'),
]
