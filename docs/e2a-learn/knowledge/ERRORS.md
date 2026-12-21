# E2A Learn: historic error library

Generated from `tools/learn_knowledge/errors_src.py` (v1.0.0). 67 real errors with evidence; 53 have a pytest regression test. Run the prevention suite: `python3 tools/learn_knowledge/learn_knowledge.py suite`.

Evidence paths starting with `E2AL-` are in the private project folder `/mnt/project-files/E2A_LEARN/`. Automated detection is not owner approval.

| Id | Category | Sev | Title | Test |
|---|---|---|---|---|
| ERR-BALL-CARRY | ball_rules | P1 | Moving with the ball without dribbling (carry / travel) | `test_regression_ball_tactics.py::test_err_ball_carry_006` |
| ERR-BALL-DOUBLE-DRIBBLE | ball_rules | P1 | Double dribble on screen (pick up, then dribble again) | `test_regression_ball_tactics.py::test_err_ball_double_dribble_010` |
| ERR-BALL-DRIBBLE-ON-CATCH | ball_rules | P2 | Dribble starts on the catch frame (ball escapes the hands) | `test_regression_ball_tactics.py::test_err_ball_dribble_on_catch_003` |
| ERR-BALL-FLOAT | ball_rules | P1 | Floating ball (rebound or pass hangs in the air, never reaches the hands) | `test_learn_qa_v3.py::Float::test_floating_rebound` |
| ERR-BALL-LAYUP-STEPS | ball_rules | P2 | Too many steps from the gather to the layup | `test_learn_qa_v3.py::Travel::test_layup_too_many_steps` |
| ERR-BALL-PASS-APEX | ball_rules | P2 | Passes too high / floating lobs (SYS-2) | `test_regression_ball_tactics.py::test_err_ball_pass_slow_floating` |
| ERR-BALL-PASS-THROUGH-BODY | ball_rules | P1 | Pass through a body (teammate, screener or defender) | `test_learn_qa_v3.py::Refinements::test_pass_body_mid_flight` |
| ERR-BALL-RUN-BEFORE-PASS | ball_rules | P3 | Passer starts the cut before releasing the pass | `test_regression_ball_tactics.py::test_err_ball_run_before_pass_006` |
| ERR-BALL-SNAP-TO-HANDS | ball_rules | P2 | Ball snaps into the hands / ball through the torso on a catch | — |
| ERR-RULE-3SEC | ball_rules | P0 | Offensive 3-second violation on screen | `test_regression_ball_tactics.py::test_err_rule_3sec_004` |
| ERR-RULE-SHOOTER-NOT-READY | ball_rules | P2 | Shooter catches with his back to the rim and shoots turning / running | `test_learn_qa_v3.py::ShotRun::test_running_shot` |
| ERR-ANIM-ACCEL-SPIKE | animation | P3 | Kinematic spikes: direction reversal at running speed | `test_regression_ball_tactics.py::test_err_anim_reversal_spike_007` |
| ERR-ANIM-BODIES-OVERLAP | animation | P1 | Players run through each other / through a screener | `test_regression_ball_tactics.py::test_err_anim_bodies_overlap_013` |
| ERR-ANIM-FOOT-SLIDE | animation | P3 | Foot slide / skating feet | `test_learn_qa_v3.py::FootSlide::test_creep` |
| ERR-ANIM-LEGS-LUNGE | animation | P1 | Legs: lunge / fall / spin (planted foot ~1 m behind the hips) | `test_regression_edit_audio.py::test_err_anim_legs_flag_008` |
| ERR-ANIM-OUT-OF-COURT | animation | P2 | Player runs behind the backboard / out of the useful court | `test_regression_ball_tactics.py::test_err_anim_run_behind_board_013` |
| ERR-ANIM-RUN-FACING | animation | P2 | Runs facing the travel direction instead of the ball (180 deg turns on slides) | — |
| ERR-ANIM-STANCE-SHUFFLE | animation | P2 | Defenders rock in place ("alive shuffle") after arriving | `test_regression_ball_tactics.py::test_err_anim_stance_shuffle_011` |
| ERR-TACT-3V2-SPACING | tactics | P1 | 3 v 2 spacing: both helpers outside in similar spots | `test_regression_ball_tactics.py::test_err_tact_3v2_spacing_019` |
| ERR-TACT-CORNER-EMPTY | tactics | P1 | Corner left empty on penetration | `test_regression_ball_tactics.py::test_err_tact_corner_empty_015` |
| ERR-TACT-CUT-DRIVER-PATH | tactics | P1 | Cut takes the driver's path (baseline cut on a baseline drive) | `test_regression_ball_tactics.py::test_err_tact_cut_driver_path_015` |
| ERR-TACT-DEFENDER-EARLY | tactics | P2 | Rotating defender arrives before the pass (rotation makes no sense) | — |
| ERR-TACT-DRIVE-NO-HELP | tactics | P2 | Drive with nobody between ball and rim | `test_learn_qa_v3.py::DriveHelp::test_nobody_between_ball_and_rim` |
| ERR-TACT-DRIVE-STATIC | tactics | P2 | Off-ball players static on a drive | `test_regression_ball_tactics.py::test_err_tact_drive_static_015` |
| ERR-TACT-DROP-COVERAGE | tactics | P1 | Drop coverage leaves the roller open (big steps up) | — |
| ERR-TACT-HANDOFF-MECHANICS | tactics | P1 | Hand-off mechanics (sell down, chase, switch, fake) | `test_learn_qa_v3.py::Receive::test_handoff_far` |
| ERR-TACT-HELP-COMMIT | tactics | P1 | Gap defender commits and abandons the nearest pass | `test_regression_ball_tactics.py::test_err_tact_help_commit_009` |
| ERR-TACT-LOWMAN-LATE | tactics | P1 | Help waits under the rim (low man too late) | `test_regression_ball_tactics.py::test_err_tact_lowman_late_009` |
| ERR-TACT-NOT-GOAL-SIDE | tactics | P2 | Recovery / switch ends on the wrong side of the attacker | `test_regression_ball_tactics.py::test_err_tact_not_goal_side_060` |
| ERR-TACT-SAME-SPOT | tactics | P2 | Two attackers on the same spot (post must be high at the elbow) | `test_regression_ball_tactics.py::test_err_tact_same_spot_051` |
| ERR-TACT-SCREEN-NO-ADVANTAGE | tactics | P2 | Screens that do not create a credible advantage (moving screen / no body) | `test_learn_qa_v3.py::MovingScreen::test_moving_screen` |
| ERR-TACT-SCREENER-OPENS-WRONG | tactics | P2 | After the screen the screener opens toward the drive | `test_regression_ball_tactics.py::test_err_tact_same_spot_051` |
| ERR-TACT-SHORT-CORNER | tactics | P1 | Short-corner rotation: the corner defender leaves his shooter | `test_regression_ball_tactics.py::test_err_tact_short_corner_057` |
| ERR-TACT-XOUT | tactics | P1 | X-out / rotation after help done wrong | — |
| ERR-TACT-ZONE-DEPTH | tactics | P2 | Zone/matchup top defenders sink too low following cutters | — |
| ERR-EDIT-MISTAKE-NO-FIX | narration | P2 | Common mistake shown without its spoken fix / without THE RIGHT WAY | `test_regression_edit_audio.py::test_err_edit_mistake_no_fix_053` |
| ERR-EDIT-SAME-ANIMATION | narration | P1 | Mistake vs correct comparison uses the same (or a reused) animation | `test_learn_qa_v3.py::RepeatPlay::test_same_animation_as_mistake_and_correct` |
| ERR-NARR-CONTRADICTS-PICTURE | narration | P1 | Narration or graphic contradicts the picture | `test_regression_edit_audio.py::test_err_narr_say_ring_010` |
| ERR-NARR-OVERSTATED | narration | P2 | Overstated / absolute claims ("the only rotation", "cannot cover three") | `test_regression_edit_audio.py::test_err_narr_overstated_001` |
| ERR-TEXT-SPELLING | narration | P3 | UK spelling in captions/SRT (SYS-10 = US spelling) | `test_regression_edit_audio.py::test_err_text_us_spelling_sys10` |
| ERR-TEXT-XREF | narration | P3 | Other videos cited by number ("In lesson sixteen", "E2AL-022") | `test_regression_edit_audio.py::test_err_text_xref_sys11_020` |
| ERR-EDIT-AV-LENGTH | editing | P2 | Audio and video lengths differ (render cut short) | `test_regression_edit_audio.py::test_err_edit_av_length_shortest` |
| ERR-EDIT-CAMERA-CUTS-PLAYERS | editing | P2 | Camera frames cut players / corners (SYS-9) | — |
| ERR-EDIT-FIX-NOT-PROPAGATED | editing | P1 | Fix applied to one scene but not to every shot that reuses the play | `test_regression_edit_audio.py::test_err_edit_fix_not_propagated_010` |
| ERR-EDIT-FLOOR-FLICKER | editing | P2 | Floor graphics flicker | — |
| ERR-EDIT-FREEZE-REMAP | editing | P1 | Long frozen shot from a bad remap | `test_learn_qa.py::Edit::test_remap_bad` |
| ERR-EDIT-SILENCE-LONG | editing | P3 | Long stretches without voice | `test_learn_qa_v3.py::Silence::test_warn` |
| ERR-CAPTION-COVERS-ACTION | captions | P2 | Caption covers the ball / ball carrier (SYS-3) | — |
| ERR-CAPTION-DESYNC | captions | P3 | Caption early (spoiler) or late; anchors on the first occurrence | `test_learn_qa_v3.py::Desync::test_early_spoiler` |
| ERR-CAPTION-OVERLAP | captions | P3 | Captions / labels overlap each other | `test_learn_qa.py::Subs::test_overlap_same_position` |
| ERR-CAPTION-SHORT | captions | P2 | Caption on screen too short to read (SYS-7) | `test_regression_edit_audio.py::test_err_caption_short_sys7` |
| ERR-SRT-LIMITS | captions | P3 | SRT cues too long / too short / too many lines (SYS-6) | `test_regression_edit_audio.py::test_err_text_srt_limits_sys6` |
| ERR-AV-BEEP-IN-TAKE | audio | P1 | Beep / harmonic burst inside the TTS take | `test_regression_edit_audio.py::test_err_av_beep_in_take_056` |
| ERR-AV-BOUNCE-SFX | audio | P0 | Ball-bounce / sneaker sound effects | `test_regression_edit_audio.py::test_err_av_bounce_sfx_rule` |
| ERR-AV-CLIPPED-ONSET | audio | P2 | Clipped word onsets after a splice | `test_learn_qa_v3.py::Splice::test_tiny_word_mid_sentence` |
| ERR-AV-INTRO-DROPOUT | audio | P2 | Mix dropout in the intro (A-DROPOUT) | `test_mix_dropout.py::test_audit_finds_the_hole_only` |
| ERR-AV-LOUDNESS | audio | P2 | Loudness off the norm (legacy -16 LUFS or hot masters) | `test_regression_edit_audio.py::test_err_av_loudness_out_of_norm` |
| ERR-AV-MUSIC-TOO-LOUD | audio | P1 | Music too loud under the narration | `test_regression_edit_audio.py::test_err_av_music_too_loud` |
| ERR-AV-OUTRO | audio | P2 | Non-standard spoken outro (long pause "E2A ... Learn", before the end card, duplicated) | `test_regression_edit_audio.py::test_err_av_outro_nonstandard_010` |
| ERR-AV-SCRIPT-RESTART | audio | P1 | TTS restarted the script unnoticed (alignment is not proof) | `test_learn_qa_v3.py::PhraseDup::test_long_restart_without_script_warns` |
| ERR-AV-SPLICE-REMNANT | audio | P1 | Word remnants at voice splices ("Th..", "O..") | `test_regression_edit_audio.py::test_err_av_splice_remnant_wav` |
| ERR-PROC-LFS-BUDGET | process | P2 | Masters pushed through Git LFS (budget exhausted) | — |
| ERR-PROC-REGENERATE-VOICE | process | P1 | Regenerating voice for a re-edit / trial | — |
| ERR-PROC-SCRIBE-EARLY | process | P3 | STT started before the TTS finished (charged twice / wrong file) | — |
| ERR-PROC-SHA-C2PA | process | P3 | False sha256 mismatch after copying to the project folder | — |
| ERR-PROC-STALE-REGISTRY | process | P3 | Registry / resources pointing at superseded versions | — |
| ERR-PROC-TOOL-SILENT-ZERO | process | P2 | QC tool returns 0 silently when its inputs are missing | `test_learn_qa.py::ThreeSeconds::test_violation` |

## ball_rules

### ERR-BALL-DOUBLE-DRIBBLE · Double dribble on screen (pick up, then dribble again)

- **What:** The ball handler dribbles, holds the ball with two hands for ~0.5 s and dribbles again (FIBA art. 24.1.3 illegal dribble).
- **Root cause:** Play generators chained two dribble holds with a short two-hand hold between them; the engine renders the hold as a gather.
- **Affected:** E2AL-010 V5 5:42 (also ch7 3:31-3:40 and ch10 5:04-5:14, same play `contain`); 11 possible doubles in 007/010/031/038/050/056/059 (QC V3, to confirm by eye)
- **Fix:** Continuous dribble (bounce in place) with the same path and timing (010 V6 plays.py).
- **Prevention rule:** One live dribble per possession: playkit.ball_rules() merge_dribbles; no two-hand hold between dribbles of the same player.
- **Detector:** `template/learn/tools/learn_qa_v3.py` B-DOUBLE-DRIBBLE
- **Test:** `template/learn/tools/tests/test_regression_ball_tactics.py::test_err_ball_double_dribble_010`
- **Detector limits:** Ball-event level only (dribble flags). A 3D pocket key that holds the ball inside a dribble is caught by ballhandling_audit POCKET, not here. Holds < 0.15 s are treated as a crossover pocket.
- **Validation:** VALIDATED_AUTO (regression + existing DoubleDribble tests); 010 V6 fixed by its thread
- **Evidence:** E2AL-010_221_PRESS/V6/ENTREGA_V6.md (owner review 20 Dec, row "5:42 dobles"); commit fxzuuy "continuous dribble in the contain play (5:42 double dribble)"; E2A_LEARN_V004_MASTER_REPORT.md §4 (11 posibles dobles)

### ERR-BALL-CARRY · Moving with the ball without dribbling (carry / travel)

- **What:** A player covers metres with the ball in his hands without dribbling (FIBA art. 25 travelling).
- **Root cause:** Track keeps moving during a non-dribble hold (catch in motion, rebound or set holder drifting) beyond the legal gather.
- **Affected:** E2AL-006 V4 1:17.0 c3-screen (O4 2.8 m, REVIEW); E2AL-003 V1 0:44 "avanza sin botar"; E2AL-012 rebounder caught mid-run
- **Fix:** Secure catch + dribble, or shorten the move (playkit no_catch_carry / no_carry).
- **Prevention rule:** <= 1.2 m with the ball after a catch in motion before pass/shot, <= 1.9 m before the first dribble (QUALITY_RULES 11); players must dribble when moving with the ball (owner).
- **Detector:** `template/learn/tools/learn_qa.py` B-CARRY
- **Test:** `template/learn/tools/tests/test_regression_ball_tactics.py::test_err_ball_carry_006`
- **Detector limits:** Body-centre track, not feet (0.25 m tolerance). The inbounder walking behind the end line is legal and reported as info only.
- **Validation:** VALIDATED_AUTO
- **Evidence:** E2A_LEARN_DEVELOPMENT_STATUS.md §2 table (006 V4 B-CARRY); template/learn/QUALITY_RULES.md table V1 + rule 11

### ERR-BALL-DRIBBLE-ON-CATCH · Dribble starts on the catch frame (ball escapes the hands)

- **What:** The receiver bounces the ball in the same frame he catches it; the ball touches the floor 0.25 s later behind a body that is still turning.
- **Root cause:** Generators started the dribble hold at the pass t1; layup() also braked a running receiver and inserted a 1 s bounce.
- **Affected:** E2AL-003 V1 0:44, 0:48, 2:18, 3:12
- **Fix:** playkit.secure_catches(): 0.3 s in both hands (chest pocket), then the dribble.
- **Prevention rule:** Nobody dribbles on the catch frame (QUALITY_RULES 1).
- **Detector:** `template/learn/tools/ballhandling_audit.py` CATCH
- **Test:** `template/learn/tools/tests/test_regression_ball_tactics.py::test_err_ball_dribble_on_catch_003`
- **Detector limits:** Exact-frame rule (|pass.t1 - dribble.from| < 1 ms); a dribble 1 frame later passes although the render may still look rushed.
- **Validation:** VALIDATED_AUTO
- **Evidence:** template/learn/QUALITY_RULES.md, "Errores encontrados en V1" rows 0:44/0:48/2:18 and rule 1

### ERR-BALL-LAYUP-STEPS · Too many steps from the gather to the layup

- **What:** A running catch becomes a layup with more ground than gather + 2 steps.
- **Root cause:** layup() targets ignored the legal gather distance.
- **Affected:** E2AL-003 V1 3:12 (uncontrolled catch and layup)
- **Fix:** Catch -> take-off <= 2.4 m without a dribble, keep the runner speed (secure_catch layup curve).
- **Prevention rule:** Catch in motion -> layup: gather + 2 steps (QUALITY_RULES 2, FIBA 25.2).
- **Detector:** `template/learn/tools/learn_qa_v3.py` B-TRAVEL
- **Test:** `template/learn/tools/tests/test_learn_qa_v3.py::Travel::test_layup_too_many_steps`
- **Detector limits:** Body-centre track; step count is inferred from distance (3.4 m), not from foot contacts.
- **Validation:** VALIDATED_AUTO (existing test)
- **Evidence:** template/learn/QUALITY_RULES.md rules 2-3

### ERR-BALL-PASS-THROUGH-BODY · Pass through a body (teammate, screener or defender)

- **What:** A bounce/chest pass crosses a player; a taught "forced pass" shows the ball going through the defender.
- **Root cause:** Straight pass line drawn through a crowded area; no lane check at generation.
- **Affected:** E2AL-003 V1 2:54 (bounce pass through the screener); E2AL-008 V4 QC (6 NEAR checked)
- **Fix:** Lob (style overhead, arc 3.0-3.4) or move the player; a forced pass is an interception (defender receives).
- **Prevention rule:** No pass crosses a body (QUALITY_RULES 6/8); playkit clear_lanes.
- **Detector:** `template/learn/tools/learn_qa.py` B-PASS-BODY
- **Test:** `template/learn/tools/tests/test_learn_qa_v3.py::Refinements::test_pass_body_mid_flight`
- **Detector limits:** 2D distance at mid-flight; the real 3D contact check is ball_contact_audit.mts (tsx, v33 engine), not in pytest.
- **Validation:** VALIDATED_AUTO (2D); 3D needs ball_contact_audit.mts
- **Evidence:** template/learn/QUALITY_RULES.md table row 2:54 + rules 6/8; E2AL-008_ATTACK_3-2_ZONE/V4/ENTREGA_V4.md QC

### ERR-BALL-FLOAT · Floating ball (rebound or pass hangs in the air, never reaches the hands)

- **What:** The rebound floats 1.3 s above the board and the ball jumps to hands 1 m away.
- **Root cause:** Engine allows only one jump per player: if the rebounder also does the layup, the rebound jump is lost and the ball snaps.
- **Affected:** E2AL-013 V4 5:40 / 5:42 (Mistake #5 "No box-out")
- **Fix:** Ball leaves the rim in ~0.9 s, the 5 jumps and catches it at the apex with two hands (013 V5).
- **Prevention rule:** A rebound is mostly vertical (1-1.6 s); every ball segment has an owner; one jump per player per play (engine limit).
- **Detector:** `template/learn/tools/learn_qa_v3.py` B-FLOAT
- **Test:** `template/learn/tools/tests/test_learn_qa_v3.py::Float::test_floating_rebound`
- **Detector limits:** Horizontal ball speed only; the hand-ball distance at the catch needs ballgrip_audit.mts (3D).
- **Validation:** VALIDATED_AUTO
- **Evidence:** E2AL-013_1-3-1_ZONE_DEFENSE/V5/ENTREGA_V5.md §1 "Balón"; commit nlyv8d "Mistake #5 rebound rebuilt"

### ERR-BALL-SNAP-TO-HANDS · Ball snaps into the hands / ball through the torso on a catch

- **What:** Hands 1 m from the ball, then the ball jumps to them; or the ball passes through the torso on catches.
- **Root cause:** Catch pose and ball path are solved separately in the v33 engine.
- **Affected:** E2AL-013 V4 rebound; Reels (memory 12 §2: ball through the torso on catches)
- **Fix:** catchV2 (+ catchV2: 2 over-shoulder); ball caught at the apex.
- **Prevention rule:** ballgrip_audit.mts 0 LOOSE/SNAP; qc-realism-v33 ball-body 0.
- **Detector:** `template/learn/tools/ballgrip_audit.mts` SNAP/LOOSE
- **Test:** none (DETECTOR_EXISTS_3D (not in suite))
- **Detector limits:** 3D only (tsx + v33 engine); not runnable in the pytest suite.
- **Validation:** DETECTOR_EXISTS_3D (not in suite)
- **Evidence:** E2AL-013_1-3-1_ZONE_DEFENSE/V5/ENTREGA_V5.md §1; docs/e2a-video-memory/12-lessons-rejected.md §2

### ERR-BALL-PASS-APEX · Passes too high / floating lobs (SYS-2)

- **What:** Lobs with 4.4 m apex or slow chest passes read as floating balls.
- **Root cause:** No apex cap in the pass generator.
- **Affected:** E2AL-055 V1 (p2 lob 4.44 m); E2AL-048 V1 06-nohelp, 09-m4-bad; E2AL-012 V2 skip
- **Fix:** playkit pass_tmax() cap: chest <= 2.4 m, skip/kick ~0.95 s (apex 3.36 m), max 3.4 m.
- **Prevention rule:** SYS-2 pass apex cap; pass_apex_audit.mts <= 3.4 m.
- **Detector:** `template/learn/tools/learn_qa.py` B-PASS-SLOW
- **Test:** `template/learn/tools/tests/test_regression_ball_tactics.py::test_err_ball_pass_slow_floating`
- **Detector limits:** 2D proxy (pass speed); the real apex is measured by pass_apex_audit.mts (3D).
- **Validation:** VALIDATED_AUTO (proxy)
- **Evidence:** E2AL-055 V2 commit 49m3xk "SYS-2 pass cap (p2 lob 4.44 -> 2.77 m)"; E2AL-048_DENIAL_AND_TOP_LOCK/V2/CHANGES_V2.md C-048-2; commit vzmecj "SYS-2 skip/kick 0.95 s (apex 3.36 m)"

### ERR-BALL-RUN-BEFORE-PASS · Passer starts the cut before releasing the pass

- **What:** The cut after the pass starts before the release (looks like travelling).
- **Root cause:** Cut start keyed to the pass t0 minus lead time.
- **Affected:** E2AL-006 p1 (QUALITY_RULES 13)
- **Fix:** The cut starts at the release.
- **Prevention rule:** Pass, then run (QUALITY_RULES 13).
- **Detector:** `tools/learn_knowledge/detectors.py` K-PASS-THEN-RUN
- **Test:** `template/learn/tools/tests/test_regression_ball_tactics.py::test_err_ball_run_before_pass_006`
- **Detector limits:** Info/coach: passes on the move after a legal gather are fine; only flags a set holder already running >= 2.5 m/s before release.
- **Validation:** VALIDATED_AUTO (new detector)
- **Evidence:** template/learn/QUALITY_RULES.md rule 13

### ERR-RULE-3SEC · Offensive 3-second violation on screen

- **What:** An attacker stays >= 3 s in the lane with front-court control in a lesson that does not teach it (FIBA art. 26).
- **Root cause:** Rollers / screeners / cutters parked in the lane; screens set inside the lane.
- **Affected:** E2AL-004 V6 level-good 2:41.8 / 2:46.2 (O5 3.1 s); E2AL-048 V1 C-048-1 (O2 5.28 s, O5 3.69 s); E2AL-017 V1 driver; 707 T-3SEC in V1 props -> 23 in V2
- **Fix:** Relocate to the dunker spot outside the lane (004 V7: 3.1 -> 2.25 s); screens outside the lane (048 V2).
- **Prevention rule:** SYS-1 three_sec_audit (2.8 s target, foot margin) before render; nobody > 3.05 s with front-court control.
- **Detector:** `template/learn/tools/learn_qa.py` T-3SEC
- **Test:** `template/learn/tools/tests/test_regression_ball_tactics.py::test_err_rule_3sec_004`
- **Detector limits:** Body centre + 0.30 m edge margin (feet not modelled); visibility on screen computed from the shot remap.
- **Validation:** VALIDATED_AUTO; 004 V7 PENDING_HUMAN_REVIEW
- **Evidence:** E2AL-004_PNR_DEFENSIVE_COVERAGES/V7/ENTREGA_V7.md; E2AL-048_DENIAL_AND_TOP_LOCK/V2/CHANGES_V2.md; qa/V2_146_CLASSIFIED.md (2 critical T-3SEC)

### ERR-RULE-SHOOTER-NOT-READY · Shooter catches with his back to the rim and shoots turning / running

- **What:** The pop shooter arrives after the pass running outward (-150 deg) and shoots while turning.
- **Root cause:** Shooter reached his spot after the pass.
- **Affected:** E2AL-003 V1 2:26; E2AL-001 V2 high post "catches facing the basket" (CORRECTION_TRACKER 001-03)
- **Fix:** Arrive set before the pass; shotready action (face the rim) 0.3 s before the catch.
- **Prevention rule:** QUALITY_RULES 5: the catch-and-shoot shooter arrives stopped, facing the rim.
- **Detector:** `template/learn/tools/learn_qa_v3.py` B-SHOT-RUN
- **Test:** `template/learn/tools/tests/test_learn_qa_v3.py::ShotRun::test_running_shot`
- **Detector limits:** Speed at release only; facing direction is not checked in 2D.
- **Validation:** VALIDATED_AUTO (existing test)
- **Evidence:** template/learn/QUALITY_RULES.md row 2:26 + rule 5; E2A_LEARN_CORRECTIONS_BATCH_01/CORRECTION_TRACKER.csv 001-03

## animation

### ERR-ANIM-LEGS-LUNGE · Legs: lunge / fall / spin (planted foot ~1 m behind the hips)

- **What:** Players sink to their knees, spin 130-180 deg or drag a foot on starts, stops and defensive slides.
- **Root cause:** V3.3 step engine computed cadence from instantaneous speed: few steps on start/brake, planted foot far behind the pelvis; no pivot of the planted foot; no reach check around jumps.
- **Affected:** E2AL-006 V3; E2AL-008 V3 (O5 2:00/2:05/3:36/4:58/5:39); E2AL-011 V3; E2AL-014 V4 (D2/D4); E2AL-015 V2; E2AL-051 V2 (O5 2:41); E2AL-052 V3; E2AL-053 V2; E2AL-055 V2; E2AL-056 V2; E2AL-059 V2
- **Fix:** Engine flag v33legs (+ v33legsJump/v33legsReach for rebounds) on EVERY play of the episode, not only the reported scene.
- **Prevention rule:** Every v33 play has v33legs; leg_audit33.mts report (0 FALL/SPIN/KNEEIN) attached before render.
- **Detector:** `tools/learn_knowledge/detectors.py` K-LEGS-FLAG
- **Test:** `template/learn/tools/tests/test_regression_edit_audio.py::test_err_anim_legs_flag_008`
- **Detector limits:** Checks the prevention flag only. The geometry check is leg_audit33.mts (3D, tsx) which is not in pytest. 41 of 60 current props have NO v33legs play.
- **Validation:** VALIDATED_AUTO (flag lint); geometry PENDING_HUMAN_REVIEW per episode
- **Evidence:** E2AL-008_ATTACK_3-2_ZONE/V4/ENTREGA_V4.md §1; E2AL-014_ATTACK_1-3-1_ZONE/V5/ENTREGA_V5.md §1 (286 -> 159 defects); E2AL-052_DEFENSIVE_REBOUNDING/V4/ENTREGA_V4.md (causa real); E2AL-053/V3/CHANGES_V3.md; commit xjc5hv "E2AL-006 V4 (owner review 16 Dec, legs): opt-in engine flag v33legs"

### ERR-ANIM-STANCE-SHUFFLE · Defenders rock in place ("alive shuffle") after arriving

- **What:** Arrived defenders sway 0.4 m every 0.5 s instead of holding a stable stance.
- **Root cause:** Default "alive" stance shuffle in the press/man kits.
- **Affected:** E2AL-011 V3 (3:40, 4:00, 5:33, 5:38, all scenes); E2AL-055 V2 (4:03-4:07, 5:02, 5:10)
- **Fix:** No stance shuffle; stable stance with a light weight shift (0.12 m every 1.4 s).
- **Prevention rule:** Defenders stand still in stance on arrival (owner 20 Dec).
- **Detector:** `tools/learn_knowledge/detectors.py` K-STANCE-SHUFFLE
- **Test:** `template/learn/tools/tests/test_regression_ball_tactics.py::test_err_anim_stance_shuffle_011`
- **Detector limits:** 2D track oscillation (>= 1.3 m back-and-forth in 2 s, <= 0.35 m net, >= 3 reversals). A sway coded only as a 3D pose (not in the track) is invisible. Sweep of the 60 current props: concentrated in press videos (006, 019, 026, 046, 049, 054...).
- **Validation:** VALIDATED_AUTO (new detector); 011 V4 = 0 findings
- **Evidence:** E2AL-011_BREAKING_221_PRESS/V4/ENTREGA_V4.md correction 2; E2AL-055_PRESS_BREAK_INBOUNDER/V4/ENTREGA_V4.md §1

### ERR-ANIM-BODIES-OVERLAP · Players run through each other / through a screener

- **What:** An attacker crosses through a defender; a defender goes through a screener instead of around it.
- **Root cause:** Straight routes without body avoidance; screens without a physical body.
- **Affected:** E2AL-013 V4 Mistake #5 (O5 through X5); E2AL-022 (screenkit introduced); E2AL-056 V4 fake hand-off (min distance > 1 m)
- **Fix:** Re-route; screenkit physical bodies (route around the screener, slowed, never through).
- **Prevention rule:** No body overlap < 0.42 m between opponents (QUALITY_RULES 19).
- **Detector:** `template/learn/tools/learn_qa.py` A-OVERLAP
- **Test:** `template/learn/tools/tests/test_regression_ball_tactics.py::test_err_anim_bodies_overlap_013`
- **Detector limits:** Centre distance in 2D; limbs not modelled.
- **Validation:** VALIDATED_AUTO
- **Evidence:** E2AL-013_1-3-1_ZONE_DEFENSE/V5/ENTREGA_V5.md §1; template/learn/QUALITY_RULES.md rule 19; E2AL-017_READ_AND_REACT/V3/CHANGES_V3.md (X2 a physical body)

### ERR-ANIM-OUT-OF-COURT · Player runs behind the backboard / out of the useful court

- **What:** Attacker 5 ran behind the board, under the rim, outside the court.
- **Root cause:** Route through the area behind the baseline.
- **Affected:** E2AL-013 V4 5:40
- **Fix:** Two steps forward to the block.
- **Prevention rule:** Off-ball players stay in bounds (except the inbounder).
- **Detector:** `template/learn/tools/learn_qa.py` A-OOB
- **Test:** `template/learn/tools/tests/test_regression_ball_tactics.py::test_err_anim_run_behind_board_013`
- **Detector limits:** 0.6 m margin; former inbounders reported as info.
- **Validation:** VALIDATED_AUTO
- **Evidence:** E2AL-013_1-3-1_ZONE_DEFENSE/V5/ENTREGA_V5.md §1

### ERR-ANIM-ACCEL-SPIKE · Kinematic spikes: direction reversal at running speed

- **What:** A player reverses in 0.25 s at 5 m/s (44 m/s^2), a visible jerk.
- **Root cause:** Via points too close in the track.
- **Affected:** E2AL-007 V4 X5 0:09.4 / 1:34.2; 12 minor + 11 improvement A-ACCEL in V2.1
- **Fix:** Smooth the route (fewer via points, minimum-jerk runs).
- **Prevention rule:** <= 18 m/s^2 sustained 0.2 s (calibrated on 007 V4).
- **Detector:** `template/learn/tools/learn_qa.py` A-ACCEL / A-TURN
- **Test:** `template/learn/tools/tests/test_regression_ball_tactics.py::test_err_anim_reversal_spike_007`
- **Detector limits:** 2D; the 3D turnSteps may soften it (confirm with motion_audit33).
- **Validation:** VALIDATED_AUTO
- **Evidence:** qa/V2_146_CLASSIFIED.md (A-ACCEL/A-TURN rows of E2AL-007); docs/e2a-video-memory/12-lessons-rejected.md (many via points around screens)

### ERR-ANIM-RUN-FACING · Runs facing the travel direction instead of the ball (180 deg turns on slides)

- **What:** Zone slides compiled as braking runs that face the path (130-180 deg turns); sell-down done with a 180 deg turn.
- **Root cause:** V3.3 compiled short defensive slides as runs.
- **Affected:** E2AL-014 V4 (D2/D4 1:15 ...); E2AL-056 V2 0:38 sell down (O2); E2AL-011 V3 retreats
- **Fix:** v33legs defensive shuffle facing the ball; retreat_face; backpedal steps.
- **Prevention rule:** Defensive slides face the ball; retreats face the run (v33legs).
- **Detector:** `template/learn/tools/leg_audit33.mts` SPIN / TWIST
- **Test:** none (DETECTOR_EXISTS_3D (not in suite))
- **Detector limits:** Facing is a 3D pose property: leg_audit33.mts needs tsx + the v33 engine and is not in the pytest suite; learn_qa A-BACKWARDS only sees 2D facing actions.
- **Validation:** DETECTOR_EXISTS_3D (not in suite)
- **Evidence:** E2AL-014_ATTACK_1-3-1_ZONE/V5/ENTREGA_V5.md §1 (causa común); E2AL-056_DEFENDING_DHO/V4/ENTREGA_V4.md correction 1; E2AL-011_BREAKING_221_PRESS/V4/ENTREGA_V4.md (retreat_face)

### ERR-ANIM-FOOT-SLIDE · Foot slide / skating feet

- **What:** Planted feet slide 125-167 mm per frame.
- **Root cause:** Planted ankle not locked.
- **Affected:** Reels before 18 Nov; residual 1-3 frame slides in 014/052/055/056 V*
- **Fix:** Global planted-ankle fix (18 Nov); V3.3 compiler 55.7 -> 1.4 cm.
- **Prevention rule:** leg_audit33 SLIDE residual only 1-3 frames.
- **Detector:** `template/learn/tools/learn_qa_v3.py` A-FOOT-SLIDE
- **Test:** `template/learn/tools/tests/test_learn_qa_v3.py::FootSlide::test_creep`
- **Detector limits:** 2D creep proxy, low confidence; real feet need leg_audit33.mts.
- **Validation:** PARTIAL
- **Evidence:** docs/e2a-video-memory/12-lessons-rejected.md §2 (foot slide 125-167 mm/frame); E2AL-055 V4 / 056 V4 ENTREGA (residual slides)

## tactics

### ERR-TACT-CORNER-EMPTY · Corner left empty on penetration

- **What:** On a drive the corner player leaves (or "holds his spot" wrongly) and nobody refills; "a corner never stays empty".
- **Root cause:** Off-ball movement scripted per player without the team spacing rule.
- **Affected:** E2AL-015 V2 0:22, 3:53, 4:04, 5:06, 5:46
- **Fix:** Corner stays when staying is right; when it leaves, the wing drops and fills it (015 V3).
- **Prevention rule:** Corners stay occupied; off-ball players adjust on drives (owner 20 Dec, COMMON.md).
- **Detector:** `tools/learn_knowledge/detectors.py` K-CORNER-EMPTY
- **Test:** `template/learn/tools/tests/test_regression_ball_tactics.py::test_err_tact_corner_empty_015`
- **Detector limits:** Drives detected from dribble holds (>= 2 m closer to the rim); corner box |x| >= 5 m, y <= 3 m; 0.8 s refill grace. Coach judgement: a taught mistake may empty the corner on purpose.
- **Validation:** VALIDATED_AUTO (new detector)
- **Evidence:** E2AL-015_OFF_BALL_MOVEMENT/V3/ENTREGA_V3.md items 3, 6, 7, 8, 9; commit co3t5b "off-ball rules on penetration"

### ERR-TACT-CUT-DRIVER-PATH · Cut takes the driver's path (baseline cut on a baseline drive)

- **What:** A cutter runs into the lane the driver is attacking.
- **Root cause:** Cut chosen without reading the drive direction.
- **Affected:** E2AL-015 V2 4:04 (baseline drive + baseline cut)
- **Fix:** The corner rises into the middle behind the helper; A3 fills the corner (015 V3).
- **Prevention rule:** Cuts never take the driver's path; baseline vs middle drive look different.
- **Detector:** `tools/learn_knowledge/detectors.py` K-CUT-DRIVER-PATH
- **Test:** `template/learn/tools/tests/test_regression_ball_tactics.py::test_err_tact_cut_driver_path_015`
- **Detector limits:** Cutter >= 2.5 m/s within 1.4 m ahead of the driver's remaining path; screens excused.
- **Validation:** VALIDATED_AUTO (new detector)
- **Evidence:** E2AL-015_OFF_BALL_MOVEMENT/V3/ENTREGA_V3.md item 7

### ERR-TACT-DRIVE-STATIC · Off-ball players static on a drive

- **What:** On a middle drive the weak-side wing stays static.
- **Root cause:** Off-ball tracks frozen during the drive.
- **Affected:** E2AL-015 V2 global (item 10)
- **Fix:** Weak-side wing slides up behind the drive.
- **Prevention rule:** Off-ball players adjust on drives.
- **Detector:** `tools/learn_knowledge/detectors.py` K-DRIVE-STATIC
- **Test:** `template/learn/tools/tests/test_regression_ball_tactics.py::test_err_tact_drive_static_015`
- **Detector limits:** Info only when NOBODY moves >= 0.5 m (corners staying is correct, so a partial static is not flagged).
- **Validation:** VALIDATED_AUTO (new detector)
- **Evidence:** E2AL-015_OFF_BALL_MOVEMENT/V3/ENTREGA_V3.md item 10

### ERR-TACT-SHORT-CORNER · Short-corner rotation: the corner defender leaves his shooter

- **What:** On a corner -> short corner pass the ball-side low/corner defender leaves the corner shooter to play the receiver.
- **Root cause:** Zone kit rule R_SHORT assigned the receiver to the low defender.
- **Affected:** E2AL-057 V2 2:18; E2AL-012 V3 6:55 (possession 2); E2AL-014 V4 2:15 (short corner shown as open)
- **Fix:** The middle plays the ball, the low stays in the corner, the rim is never empty (057 V3); X4 out / X3 rim / X5 stays (012 V4).
- **Prevention rule:** On a pass to the short corner, the defender of a same-side corner shooter never leaves him.
- **Detector:** `tools/learn_knowledge/detectors.py` K-SHORT-CORNER
- **Test:** `template/learn/tools/tests/test_regression_ball_tactics.py::test_err_tact_short_corner_057`
- **Detector limits:** Short-corner box |x| 2.45-5.6 m, y <= 2.6 m; corner shooter |x| >= 5.8; "open" = nearest defender > 2.5 m 0.5 s after the catch.
- **Validation:** VALIDATED_AUTO (new detector)
- **Evidence:** E2AL-057_2-1-2_ZONE_DEFENSE/V3/CHANGES_V3.md; E2AL-012_3-2_ZONE_DEFENSE/V4/ENTREGA_V4.md §2; E2AL-014_ATTACK_1-3-1_ZONE/V5/ENTREGA_V5.md §3

### ERR-TACT-LOWMAN-LATE · Help waits under the rim (low man too late)

- **What:** The help meets the driver at the rim instead of before the restricted area.
- **Root cause:** Help keyed to the driver arriving.
- **Affected:** E2AL-009 V5 2:00 "Help too late", 2:15, 3:04
- **Fix:** Low man reads early and stops the ball before the restricted area (009 V6).
- **Prevention rule:** The main help on any penetration is the low man, before the restricted area.
- **Detector:** `tools/learn_knowledge/detectors.py` K-HELP-LATE
- **Test:** `template/learn/tools/tests/test_regression_ball_tactics.py::test_err_tact_lowman_late_009`
- **Detector limits:** First non-own defender within 1.3 m of the driver; needs `guards` assignments for "own".
- **Validation:** VALIDATED_AUTO (new detector)
- **Evidence:** E2AL-009_HELP_DEFENSE_ROTATIONS/V6/ENTREGA_V6.md items 2-3; origin/claude/project-thread-3kyk5w template/learn/tools/help_audit.py (episode tool)

### ERR-TACT-HELP-COMMIT · Gap defender commits and abandons the nearest pass

- **What:** The nearest (gap) defender fully helps ("COMMIT") and leaves the one-pass-away shooter open.
- **Root cause:** Help assigned to the closest defender.
- **Affected:** E2AL-009 V5 1:47 "COMMIT", 4:44, 5:12
- **Fix:** Gap defender only stunts and recovers (stunt <= 2.6 m from his man at the pass).
- **Prevention rule:** Stunt and recover; never give up the nearest pass.
- **Detector:** `tools/learn_knowledge/detectors.py` K-HELP-COMMIT
- **Test:** `template/learn/tools/tests/test_regression_ball_tactics.py::test_err_tact_help_commit_009`
- **Detector limits:** Kick-out from a detected drive; flags only when nobody else covers the receiver at the catch (rotation accepted). Needs `guards`.
- **Validation:** VALIDATED_AUTO (new detector)
- **Evidence:** E2AL-009_HELP_DEFENSE_ROTATIONS/V6/ENTREGA_V6.md items 1, 6, 9

### ERR-TACT-XOUT · X-out / rotation after help done wrong

- **What:** After the low man helps: the high defender must go to the corner, the beaten defender to the open wing, the low man stays with the driver (no second effort).
- **Root cause:** Rotations improvised per play.
- **Affected:** E2AL-009 V5 X-out (item 5); E2AL-012 V3 high post drive read (V4: wing helps, X-out)
- **Fix:** 009 V6 single help system + variant (4:21); 012 V4 X1 X-out.
- **Prevention rule:** X-out: low man stays, high to the corner, beaten to the wing.
- **Detector:** `template/learn/tools/help_audit.py` help_audit 30/30 (branch origin/claude/project-thread-3kyk5w)
- **Test:** none (DETECTOR_ON_EPISODE_BRANCH)
- **Detector limits:** Exists only on the 009 episode branch (not in the integration branch); not runnable here. Candidate for porting into learn_qa (see report).
- **Validation:** DETECTOR_ON_EPISODE_BRANCH
- **Evidence:** E2AL-009_HELP_DEFENSE_ROTATIONS/V6/ENTREGA_V6.md item 5 + Comprobaciones; E2AL-012_3-2_ZONE_DEFENSE/V4/ENTREGA_V4.md §1

### ERR-TACT-NOT-GOAL-SIDE · Recovery / switch ends on the wrong side of the attacker

- **What:** After a switch or chase the defender ends behind the attacker, outside, instead of between him and the rim.
- **Root cause:** Defender routes copied the attacker's path.
- **Affected:** E2AL-060 V3 0:27 (X5); E2AL-056 V2 1:02/1:16 chase over (D2); E2AL-054 V2 D3 ahead of O3 (pass over the top); E2AL-012 V3 high post (X1 must be rim side)
- **Fix:** X5 slides inside the cut and ends 1.15 m goal side (060 V4); chase straight to the goal side (056 V4); gap_help goal side (054 V3).
- **Prevention rule:** Recover to the goal side: between your man and the rim.
- **Detector:** `tools/learn_knowledge/detectors.py` K-NOT-GOAL-SIDE
- **Test:** `template/learn/tools/tests/test_regression_ball_tactics.py::test_err_tact_not_goal_side_060`
- **Detector limits:** Last frame only, `guards` pairs within 9 m of the rim; info/coach (denial and fronting are legitimate exceptions).
- **Validation:** VALIDATED_AUTO (new detector)
- **Evidence:** E2AL-060_SCRAM_SWITCH_MISMATCH_DEFENSE/V4/ENTREGA_V4.md §1; E2AL-056_DEFENDING_DHO/V4/ENTREGA_V4.md item 2; E2AL-054_FULL_COURT_MAN_PRESS/V3/CHANGES_V3.md item 1; E2AL-012_3-2_ZONE_DEFENSE/V4/ENTREGA_V4.md §1

### ERR-TACT-3V2-SPACING · 3 v 2 spacing: both helpers outside in similar spots

- **What:** In the advantage both off-ball attackers stand in similar outside positions; the five cuts away from the rim.
- **Root cause:** Transition kit spread the wings without an inside threat.
- **Affected:** E2AL-019 V2 4:22 (+ ch8, ch9); E2AL-011 V3 3:29 and possession 1; E2AL-059 V2 2:51 (defender arrived before the pass)
- **Fix:** Ball attacks the middle, one wide in the corner, one near the rim (low block, outside the lane).
- **Prevention rule:** 3 v 2 = outside threat + inside threat + ball threat.
- **Detector:** `tools/learn_knowledge/detectors.py` K-3V2-SPACING
- **Test:** `template/learn/tools/tests/test_regression_ball_tactics.py::test_err_tact_3v2_spacing_019`
- **Detector limits:** Only plays with exactly 3 O and 2 X; evaluated at the first pass or when the ball is within 6 m of the rim.
- **Validation:** VALIDATED_AUTO (new detector)
- **Evidence:** E2AL-019_BREAKING_MAN_PRESS/V3/ENTREGA_V3.md; E2AL-011_BREAKING_221_PRESS/V4/ENTREGA_V4.md corrections 1 and 5; E2AL-059_PRESS_INTO_HALFCOURT/V3/ENTREGA_V3.md §1

### ERR-TACT-SAME-SPOT · Two attackers on the same spot (post must be high at the elbow)

- **What:** Post and runner share the same baseline spot; one defender guards both.
- **Root cause:** Spacing template without separation check.
- **Affected:** E2AL-051 V2 2:21 / 4:11 / 4:55; E2AL-003 V1 2:54 crowded lane
- **Fix:** O5 high at the elbow, runner in the short corner (051 V3).
- **Prevention rule:** Attackers >= 2 m apart outside screens/hand-offs (spacing_audit CLOSE).
- **Detector:** `template/learn/tools/spacing_audit.py` CLOSE
- **Test:** `template/learn/tools/tests/test_regression_ball_tactics.py::test_err_tact_same_spot_051`
- **Detector limits:** Fixed 2.0 m / 0.3 s; screens excused by action windows.
- **Validation:** VALIDATED_AUTO
- **Evidence:** E2AL-051_ATTACK_122_ZONE/V3/ENTREGA_V3.md change 2; template/learn/QUALITY_RULES.md rule 7

### ERR-TACT-SCREENER-OPENS-WRONG · After the screen the screener opens toward the drive

- **What:** Screener pops to where the ball attacks, killing the space.
- **Root cause:** Pop direction fixed in the kit.
- **Affected:** E2AL-054 V2 (c6-over, c6-switch, m7, g2); E2AL-055 V3 inbounder after the screen
- **Fix:** Screener opens AWAY from the drive, to the open side (054 V3, 055 V4).
- **Prevention rule:** The screener opens to the side the ball leaves.
- **Detector:** `template/learn/tools/spacing_audit.py` CLOSE
- **Test:** `template/learn/tools/tests/test_regression_ball_tactics.py::test_err_tact_same_spot_051`
- **Detector limits:** Shared proxy test (CLOSE distance); the direction rule itself is not detected automatically.
- **Validation:** PARTIAL (proxy)
- **Evidence:** E2AL-054_FULL_COURT_MAN_PRESS/V3/CHANGES_V3.md item 2; E2AL-055_PRESS_BREAK_INBOUNDER/V4/ENTREGA_V4.md §2

### ERR-TACT-DRIVE-NO-HELP · Drive with nobody between ball and rim

- **What:** A penetration reaches the rim with no defender in the ball-rim corridor.
- **Root cause:** Help defenders not scripted.
- **Affected:** E2AL-009 V5 4:59 (low man does not jump, reused render); E2AL-050 V2 3:52 drop (roller alone)
- **Fix:** Help system (009 V6); drop_low (050 V3).
- **Prevention rule:** Every drive meets a help defender (T-DRIVE-HELP), unless it is the taught mistake.
- **Detector:** `template/learn/tools/learn_qa_v3.py` T-DRIVE-HELP
- **Test:** `template/learn/tools/tests/test_learn_qa_v3.py::DriveHelp::test_nobody_between_ball_and_rim`
- **Detector limits:** Corridor 1.3 m wide, 0.4 s; taught-mistake windows downgraded.
- **Validation:** VALIDATED_AUTO (existing test)
- **Evidence:** E2AL-009_HELP_DEFENSE_ROTATIONS/V6/ENTREGA_V6.md item 8; E2AL-050_HORNS_OFFENSE/V3/CHANGES_V3.md 3:52 DROP

### ERR-TACT-DROP-COVERAGE · Drop coverage leaves the roller open (big steps up)

- **What:** X5 drops then steps up to the ball handler; the roller rolls alone (nearest defender 3.5 m).
- **Root cause:** ball_screen kit moved the big to the arc.
- **Affected:** E2AL-050 V2 3:52 and 4:18
- **Fix:** drop_low: X5 stays between ball and roller; O1 pull-up is the window (050 V3).
- **Prevention rule:** In a drop the big protects the roll (<= 1.5 m, in the passing lane); state it as a play claim.
- **Detector:** `template/learn/tools/learn_qa.py` T-CLAIM-OPEN (claims of type open only)
- **Test:** none (NO_AUTOMATIC_TEST)
- **Detector limits:** learn_qa only checks "open" claims; a "covered" claim type does not exist yet (proposal in report).
- **Validation:** NO_AUTOMATIC_TEST
- **Evidence:** E2AL-050_HORNS_OFFENSE/V3/CHANGES_V3.md

### ERR-TACT-ZONE-DEPTH · Zone/matchup top defenders sink too low following cutters

- **What:** Top defenders follow cutters below y 4.6 instead of handing off and coming back up; back-line defender reacts late on the baseline screen.
- **Root cause:** Matchup kit followed cutters all the way.
- **Affected:** E2AL-053 V2 2:56, 3:30, ch10
- **Fix:** matchup.py top_floor opt-in; X5 reads the cut early (053 V3).
- **Prevention rule:** Top defenders hand off and go straight back up; read cuts early.
- **Detector:** `template/learn/tools/matchup_audit.py` per-kit
- **Test:** none (NO_AUTOMATIC_TEST (coach))
- **Detector limits:** Depth floor is episode-specific; needs coach review.
- **Validation:** NO_AUTOMATIC_TEST (coach)
- **Evidence:** E2AL-053_2-3_MATCHUP_ZONE/V3/CHANGES_V3.md items 2, 3, 7

### ERR-TACT-HANDOFF-MECHANICS · Hand-off mechanics (sell down, chase, switch, fake)

- **What:** Sell down with a 180 deg turn, chase over with loops through players, switch picked up from behind, fake without commitment.
- **Root cause:** DHO kit routes not tied to the receiver/passer gap.
- **Affected:** E2AL-056 V2 (0:38, 1:02, 1:16, 2:50); E2AL-047 V1 (handoff gap)
- **Fix:** 056 V4: sell down facing the ball, straight chase to goal side, early drop on the switch, X5 guesses on the fake.
- **Prevention rule:** Hand-off: passer and receiver within 1.5 m at the exchange; defenders take the gap, never a loop.
- **Detector:** `template/learn/tools/learn_qa_v3.py` B-RECEIVE
- **Test:** `template/learn/tools/tests/test_learn_qa_v3.py::Receive::test_handoff_far`
- **Detector limits:** Only the exchange distance; defender routes need coach review.
- **Validation:** PARTIAL
- **Evidence:** E2AL-056_DEFENDING_DHO/V4/ENTREGA_V4.md; commit f9tco4 "handoffs: sell down facing the ball, chase-over direct recovery..."

### ERR-TACT-SCREEN-NO-ADVANTAGE · Screens that do not create a credible advantage (moving screen / no body)

- **What:** Screener still moving at contact or defender untouched by the screen.
- **Root cause:** Screen actions without a set time.
- **Affected:** E2AL-017 V3 (legal stationary screen required); E2AL-022 screenkit; 13 T-SCREEN-MARK FP in V2.1
- **Fix:** screenkit: set before contact, physical body.
- **Prevention rule:** Screens are legal (set) and create a visible advantage (owner).
- **Detector:** `template/learn/tools/learn_qa_v3.py` A-MOVING-SCREEN
- **Test:** `template/learn/tools/tests/test_learn_qa_v3.py::MovingScreen::test_moving_screen`
- **Detector limits:** Screener speed at contact only; the advantage itself is coach judgement.
- **Validation:** PARTIAL
- **Evidence:** E2AL-017_READ_AND_REACT/V3/CHANGES_V3.md; template/learn/QUALITY_RULES.md rule 19

### ERR-TACT-DEFENDER-EARLY · Rotating defender arrives before the pass (rotation makes no sense)

- **What:** D3 from the press arrives before the pass next to the receiver, so D5 stepping out is meaningless.
- **Root cause:** Trailers not kept behind the ball line.
- **Affected:** E2AL-059 V2 2:51 (+06-speed, possession 3)
- **Fix:** Beaten trap defenders return as trailers behind the ball line (059 V3).
- **Prevention rule:** Rotations happen after the ball moves; trailers stay behind the ball line.
- **Detector:** none
- **Test:** none (NO_AUTOMATIC_TEST (coach))
- **Detector limits:** Needs the teaching intent (which defender should be nearest at the catch).
- **Validation:** NO_AUTOMATIC_TEST (coach)
- **Evidence:** E2AL-059_PRESS_INTO_HALFCOURT/V3/ENTREGA_V3.md §1

## narration

### ERR-NARR-CONTRADICTS-PICTURE · Narration or graphic contradicts the picture

- **What:** "D five stops the ball" with the ring on D5 while D3 stops it; "HOLDS HIS SPOT" while he leaves; "THE HELP STOPS IT" on the wrong defender; 3v2 band on a trailing attacker.
- **Root cause:** Captions/rings keyed to script text instead of the play data.
- **Affected:** E2AL-010 V5 5:55 and ch8; E2AL-015 V2 0:22; E2AL-059 V2 3:30; E2AL-001 V2 2:09 (catch facing vs pivot)
- **Fix:** Word from the same take ("D three"), ring on X3 (010 V6); pins re-targeted (059 V3).
- **Prevention rule:** Narration must never contradict the picture (owner).
- **Detector:** `tools/learn_knowledge/detectors.py` K-SAY-RING
- **Test:** `template/learn/tools/tests/test_regression_edit_audio.py::test_err_narr_say_ring_010`
- **Detector limits:** Only "D/X + number" phrases vs ring/pin overlays of the same shot; free-text claims need a coach.
- **Validation:** VALIDATED_AUTO (narrow)
- **Evidence:** E2AL-010_221_PRESS/V6/ENTREGA_V6.md rows 5:55; E2AL-015_OFF_BALL_MOVEMENT/V3/ENTREGA_V3.md item 3; E2AL-059_PRESS_INTO_HALFCOURT/V3/ENTREGA_V3.md §3; CORRECTION_TRACKER.csv 001-03

### ERR-NARR-OVERSTATED · Overstated / absolute claims ("the only rotation", "cannot cover three")

- **What:** One variant presented as the rule; absolute impossibilities that are not true in every case.
- **Root cause:** Script written as rules instead of principles.
- **Affected:** E2AL-001 V2 0:36, 1:50, 3:09 (CORRECTION_TRACKER 001-01/02/04); E2AL-017 V3 ("option, not a rule")
- **Fix:** "A common version; coaches adjust the details"; "struggle to cover".
- **Prevention rule:** Teach principles and options; mark debatable points REVIEW_REQUIRED (coach).
- **Detector:** `tools/learn_knowledge/text_lint.py` K-ABSOLUTE
- **Test:** `template/learn/tools/tests/test_regression_edit_audio.py::test_err_narr_overstated_001`
- **Detector limits:** Keyword list, info only; "never" in owner rules ("the rim is never empty") is legitimate.
- **Validation:** VALIDATED_AUTO (lint)
- **Evidence:** E2A_LEARN_CORRECTIONS_BATCH_01/CORRECTION_TRACKER.csv rows 001-01, 001-02, 001-04; E2AL-017_READ_AND_REACT/V3/CHANGES_V3.md

### ERR-EDIT-MISTAKE-NO-FIX · Common mistake shown without its spoken fix / without THE RIGHT WAY

- **What:** A mistake with no voice or with no correct version after it; mistakes hard to identify without audio.
- **Root cause:** Verdict stamps and narration authored separately.
- **Affected:** E2AL-053 V2 4:40 (7 mistakes, fix not spoken); E2AL-003 V1 ch7 (small badge only); 35 MISTAKE-without-fix verdicts in 19 current props (sweep 21 Dec)
- **Fix:** Every mistake has a spoken fix under THE RIGHT WAY (053 V3); big MISTAKE #N / CORRECT EXECUTION stamps.
- **Prevention rule:** MISTAKE #N + THE RIGHT WAY, both narrated (QUALITY_RULES 9/16).
- **Detector:** `tools/learn_knowledge/detectors.py` K-MISTAKE-NO-FIX / K-MISTAKE-SILENT
- **Test:** `template/learn/tools/tests/test_regression_edit_audio.py::test_err_edit_mistake_no_fix_053`
- **Detector limits:** Verdict items only; a fix shown by caption without a verdict stamp is reported (may be acceptable by design).
- **Validation:** VALIDATED_AUTO (new detector)
- **Evidence:** E2AL-053_2-3_MATCHUP_ZONE/V3/CHANGES_V3.md item 4; template/learn/QUALITY_RULES.md rules 9, 16

### ERR-EDIT-SAME-ANIMATION · Mistake vs correct comparison uses the same (or a reused) animation

- **What:** The "mistake" and the "correct" clips are the same render, or a render reused from another idea.
- **Root cause:** Reuse of plays across shots.
- **Affected:** E2AL-009 V5 4:59 (reused render)
- **Fix:** Real error from the same situation (009 V6 new corner-drive pair).
- **Prevention rule:** Mistake/correct comparisons show a real error from the same situation (owner).
- **Detector:** `template/learn/tools/learn_qa_v3.py` E-REPEAT-PLAY
- **Test:** `template/learn/tools/tests/test_learn_qa_v3.py::RepeatPlay::test_same_animation_as_mistake_and_correct`
- **Detector limits:** Track identity within 0.08 m; a different play that teaches nothing different is not caught.
- **Validation:** VALIDATED_AUTO (existing test)
- **Evidence:** E2AL-009_HELP_DEFENSE_ROTATIONS/V6/ENTREGA_V6.md item 8; V005 session brief (COMMON) owner rules

### ERR-TEXT-XREF · Other videos cited by number ("In lesson sixteen", "E2AL-022")

- **What:** Narration/titles refer to other lessons by number, which changes with the catalog.
- **Root cause:** Script drafts used internal ids.
- **Affected:** E2AL-020 V1 line 1; E2AL-048 V1 play titles; E2AL-016 / 013 cross references
- **Fix:** Cut the words from the same take; cite by title (SYS-11).
- **Prevention rule:** SYS-11: cite other videos by TITLE, never by number.
- **Detector:** `tools/learn_knowledge/text_lint.py` K-XREF
- **Test:** `template/learn/tools/tests/test_regression_edit_audio.py::test_err_text_xref_sys11_020`
- **Detector limits:** Regex over script/captions/SRT.
- **Validation:** VALIDATED_AUTO (new lint)
- **Evidence:** commit 3q1iiv "SYS-11 cut 'In lesson sixteen,'"; E2AL-048_DENIAL_AND_TOP_LOCK/V2/CHANGES_V2.md SYS-11

### ERR-TEXT-SPELLING · UK spelling in captions/SRT (SYS-10 = US spelling)

- **What:** "defence", "memorise", "centre", "metres" in on-screen text.
- **Root cause:** Mixed spelling conventions.
- **Affected:** SYS-10 pass (017 V2 and others); current props: centre/metres in 019, 023, 030, 035, 037, 041, 045, 054, 055, 058 (sweep 21 Dec)
- **Fix:** US spelling in script, component and SRT.
- **Prevention rule:** SYS-10.
- **Detector:** `tools/learn_knowledge/text_lint.py` K-SPELLING
- **Test:** `template/learn/tools/tests/test_regression_edit_audio.py::test_err_text_us_spelling_sys10`
- **Detector limits:** Word list; data identifiers (e.g. "side": "defence") are not text and are not linted.
- **Validation:** VALIDATED_AUTO (new lint)
- **Evidence:** E2AL-017 V2 commit 4nm2wq "SYS-1..7,10"; docs/e2a-learn notes of 016/017 (SYS-10: US spelling)

## editing

### ERR-EDIT-FIX-NOT-PROPAGATED · Fix applied to one scene but not to every shot that reuses the play

- **What:** The same play appears in several chapters; a correction in one chapter leaves the error elsewhere.
- **Root cause:** Fixes scoped to the reported timestamp.
- **Affected:** E2AL-010 V6 (double dribble also in ch7, ch10); E2AL-013 V5 (ch3, ch8, Error #4); E2AL-059 V3 (06-speed, ch10); E2AL-008/014 legs (all plays)
- **Fix:** List every shot of the play (fix scope) and re-check them all.
- **Prevention rule:** Every fix lists its scope (all shots/plays) before re-render.
- **Detector:** `tools/learn_knowledge/detectors.py` K-REUSED-PLAY + fix_scope()
- **Test:** `template/learn/tools/tests/test_regression_edit_audio.py::test_err_edit_fix_not_propagated_010`
- **Detector limits:** Scope listing only (it cannot know the fix was applied).
- **Validation:** VALIDATED_AUTO
- **Evidence:** E2AL-010_221_PRESS/V6/ENTREGA_V6.md "(misma jugada)"; E2AL-013_1-3-1_ZONE_DEFENSE/V5/ENTREGA_V5.md "Coherencia"; E2AL-059_PRESS_INTO_HALFCOURT/V3/ENTREGA_V3.md §4

### ERR-EDIT-FREEZE-REMAP · Long frozen shot from a bad remap

- **What:** A 9.1 s frozen shot plus a 0.19 s flash.
- **Root cause:** Shot remap pointing past the end of the play.
- **Affected:** E2AL-056 V1 5:13.7 (commit 787f3c4c)
- **Fix:** Correct remap (056 V2).
- **Prevention rule:** Remap inside the play duration; freezes only where intended.
- **Detector:** `template/learn/tools/learn_qa.py` E-REMAP-BAD
- **Test:** `template/learn/tools/tests/test_learn_qa.py::Edit::test_remap_bad`
- **Detector limits:** Props level; intended freezes (FREEZE label) are info.
- **Validation:** VALIDATED_AUTO (existing test)
- **Evidence:** E2A_LEARN_DEVELOPMENT_STATUS.md §3 (056 V1 E-REMAP-BAD)

### ERR-EDIT-AV-LENGTH · Audio and video lengths differ (render cut short)

- **What:** -shortest on a stream copy cut the last video frames.
- **Root cause:** ffmpeg -shortest in final_v3.sh.
- **Affected:** E2AL-004 V3 era (final_v3.sh)
- **Fix:** No -shortest; mux audio without truncation.
- **Prevention rule:** Video and audio durations within 0.15 s; duration = props.
- **Detector:** `template/learn/tools/learn_qa.py` F-AV-LEN
- **Test:** `template/learn/tools/tests/test_regression_edit_audio.py::test_err_edit_av_length_shortest`
- **Detector limits:** Container stream durations.
- **Validation:** VALIDATED_AUTO
- **Evidence:** commit 4nm2wq "final_v3.sh: no -shortest (stream copy cut the last video frames)"

### ERR-EDIT-SILENCE-LONG · Long stretches without voice

- **What:** Silences > 2.9 s (visual standard) and 68 silences > 6 s in Learn; 9 s of music only during a game-speed play.
- **Root cause:** Game-speed replays without narration.
- **Affected:** 68 S-SILENCE > 6 s (V3 aggregate); E2AL-019 V3 4:53-5:03
- **Fix:** Owner policy pending for Learn (silence rule does not apply as in Reels).
- **Prevention rule:** Reels: no silence > ~2.9 s; Learn: report > 6 s for owner decision.
- **Detector:** `template/learn/tools/learn_qa_v3.py` S-SILENCE
- **Test:** `template/learn/tools/tests/test_learn_qa_v3.py::Silence::test_warn`
- **Detector limits:** Alignment gaps (props.words), not the audio.
- **Validation:** VALIDATED_AUTO; policy OWNER_DECISION_PENDING
- **Evidence:** E2A_LEARN_V004_MASTER_REPORT.md §4 and §7.3; E2AL-019_BREAKING_MAN_PRESS/V3/ENTREGA_V3.md

### ERR-EDIT-CAMERA-CUTS-PLAYERS · Camera frames cut players / corners (SYS-9)

- **What:** Zooms and panel shots cut corners or the outlet; camera through the backboard.
- **Root cause:** Camera chosen for spectacle, not for the tactic.
- **Affected:** E2AL-060 V2/V3 reverse-mismatch shot (corners cut); E2AL-016/019 outlet framing; Stagger V2 camera through the backboard (memory)
- **Fix:** Full-court camera / frame_fit; pitch 60 + basket/glass check.
- **Prevention rule:** frame-fit 0; one tactical camera per idea.
- **Detector:** `template/scripts/frame-fit.mts` frame-fit
- **Test:** none (DETECTOR_EXISTS_3D (not in suite))
- **Detector limits:** 3D camera projection (tsx); not in pytest.
- **Validation:** DETECTOR_EXISTS_3D (not in suite)
- **Evidence:** commit 659bfj "reverse-mismatch shot on the full-court camera (frame-fit: corners no longer cut)"; docs/e2a-video-memory/12-lessons-rejected.md §1-2

### ERR-EDIT-FLOOR-FLICKER · Floor graphics flicker

- **What:** Floor graphics blink between frames.
- **Root cause:** Merging several renders for floor graphics.
- **Affected:** Reels (memory 12 §1-2)
- **Fix:** activeKeys/stable, fin/fout 0, one clean render; splice only identical-shot cuts.
- **Prevention rule:** qc-floor-flicker.py 0 blinks after render.
- **Detector:** `template/scripts/qc-floor-flicker.py` blinks
- **Test:** none (DETECTOR_EXISTS (render stage))
- **Detector limits:** Needs the rendered MP4 frames.
- **Validation:** DETECTOR_EXISTS (render stage)
- **Evidence:** docs/e2a-video-memory/12-lessons-rejected.md §1-2; CLAUDE.md §5.8

## captions

### ERR-CAPTION-SHORT · Caption on screen too short to read (SYS-7)

- **What:** Captions shorter than words/3.3 + 0.6 s.
- **Root cause:** Captions anchored to speech with no reading-time hold.
- **Affected:** 55 S-CAP-SHORT in ~20 videos (V2.1); 32 still without room after SYS-7 (V004); E2AL-014 V5 two captions skipped (< 1.3 s); E2AL-008 V4 "ONE AT A TIME" 1.6 s
- **Fix:** sys7_captions.py extends up to the next caption; otherwise shorter text (editorial).
- **Prevention rule:** SYS-7 reading time in the generator.
- **Detector:** `template/learn/tools/learn_qa.py` S-CAP-SHORT
- **Test:** `template/learn/tools/tests/test_regression_edit_audio.py::test_err_caption_short_sys7`
- **Detector limits:** Word count only (not character width).
- **Validation:** VALIDATED_AUTO
- **Evidence:** qa/V2_146_CLASSIFIED.md (55 minor); E2AL-028/058 V* ENTREGA (SYS-7 tables); template/learn/tools/tests/test_sys7_captions.py

### ERR-CAPTION-OVERLAP · Captions / labels overlap each other

- **What:** Two captions or pins at the same position touch for ~1 s.
- **Root cause:** Independent timing of labels.
- **Affected:** E2AL-057 5:38.3; E2AL-051 V3 5:01 ("HIGH, AT THE ELBOW" / "STAYS WITH THE POST"); E2AL-012 V4 (X1 PRESSURES; X4/X5 pins); E2AL-019 V3 5:41 / 5:49
- **Fix:** Separate positions or times.
- **Prevention rule:** No two labels at the same position at the same time.
- **Detector:** `template/learn/tools/learn_qa.py` S-CAP-OVERLAP
- **Test:** `template/learn/tools/tests/test_learn_qa.py::Subs::test_overlap_same_position`
- **Detector limits:** Caption items by position; floor pins over players are not checked.
- **Validation:** VALIDATED_AUTO (existing test)
- **Evidence:** E2AL-051_ATTACK_122_ZONE/V3/ENTREGA_V3.md "Detalle conocido"; commit vzmecj "separate overlapping labels"; E2AL-019_BREAKING_MAN_PRESS/V3/ENTREGA_V3.md "Puntos conocidos"

### ERR-CAPTION-COVERS-ACTION · Caption covers the ball / ball carrier (SYS-3)

- **What:** Bottom captions over the action (feet, ball, layup).
- **Root cause:** Fixed caption position.
- **Affected:** E2AL-048 V1 mistakes #1, #6; Reels: subtitles at y 1290 covered feet (memory)
- **Fix:** caption_cover.place_captions() moves captions to the top / delays them.
- **Prevention rule:** SYS-3: 0 captions cover the ball or carrier.
- **Detector:** `template/learn/tools/caption_cover.py` place_captions (branch origin/claude/project-thread-4nm2wq (and other episode branches))
- **Test:** none (DETECTOR_ON_EPISODE_BRANCH)
- **Detector limits:** Generator-side tool on episode branches, needs camera projection; not in the integration branch.
- **Validation:** DETECTOR_ON_EPISODE_BRANCH
- **Evidence:** E2AL-048_DENIAL_AND_TOP_LOCK/V2/CHANGES_V2.md SYS-3; docs/e2a-video-memory/12-lessons-rejected.md §3

### ERR-CAPTION-DESYNC · Caption early (spoiler) or late; anchors on the first occurrence

- **What:** A caption appears before the words it quotes; anchors match the first occurrence of a word ("Three." hit "Three times").
- **Root cause:** Single-word / punctuation-stripped anchors.
- **Affected:** E2AL-017 V2 caption timing (W "The" case); Reels anchors (memory 12 §3)
- **Fix:** Unique multi-word anchors.
- **Prevention rule:** Captions appear at most 1.6 s before / 3.5 s after the words.
- **Detector:** `template/learn/tools/learn_qa_v3.py` S-SUB-DESYNC
- **Test:** `template/learn/tools/tests/test_learn_qa_v3.py::Desync::test_early_spoiler`
- **Detector limits:** Text match within 20 s; paraphrases ignored.
- **Validation:** VALIDATED_AUTO (existing test)
- **Evidence:** commit 4nm2wq "caption timing fix (W 'The' case)"; docs/e2a-video-memory/12-lessons-rejected.md §3 Anchors

### ERR-SRT-LIMITS · SRT cues too long / too short / too many lines (SYS-6)

- **What:** Cues over 42 characters per line, more than 2 lines, or outside 1-7 s; orphan tails.
- **Root cause:** srt.py without limits.
- **Affected:** SYS-6 pass (017, 025, 048, 059 V2)
- **Fix:** srt.py with orphan-tail merge: <= 42 x 2, 1.0-7.0 s.
- **Prevention rule:** SYS-6.
- **Detector:** `tools/learn_knowledge/text_lint.py` K-SRT
- **Test:** `template/learn/tools/tests/test_regression_edit_audio.py::test_err_text_srt_limits_sys6`
- **Detector limits:** Text limits only (no reading speed in CPS).
- **Validation:** VALIDATED_AUTO (new lint)
- **Evidence:** E2AL-048_DENIAL_AND_TOP_LOCK/V2/CHANGES_V2.md SYS-6; commit 9kxtkv "srt.py orphan-tail merge (from wh260s)"

## audio

### ERR-AV-INTRO-DROPOUT · Mix dropout in the intro (A-DROPOUT)

- **What:** The whole mix falls to near digital silence for an instant in the intro.
- **Root cause:** Take pauses are digital silence; the intro bed's pads leave a ~0.2 s hole at every bar line; both meet.
- **Affected:** ~20 videos deferred by the owner (011, 018-022, 044-053, 057, 058); 17 A-DROPOUT candidates V004
- **Fix:** mix_dropout_fix.py fills the hole without touching the voice.
- **Prevention rule:** Bed never leaves holes under narration pauses; mix_dropout_audit 0 before delivery.
- **Detector:** `template/learn/tools/mix_dropout_audit.py` A-DROPOUT
- **Test:** `template/learn/tools/tests/test_mix_dropout.py::test_audit_finds_the_hole_only`
- **Detector limits:** Synthetic-signal validated; 048/053 not verifiable (V004).
- **Validation:** VALIDATED_AUTO; candidates PENDING_HUMAN_REVIEW
- **Evidence:** E2A_LEARN_DEVELOPMENT_STATUS.md L-P1-DROPOUT; template/learn/tools/mix_dropout_audit.py docstring (cause)

### ERR-AV-SPLICE-REMNANT · Word remnants at voice splices ("Th..", "O..")

- **What:** The onset of the next original word is heard before a pause, then the patch line says it again.
- **Root cause:** v3_splice.py cut the original take at alignment times 0.2-0.3 s late.
- **Affected:** 005 2:28.8/3:54.4; 009 4:41.4; 010 2:32.8; 013 4:09.9; 014 1:19.8/3:52.4 (+ 4 light)
- **Fix:** Cut only inside measured silences (_voice.py); remnants removed 16 Dec.
- **Prevention rule:** Cuts inside measured silences (<= -50 dBFS); splice_edge_audit 0 remnants; real STT of joins.
- **Detector:** `template/learn/tools/splice_edge_audit.py` END remnant
- **Test:** `template/learn/tools/tests/test_regression_edit_audio.py::test_err_av_splice_remnant_wav`
- **Detector limits:** Needs the fitted voice track with digital-silence gaps; alignment proxy S-SPLICE in learn_qa_v3.
- **Validation:** VALIDATED_AUTO (synthetic WAV)
- **Evidence:** AUDITORIA_AUDIO_PALABRAS_CORTADAS/INFORME_PALABRAS_CORTADAS.md §1; commits fxzuuy/nlyv8d/s87kmj/3kyk5w "splice remnants removed"

### ERR-AV-CLIPPED-ONSET · Clipped word onsets after a splice

- **What:** A piece after a patch line loses 30-90 ms of its first word.
- **Root cause:** Same late alignment cut as the remnants.
- **Affected:** 001 2:21.4/3:27.5; 002 3:54.3/5:02.2; 005, 009, 010, 013 (10 onsets)
- **Fix:** Onsets restored from the original take.
- **Prevention rule:** splice_edge_audit START edges reviewed; STT of joins.
- **Detector:** `template/learn/tools/learn_qa_v3.py` S-SPLICE
- **Test:** `template/learn/tools/tests/test_learn_qa_v3.py::Splice::test_tiny_word_mid_sentence`
- **Detector limits:** Alignment-level proxy; audio START edges from splice_edge_audit.py are informative only (exit code covers END remnants).
- **Validation:** PARTIAL
- **Evidence:** AUDITORIA_AUDIO_PALABRAS_CORTADAS/INFORME_PALABRAS_CORTADAS.md §2

### ERR-AV-BEEP-IN-TAKE · Beep / harmonic burst inside the TTS take

- **What:** A ~667 Hz, 70 ms burst between two words of the Nathaniel take.
- **Root cause:** Artifact inside the ElevenLabs generation.
- **Affected:** E2AL-056 V3 3:08 (188.47-188.60 s)
- **Fix:** Replaced by a piece of music bed without voice (12 ms fades); the voice was NOT regenerated.
- **Prevention rule:** Scan every take for tone bursts; never regenerate to fix an artifact.
- **Detector:** `tools/learn_knowledge/audio_detectors.py` K-BEEP
- **Test:** `template/learn/tools/tests/test_regression_edit_audio.py::test_err_av_beep_in_take_056`
- **Detector limits:** Single dominant peak 300-5000 Hz, 30-200 ms, +22 dB over the band median; a beep masked by loud music may be missed.
- **Validation:** VALIDATED_AUTO (new detector, synthetic)
- **Evidence:** E2AL-056_DEFENDING_DHO/V4/ENTREGA_V4.md correction 7

### ERR-AV-OUTRO · Non-standard spoken outro (long pause "E2A ... Learn", before the end card, duplicated)

- **What:** Each episode said its own "E2A ... Learn" with a long pause, started before the end card or twice.
- **Root cause:** Outro generated per take.
- **Affected:** E2AL-008 V3; 010 V5 6:08; 012 V3; 014 V4; 018 V2 5:28; 020 V2; 051 V2 5:32; 054 V2 5:53
- **Fix:** E2AL-001's line "E2A Learn. More than a game." reused (0 credits), starting with the end card (outro_standard.py, branch vzmecj).
- **Prevention rule:** Standard Learn outro = E2AL-001 line synced with the end card; never generate a new outro.
- **Detector:** `tools/learn_knowledge/detectors.py` K-OUTRO
- **Test:** `template/learn/tools/tests/test_regression_edit_audio.py::test_err_av_outro_nonstandard_010`
- **Detector limits:** Reads props.words: an outro added at the mix stage (not in words) is reported as info "verify with STT".
- **Validation:** VALIDATED_AUTO
- **Evidence:** E2AL-010_221_PRESS/V6/ENTREGA_V6.md outro row; E2AL-018_RUN_AND_JUMP_PRESS/V3/ENTREGA_V3.md; E2AL-012_3-2_ZONE_DEFENSE/V4/ENTREGA_V4.md §3; OUTRO_ESTANDAR/README.md

### ERR-AV-LOUDNESS · Loudness off the norm (legacy -16 LUFS or hot masters)

- **What:** Masters outside -14 LUFS +-1 LU or true peak above -1 dBTP; branch docs still saying -16.
- **Root cause:** Old target; loudnorm over the whole mix pumped.
- **Affected:** Pre-29 Nov videos (approved -16 kept); E2AL-004 V3 re-master (-14.9 / TP -1.8)
- **Fix:** Fixed gain + limiter, -14 LUFS.
- **Prevention rule:** -14 LUFS +-1, TP <= -1 dBTP (owner 29 Nov).
- **Detector:** `template/learn/tools/learn_qa.py` F-LOUDNESS / F-TRUEPEAK
- **Test:** `template/learn/tools/tests/test_regression_edit_audio.py::test_err_av_loudness_out_of_norm`
- **Detector limits:** Integrated measure only (dynamics/voice clarity need listening).
- **Validation:** VALIDATED_AUTO
- **Evidence:** CLAUDE.md rule 10; docs/e2a-video-memory/07-music-audio.md §3; commit 4nm2wq "E2AL-004 V3: re-master final mix to -14.9 LUFS"

### ERR-AV-MUSIC-TOO-LOUD · Music too loud under the narration

- **What:** Music only 4-9 dB under the voice masked the narration.
- **Root cause:** Mix balance by meter, not voice-first.
- **Affected:** Reels audio mix before v7 (memory 12 §1)
- **Fix:** Audio mix v7 (~21 dB under; briefs 12-16 dB).
- **Prevention rule:** Voice-first mix, music clearly under the voice (>= 12 dB while speaking).
- **Detector:** `tools/learn_knowledge/audio_detectors.py` K-MUSIC-LOUD
- **Test:** `template/learn/tools/tests/test_regression_edit_audio.py::test_err_av_music_too_loud`
- **Detector limits:** Needs separate voice and music stems on the same timeline.
- **Validation:** VALIDATED_AUTO (new detector)
- **Evidence:** docs/e2a-video-memory/12-lessons-rejected.md §1 "Music only 4-9 dB under voice"; V005 session brief (COMMON) owner rules

### ERR-AV-BOUNCE-SFX · Ball-bounce / sneaker sound effects

- **What:** Synthetic, sampled or baked bounce sounds.
- **Root cause:** Engine autoSfx bounces; SFX libraries.
- **Affected:** Reels before 18 Nov (autoSfx)
- **Fix:** No bounce anywhere; voice + music.
- **Prevention rule:** Never any ball-bounce or sneaker SFX (owner 18 Nov).
- **Detector:** `tools/learn_knowledge/detectors.py` K-BOUNCE-SFX
- **Test:** `template/learn/tools/tests/test_regression_edit_audio.py::test_err_av_bounce_sfx_rule`
- **Detector limits:** Props flags and SFX names only; a bounce baked into a music file needs listening.
- **Validation:** VALIDATED_AUTO (props lint)
- **Evidence:** docs/e2a-video-memory/12-lessons-rejected.md §1; CLAUDE.md rule 2

### ERR-AV-SCRIPT-RESTART · TTS restarted the script unnoticed (alignment is not proof)

- **What:** The take repeats a span of the script; alignment looks fine.
- **Root cause:** Trusting TTS alignment instead of real STT.
- **Affected:** B V2 (CLAUDE.md rule 8)
- **Fix:** Real STT (Scribe) + e2a_script_integrity.py; STT of the last 10 s.
- **Prevention rule:** Real STT of new audio and of the master's last 10 s.
- **Detector:** `template/learn/tools/learn_qa_v3.py` S-PHRASE-DUP (+ tools/e2a_script_integrity.py)
- **Test:** `template/learn/tools/tests/test_learn_qa_v3.py::PhraseDup::test_long_restart_without_script_warns`
- **Detector limits:** Needs real STT words to be meaningful; on alignment words it only catches written repeats.
- **Validation:** VALIDATED_AUTO (existing test)
- **Evidence:** CLAUDE.md rule 8

## process

### ERR-PROC-REGENERATE-VOICE · Regenerating voice for a re-edit / trial

- **What:** A new take for a trial or a small fix changes the voice and costs credits.
- **Root cause:** Convenience.
- **Affected:** policy (CLAUDE.md rules 3, 8)
- **Fix:** Reuse the same take; patch lines with ONE patch take cut inside measured silences.
- **Prevention rule:** One voice take per video; re-edits reuse it; ask before paid generation.
- **Detector:** none
- **Test:** none (PROCESS_RULE)
- **Detector limits:** Process rule; check credits log in ENTREGA.
- **Validation:** PROCESS_RULE
- **Evidence:** CLAUDE.md rules 3 and 8; E2AL-* V* ENTREGA notes ("never regenerate")

### ERR-PROC-TOOL-SILENT-ZERO · QC tool returns 0 silently when its inputs are missing

- **What:** lane3s_audit.py printed "0" when it could not find the play JSONs in the worktree.
- **Root cause:** No input check.
- **Affected:** lane3s_audit.py (STATUS §3)
- **Fix:** Use learn_qa (plays embedded in the props).
- **Prevention rule:** A QC tool that finds no input must fail, not pass.
- **Detector:** `template/learn/tools/learn_qa.py` T-3SEC (embedded plays)
- **Test:** `template/learn/tools/tests/test_learn_qa.py::ThreeSeconds::test_violation`
- **Detector limits:** The test proves the replacement path works; lane3s_audit itself still has the defect (report).
- **Validation:** PARTIAL
- **Evidence:** E2A_LEARN_DEVELOPMENT_STATUS.md §3 "Error de herramienta encontrado"

### ERR-PROC-SHA-C2PA · False sha256 mismatch after copying to the project folder

- **What:** The project folder inserts a C2PA box (+5,875 bytes) in MP4s and rewrites WAV headers.
- **Root cause:** Storage platform behaviour.
- **Affected:** every master copied since 20 Dec
- **Fix:** Compare framemd5 / audio packet md5, not the file sha.
- **Prevention rule:** Verify decoded streams; record the original sha in .sha256.
- **Detector:** none
- **Test:** none (PROCESS_RULE)
- **Detector limits:** Operational.
- **Validation:** PROCESS_RULE
- **Evidence:** E2AL-004_PNR_DEFENSIVE_COVERAGES/V7/ENTREGA_V7.md Nota; docs/e2a-video-memory/12-lessons-rejected.md §3

### ERR-PROC-LFS-BUDGET · Masters pushed through Git LFS (budget exhausted)

- **What:** Masters PR could not be pushed: "This repository exceeded its LFS budget".
- **Root cause:** LFS used as video distribution.
- **Affected:** V004 masters PR; E2AL-018 V3 push
- **Fix:** Project folder parts (.partNN + .sha256); never LFS for paid videos.
- **Prevention rule:** Do not use GitHub LFS as a distribution system for videos.
- **Detector:** none
- **Test:** none (PROCESS_RULE)
- **Detector limits:** Operational.
- **Validation:** PROCESS_RULE
- **Evidence:** E2A_LEARN_V004_MASTER_REPORT.md §1; E2AL-018_RUN_AND_JUMP_PRESS/V3/ENTREGA_V3.md

### ERR-PROC-STALE-REGISTRY · Registry / resources pointing at superseded versions

- **What:** E2A_LEARN_REGISTRY.json holds pre-20 Dec versions for ~25 episodes; lesson packs built on old narration.
- **Root cause:** Registry not rebuilt after correction threads.
- **Affected:** docs/e2a-learn/E2A_LEARN_REGISTRY.json
- **Fix:** Inventory from the highest V folder (V005 inventory agent).
- **Prevention rule:** Resources are built from the CURRENT version (highest V folder).
- **Detector:** none
- **Test:** none (PROCESS_RULE)
- **Detector limits:** Inventory agent responsibility.
- **Validation:** PROCESS_RULE
- **Evidence:** V005 session brief (COMMON) project facts

### ERR-PROC-SCRIBE-EARLY · STT started before the TTS finished (charged twice / wrong file)

- **What:** Scribe launched before TTS completion is charged; Scribe may transcribe tone tags.
- **Root cause:** Parallel calls.
- **Affected:** Reels pipeline (memory 12 §3)
- **Fix:** Connect Scribe from the TTS node in the same flow after completion (0 cr).
- **Prevention rule:** Wait for TTS; same-flow Scribe.
- **Detector:** none
- **Test:** none (PROCESS_RULE)
- **Detector limits:** Operational.
- **Validation:** PROCESS_RULE
- **Evidence:** docs/e2a-video-memory/12-lessons-rejected.md §3; CLAUDE.md §5.4
