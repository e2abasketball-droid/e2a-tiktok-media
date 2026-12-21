# Situation library (Innovation Lab S2, team A bbintel)

Machine-readable twin: `tools/lab/bbintel/situations.json` (built by `tools/lab/bbintel/build_situations.py`; every listed id is checked to exist in `template/tactical/plays/`).
New plays: `tools/lab/bbintel/author_situations.py --work DIR [--install]` (text2play / branches.py -> board_to_play -> test-play, run_ball_suite, ball_state V2, qc2 --no-skeleton, lint_play; installed only if ALL pass, never overwrites).

Honesty: existing ids were matched by id/title keyword and family knowledge, **not visually re-checked and not re-validated in this session**. Zoom and Flare have no play by that name: the listed ids are the nearest family (Chicago pin-down+DHO, Floppy fade). Coaching content is generic knowledge, not live-verified: REVIEW_REQUIRED (coach).

| side | situation | status | existing canonical ids | new lab-s2 play |
|---|---|---|---|---|
| offense | Spain PnR | EXISTS (approved library; not re-validated in this session) | `spain-a-roll`, `spain-b-pop`, `spain2-a-roll`, `spain2-b-pop`, `spain-c-drive` | - |
| offense | Ram | EXISTS (approved library; not re-validated in this session) | `ram-a-drop`, `ram-b-blitz`, `ram-v2-a-drop`, `ram-v2-b-blitz` | - |
| offense | Hammer | EXISTS (approved library; not re-validated in this session) | `hammer-a-skip`, `hammer-b-rim`, `hammer-hero` | - |
| offense | Elevator | EXISTS (approved library; not re-validated in this session) | `elevator-a-chase`, `elevator-b-switch`, `elev3d-a-chase`, `elev3d-b-switch` | - |
| offense | Stagger | EXISTS (approved library; not re-validated in this session) | `stagger-a-trail`, `stagger-b-backdoor`, `stagger-b-backdoor-lowlock` | - |
| offense | Ghost | EXISTS (approved library; not re-validated in this session) | `ghost-a-three`, `ghost-b-reject`, `ghost2-a-three`, `ghost2-b-reject` | - |
| offense | Floppy | EXISTS (approved library; not re-validated in this session) | `floppy-a-curl`, `floppy-b-fade` | - |
| offense | Horns | EXISTS (approved library; not re-validated in this session) | `horns-rp-a-help`, `horns-rp-b-stay`, `horns-rp-a-help-v3`, `horns-rp-b-stay-v3`, `v4-horns-twist` | - |
| offense | Iverson | EXISTS (approved library; not re-validated in this session) | `iverson-a-catch`, `iverson-b-backdoor`, `ivcut-classic`, `ivcut-variant` | - |
| offense | Chicago | EXISTS (approved library; not re-validated in this session) | `chicago-a-take`, `chicago-b-backdoor`, `chicago-v2-a-trail`, `chicago-v2-b-under`, `chicago-v3-trail-drive` | - |
| offense | Zoom | EXISTS (approved library; not re-validated in this session) | `chicago-a-take`, `chicago-v2-a-trail` | `lab-s2-zoom` FAIL (qc2 BODY_YAW_RATE: screener's standing 180-deg open-up after the down screen) |
| offense | Pistol | EXISTS (approved library; not re-validated in this session) | `pistol-a-under`, `pistol-b-over` | - |
| offense | Flare | EXISTS + NEW LAB PLAY (bbfix S2) | `floppy-b-fade`, `e2al30-fade` | `lab-s2-flare` PASS |
| offense | Split | NEW (lab-s2, validated, bbfix S2) | - | `lab-s2-split` PASS |
| offense | Backdoor | EXISTS + NEW LAB PLAY (bbfix S2) | `chicago-b-backdoor`, `iverson-b-backdoor`, `e2al15-bd`, `e2al6-c3-backdoor` | `lab-s2-backdoor-text` PASS |
| offense | Empty-corner PnR | EXISTS (approved library; not re-validated in this session) | `nbaeu-empty-el`, `nbaeu-empty-nba` | - |
| offense | Veer | EXISTS (approved library; not re-validated in this session) | `veer-help`, `veer-stay`, `veer2-stay`, `veer2-switch` | - |
| offense | Wing PnR after a swing (owner example) | NEW (lab-s2, validated: SWITCH read; DROP read fails qc2) | - | `lab-s2-wing-pnr-switch` PASS, `lab-s2-wing-pnr-drop` FAIL (qc2 BODY_YAW_RATE O4 at the pull-up) |
| offense | Shallow cut | NEW (lab-s2, validated) | - | `lab-s2-shallow-cut` PASS |
| defense | Drop | EXISTS + NEW LAB PLAY | `e2al4-drop-good`, `e2al4-drop-pullup`, `e2al4-drop-pop`, `ram-a-drop`, `spain-d-drop` | `lab-s2-pnr-drop` PASS |
| defense | Blitz | EXISTS + NEW LAB PLAY | `e2al4-blitz-good`, `e2al4-blitz-short`, `e2al4-blitz-split`, `iq02-beat-the-blitz`, `ram-b-blitz` | `lab-s2-pnr-blitz` PASS |
| defense | Hedge | EXISTS + NEW LAB PLAY | `e2al4-hedge-good`, `e2al4-hedge-late`, `e2al3-c5-hedge`, `e2al34-hedge` | `lab-s2-pnr-hedge` PASS |
| defense | Switch | EXISTS + NEW LAB PLAY | `e2al4-switch-good`, `e2al4-switch-bad`, `switch-a-seal`, `switch-b-drive`, `e2al3-c5-switch` | `lab-s2-pnr-switch` PASS |
| defense | Ice | EXISTS + NEW LAB PLAY (bbfix S2) | `e2al4-ice-good`, `e2al4-ice-bad`, `e2al4-ice-pop`, `v4-ice-contain`, `v4-ice-reject` | `lab-s2-pnr-ice` PASS |
| defense | Weak | MISSING | - | - |
| defense | Show and recover | EXISTS + NEW LAB PLAY | `e2al41-pnr-show`, `e2al4-hedge-good` | `lab-s2-pnr-hedge` PASS |
| defense | Peel switch | MISSING | - | - |
| defense | Scram switch | EXISTS (approved library; not re-validated in this session) | `e2al4-scram` | - |
| defense | Pre-switch | MISSING | - | - |
| defense | X-out | EXISTS (approved library; not re-validated in this session) | `xout`, `xout-read`, `xout2`, `xout2-read`, `e2al9-xout` | - |
| defense | Nail help | EXISTS + NEW LAB PLAY | `e2al7-mid-x2`, `e2al7-mid-x5`, `e2al9-mid-commit` | `lab-s2-nail-help` PASS |
| defense | Low man | EXISTS + NEW LAB PLAY (bbfix S2) | `lab-lm-right`, `lab-lm-right-v3`, `lab-lm-wrong`, `e2al9-pnr-tag` | `lab-s2-pnr-low-man-help` PASS |
| defense | Closeouts | EXISTS (approved library; not re-validated in this session) | `e2al9-close-good`, `e2al9-close-bad` | - |
| defense | Transition D | EXISTS (approved library; not re-validated in this session) | `ddtr-a-roll`, `ddtr-b-skip`, `e2al11-p1`, `e2al11-c7-r1` | - |
| defense | Zone rotations | EXISTS (approved library; not re-validated in this session) | `z23-main`, `zone23-a-nail`, `zone23-b-skip`, `zone32-a-cut`, `zone131-a-corner-trap` | - |

## Per situation (objective / reads / common errors)

**Spain PnR** (offense). Ball screen with a back screen on the roller's defender: the big rolls free or the shooter pops. Spots: handler top, big screens high, shooter back-screens X5 from the slot. Timing: back screen lands as the handler comes off. Moves: ball screen -> roll; 3rd man back-screens the big's defender -> pops to the arc. Defence: drop or switch; the back screen pins the drop big. Advantage: roll layup or pop three. Reads: X5 helps roll -> pop; X stays -> roll. Common errors: back screener too early; handler rejects. Visual: roll + pop lanes, ring on the back screener.

**Ram** (offense). Screen for the screener (ram) right before the ball screen. Spots: big 1 flows to set a ram on big 2 at the elbow. Timing: ram contact -> ball screen in one motion. Moves: big 1 ram screens big 2, big 2 ball screens. Defence: drop / blitz. Advantage: big's defender late to the ball screen. Reads: drop -> pull-up / pocket; blitz -> short roll. Common errors: ram too slow, big 2 drifts. Visual: two-screen sequence arrows.

**Hammer** (offense). Baseline drive + weak-side hammer screen for the corner shooter. Spots: drive baseline, shooter weak corner, big screens his X. Timing: hammer lands as the drive turns the corner. Moves: baseline drive; hammer screen; shooter fades to the corner. Defence: help from the weak corner. Advantage: skip pass over the top to an open corner three. Reads: helper stays -> rim; helper goes -> skip. Common errors: screen early, shooter drifts up. Visual: skip lane.

**Elevator** (offense). Shooter runs through two screeners that close like doors. Spots: two bigs at the elbows, shooter from the block. Timing: doors close right after the shooter passes. Moves: shooter through the gap; screeners close. Defence: chase / switch. Advantage: chaser screened by the closing doors. Reads: chase -> catch & shoot; switch -> mismatch. Common errors: doors close late. Visual: gap ring.

**Stagger** (offense). Two consecutive down screens for a shooter. Spots: two screeners stacked on one side. Timing: second screen as the shooter exits the first. Moves: shooter off two screens to the wing. Defence: trail / top-lock. Advantage: trail -> curl/catch; top-lock -> backdoor. Reads: defender trails or locks the top. Common errors: screens too far apart. Visual: path with screens.

**Ghost** (offense). Fake ball screen: the screener ghosts (slips out) to the arc. Spots: big or wing approaches a ball screen. Timing: slip before contact. Moves: screener ghosts to the slot. Defence: pre-switch / hedge early. Advantage: open pop three. Reads: defence hedges early -> ghost. Common errors: ghosting too late (contact made). Visual: pop lane.

**Floppy** (offense). Shooter under the basket chooses a side screen (single or double). Spots: shooter under the rim, screens both blocks. Timing: shooter reads his defender at the rim. Moves: curl or fade off the chosen screen. Defence: trail / cheat. Advantage: trail -> curl; cheat -> fade. Reads: defender cheats under. Common errors: shooter decides early. Visual: curl/fade paths.

**Horns** (offense). Two bigs at the elbows, ball screen + roll/pop. Spots: handler top, bigs at both elbows, wings in the corners. Timing: screen from one elbow, other big pops/relocates. Moves: ball screen, roll + pop. Defence: helper on the roll. Advantage: roll or pop. Reads: low man helps -> kick. Common errors: bigs too close. Visual: roll + pop lanes.

**Iverson** (offense). Wing runs across the top off both elbows. Spots: bigs at the elbows, wing from the corner/wing. Timing: cut timed with the handler's first dribble. Moves: wing cuts across off two elbow screens. Defence: chase / deny. Advantage: chase -> catch at the opposite wing; deny -> backdoor. Reads: defender denies. Common errors: cut too flat. Visual: cut path.

**Chicago** (offense). Pin-down into a dribble hand-off. Spots: shooter on the block, screener down, handler at the wing. Timing: DHO right off the pin-down. Moves: pin-down -> DHO -> drive or shot. Defence: trail / under. Advantage: trail -> drive; under -> three. Reads: defender trails or goes under. Common errors: DHO too far from the screen. Visual: DHO ring.

**Zoom** (offense). Pin-down into a hand-off at the wing (zoom action, NBA name of the Chicago family). Spots: shooter in the corner, screener at the block, handler at the slot. Timing: hand-off as the shooter comes up. Moves: down screen, shooter up, DHO, drive. Defence: trail. Advantage: downhill drive after the DHO. Reads: trail -> drive; under -> pull-up. Common errors: hand-off too flat. Visual: DHO ring.

**Pistol** (offense). Early offence: guard-wing hand-off then ball screen on the same side. Spots: guard and wing on one side in transition. Timing: hand-off then immediate screen. Moves: DHO/pitch, then ball screen. Defence: over / under. Advantage: under -> three; over -> drive. Reads: defender goes under. Common errors: too slow into the action. Visual: pitch + screen.

**Flare** (offense). Screen away from the ball: the shooter fades to the wing. Spots: shooter at the slot, screener inside him. Timing: flare as the ball swings. Moves: flare screen, shooter fades, skip/pass, catch & shoot. Defence: chase / switch. Advantage: open wing three. Reads: defender chases -> shot. Common errors: screen angle wrong (not between X and the ball). Visual: fade path.

**Split** (offense). Post entry, then the passer screens for the other perimeter player (split action). Spots: big on the block, passer at the wing, guard at the top. Timing: screen right after the entry. Moves: entry pass, passer screens, cutter pops, kick-out. Defence: switch / help on the post. Advantage: open three or a cut. Reads: X helps on the post -> kick-out. Common errors: screen too far from the post. Visual: split screen + kick lane.

**Backdoor** (offense). Overplayed wing cuts behind his defender to the rim. Spots: wing denied on the wing, handler at the top. Timing: cut when the defender's eyes leave. Moves: plant, backdoor cut, bounce pass, layup. Defence: deny / overplay. Advantage: layup. Reads: defender denies -> backdoor. Common errors: cut without a plant, pass too early. Visual: cut arrow.

**Empty-corner PnR** (offense). Side ball screen with the strong corner emptied. Spots: handler wing, screener high side, corner empty. Timing: screen with nobody in the strong corner (no tagger). Moves: side PnR, roll to the empty side. Defence: drop / ice. Advantage: no corner helper for the roll. Reads: roll vs drop. Common errors: shooter drifts back into the corner. Visual: empty-corner zone.

**Veer** (offense). Big veers back toward the ball after a handoff / screen. Spots: big hands off, then veers. Timing: veer right after the handoff. Moves: DHO then veer to the rim. Defence: help / stay / switch. Advantage: help -> veer layup; stay -> drive. Reads: helper commits. Common errors: veer too slow. Visual: veer path.

**Shallow cut** (offense). As the guard dribbles toward the wing, the wing cuts shallow to replace him at the top. Spots: guard top, wing on the same side. Timing: cut as the dribble starts. Moves: wing cuts to the slot, guard dribbles to the wing, pass back, shot. Defence: deny / sag. Advantage: pass-back three / reversal. Reads: defender sags -> shot. Common errors: cut too deep (into the lane). Visual: cut path.

**Drop** (defense). Screener's defender sinks to protect the rim; on-ball goes over. Spots: big at the free-throw line level. Timing: drop as the screen is set. Moves: X5 back, X1 over the top. Defence: drop. Advantage: concedes the pull-up. Reads: pull-up or pocket pass. Common errors: drop too deep / too high. Visual: drop zone shading.

**Blitz** (defense). Both defenders trap the handler. Spots: trap above the screen. Timing: trap at contact. Moves: X1 + X5 trap, low man rotates. Defence: blitz. Advantage: ball out of the handler's hands. Reads: pocket pass to the short roll -> 4v3. Common errors: no low-man rotation. Visual: trap ring + 4v3.

**Hedge** (defense). Big jumps out above the screen, then recovers. Spots: big steps out at the screen. Timing: hedge and recover. Moves: X5 hedge, X1 over, X5 recovers. Defence: hedge. Advantage: slows the handler. Reads: roller open during recovery. Common errors: late recovery. Visual: hedge arrow.

**Switch** (defense). Defenders exchange assignments at the screen. Spots: level switch. Timing: switch at contact. Moves: X5 takes the handler, X1 the roller. Defence: switch. Advantage: no drive gap. Reads: mismatch post / seal. Common errors: late switch. Visual: switch arrows.

**Ice** (defense). Force the side ball screen to the baseline. Spots: X1 top side, X5 low. Timing: ice as the screen arrives. Moves: X1 jumps top side, X5 drops low. Defence: ice. Advantage: no middle drive. Reads: baseline pull-up / pop. Common errors: X5 not low enough. Visual: force arrow.

**Weak** (defense). Force the handler to his weak hand (away from the screen). Spots: on-ball shades the strong hand. Timing: before the screen. Moves: X1 forces weak hand, X5 drops. Defence: weak. Advantage: handler on his weak hand. Reads: reject the screen. Common errors: shading lost. Visual: force arrow.

**Show and recover** (defense). Big shows high to stop the ball, then recovers to the roller. Spots: big above the screen. Timing: show then recover. Moves: X5 show, recover; X1 over. Defence: show. Advantage: stops the downhill line. Reads: pass to the roll during recovery. Common errors: recovery late. Visual: show arrow.

**Peel switch** (defense). A helper peels off his man to take the driver, the beaten defender takes the helper's man. Spots: driver beats his man. Timing: peel at the drive. Moves: helper switches onto the driver. Defence: peel switch. Advantage: drive stopped. Reads: kick to the peeled man. Common errors: no communication. Visual: peel arrows.

**Scram switch** (defense). Recover a mismatch after a switch by switching again off the ball. Spots: big on a guard after a switch. Timing: scram when the ball is away. Moves: weak-side defender scrams onto the mismatch. Defence: scram. Advantage: mismatch removed. Reads: quick post entry beats it. Common errors: scram while the ball can see it. Visual: scram arrows.

**Pre-switch** (defense). Switch BEFORE the screen to avoid the action. Spots: defenders exchange early. Timing: before contact. Moves: early switch. Defence: pre-switch. Advantage: no screen advantage. Reads: slip / ghost. Common errors: switching too early (slip). Visual: switch arrows.

**X-out** (defense). Rotation recovery after a skip pass: the low defender closes out to the near shooter, the top one goes low. Spots: rotated defence. Timing: on the skip. Moves: X-pattern rotation. Defence: x-out. Advantage: recovers both shooters. Reads: extra pass. Common errors: both close out to the same shooter. Visual: X arrows.

**Nail help** (defense). Defender at the nail helps on a middle drive and recovers. Spots: help defender at the free-throw line. Timing: on the middle drive. Moves: nail help, recover. Defence: help. Advantage: drive stopped at the elbow. Reads: kick-out to the helper's man. Common errors: helps too far. Visual: help arrow.

**Low man** (defense). Weak-side low defender tags the roller. Spots: weak-side corner/dunker defender. Timing: on the roll. Moves: tag the roll, recover. Defence: help. Advantage: roll stopped. Reads: kick to the corner. Common errors: no tag. Visual: tag ring.

**Closeouts** (defense). Close out to a shooter under control. Spots: helper to the catch. Timing: on the pass. Moves: sprint, chop, contest. Defence: closeout. Advantage: shot contested. Reads: drive vs the closeout. Common errors: flying closeout. Visual: closeout arrow.

**Transition D** (defense). Get back: protect the rim, stop the ball, match up. Spots: full court. Timing: on the change of possession. Moves: sprint back, stop ball. Defence: transition. Advantage: no layup. Reads: drag screen in transition. Common errors: ball watching. Visual: full-court arrows.

**Zone rotations** (defense). Zone shifts with the ball (2-3, 3-2, 1-3-1). Spots: zone shells. Timing: on every pass. Moves: shift, rotate, close out. Defence: zone. Advantage: help built in. Reads: skip / high post. Common errors: late shift. Visual: zone shading.

## Still missing (no canonical play, no validated lab-s2 play)

- **Weak**, **Peel switch**, **Pre-switch** (not modelled by the coverage engine yet).
- `lab-s2-zoom` (qc2 BODY_YAW_RATE: the down screener stands and the rig snaps his 180-degree open-up to the ball in ~0.25 s;
  an engine-facing issue, not a collision) and `lab-s2-wing-pnr-drop` (qc2 BODY_YAW_RATE of the roller at the pull-up + factory
  BALL_PALM_GAP). Their boards stay in the author work dir.

bbfix S2 (2026-12-21): attacker collision avoidance (text2play `avoid_offense`, see TEXT2PLAY_BRANCHES.md) fixed Flare, Split,
text Backdoor, low-man help, ice and the owner's wing PnR (SWITCH read); installed `lab-s2-flare`, `lab-s2-split`,
`lab-s2-backdoor-text`, `lab-s2-pnr-low-man-help`, `lab-s2-pnr-ice`, `lab-s2-wing-pnr-switch` (all gates PASS: board_to_play,
test-play, run_ball_suite, ball_state V2, qc2 --no-skeleton, lint_play).

motionfix S2 (2026-12-21): the BODY_YAW_RATE blockers are fixed by `tools/lab/motion/turn_budget.py` (pivot ramps, see
docs/innovation-lab/animation/TURN_BUDGET.md): installed `lab-s2-zoom-tb` and `lab-s2-wing-pnr-drop-tb` (+catchV2 for the
pull-up BALL_PALM_GAP), every author gate PASS. Still open: `lab-s2-zoom` cannot be solved by V3.3 (hand-off crash in
motion33 presentSpot), and the owner-sentence DROP branch has a pre-existing TRUNK_INTERPENETRATION O2+X2 in pb2v phase 5.
