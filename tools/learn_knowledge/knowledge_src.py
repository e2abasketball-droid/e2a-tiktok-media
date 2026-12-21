#!/usr/bin/env python3
"""Structured knowledge base of E2A Learn (source of docs/e2a-learn/knowledge/*.json, V005 21 Dec 2026).

Every entry cites its source: an owner correction (date + thread/episode note in the project folder), a repo file, or the
rulebook article. Status labels: OWNER_RULE (stated/ordered by the owner), OWNER_CORRECTION (derived from an owner review of
a video), STANDARD (house system rule, e.g. SYS-n), RULEBOOK (FIBA Official Basketball Rules 2024 article, paraphrased),
REVIEW_REQUIRED (coach) (not verified by a coach / not live-verified), PROCESS.
No feedback is invented: feedback.json starts empty with its schema.
"""
PF = 'project folder E2A_LEARN/'

RULES = [
    dict(id='fiba-17-throw-in', topic='Throw-in', article='FIBA OBR 2024 Art. 17', status='RULEBOOK',
         summary='The thrower-in stands out of bounds at the designated spot, releases the ball within 5 seconds and may not touch it again until another player does; after a field goal the team may move along / pass along the end line.',
         used_in=['E2AL-005', 'E2AL-006', 'E2AL-019', 'E2AL-055'], nba_difference='Same concept; NBA lets the inbounder run the end line after a made basket as well. REVIEW_REQUIRED (not live-verified).',
         note='The inbounder walking behind the end line is legal: learn_qa B-CARRY reports it as info only (V2.1 fix).', source='E2AL-019 V3 description (rules list); learn_qa.py B-CARRY regression'),
    dict(id='fiba-24-dribble', topic='Dribbling / illegal dribble (double dribble)', article='FIBA OBR 2024 Art. 24', status='RULEBOOK',
         summary='A dribble ends when the player touches the ball with both hands simultaneously or lets it come to rest in one or both hands; he may not start a second dribble after that.',
         used_in=['E2AL-010', 'all lessons with ball handling'], nba_difference='Same principle (NBA rule 10 sec. II). REVIEW_REQUIRED (not live-verified).',
         note='Owner correction 010 V6: a 0.5 s two-hand gather followed by a new dribble is a double dribble on screen.', source='E2AL-010 V6 ENTREGA; learn_qa_v3 B-DOUBLE-DRIBBLE'),
    dict(id='fiba-25-travel', topic='Travelling, gather step, pivot', article='FIBA OBR 2024 Art. 25', status='RULEBOOK',
         summary='A player catching in motion may take two steps after the gather to stop, pass or shoot; to start a dribble the ball must leave the hand before the pivot foot is lifted. The house limits used by the kits: <= 1.2 m after a catch in motion before pass/shot, <= 1.9 m before the first dribble (QUALITY_RULES 11).',
         used_in=['all'], nba_difference='NBA also allows a gather + two steps; details of the gather differ. REVIEW_REQUIRED (not live-verified).',
         source='template/learn/QUALITY_RULES.md rules 2, 3, 11; learn_qa_v3 TH3 (FIBA art. 25)'),
    dict(id='fiba-26-three-seconds', topic='Three seconds (offense)', article='FIBA OBR 2024 Art. 26', status='RULEBOOK',
         summary='An attacker may not remain more than 3 consecutive seconds in the opponents\' restricted area (the lane) while his team controls a live ball in the frontcourt; exemptions while leaving the lane, while the ball is in the air on a shot, and the player who dribbles to shoot.',
         used_in=['E2AL-004', 'E2AL-011', 'E2AL-017', 'E2AL-029', 'E2AL-048'], nba_difference='NBA also has DEFENSIVE three seconds (a defender may not stay in the lane > 3 s unless guarding an opponent within arm\'s length); FIBA has no defensive 3-second rule. Good for a "FIBA vs NBA" item. REVIEW_REQUIRED (coach wording).',
         note='Rule used by learn_qa T-3SEC (front-court control, dribbler exempt, line margin, visible duration).', source='template/learn/tools/learn_qa.py check_tact comment (FIBA art. 26)'),
    dict(id='fiba-27-closely-guarded', topic='Closely guarded player (5 seconds)', article='FIBA OBR 2024 Art. 27', status='RULEBOOK',
         summary='A player holding the live ball who is actively guarded within 1 m must pass, shoot or dribble within 5 seconds.',
         used_in=['E2AL-019', 'press lessons'], nba_difference='NBA applies 5 seconds only in specific situations (e.g. backing down in the frontcourt). REVIEW_REQUIRED (not live-verified).',
         source='E2AL-019 V3 description_and_chapters metadata (rules list)'),
    dict(id='fiba-28-eight-seconds', topic='Eight seconds to the frontcourt', article='FIBA OBR 2024 Art. 28', status='RULEBOOK',
         summary='The team in control must bring the ball into its frontcourt within 8 seconds.', used_in=['E2AL-005', 'E2AL-010', 'E2AL-018', 'E2AL-019', 'press lessons'],
         nba_difference='NBA also uses 8 seconds. REVIEW_REQUIRED (not live-verified).', source='E2AL-019 V3 rules list; press lesson scripts'),
    dict(id='fiba-29-shot-clock', topic='Shot clock 24 / 14 seconds', article='FIBA OBR 2024 Art. 29/50', status='RULEBOOK',
         summary='24 seconds to shoot; reset to 14 in the frontcourt cases defined by the rules (e.g. offensive rebound after the ball touches the ring).', used_in=['general'],
         nba_difference='NBA also uses 24 s with a 14 s reset on offensive rebounds. REVIEW_REQUIRED (not live-verified).', source='rulebook (not cited in a master yet)'),
    dict(id='fiba-30-backcourt', topic='Ball returned to the backcourt', article='FIBA OBR 2024 Art. 30', status='RULEBOOK',
         summary='A team in control in its frontcourt may not cause the ball to return to its backcourt and be first to touch it there.', used_in=['E2AL-005', 'E2AL-019', 'press lessons'],
         nba_difference='Same principle. REVIEW_REQUIRED (not live-verified).', source='E2AL-019 V3 rules list; 005 V5 ("once the offense controls the ball... crossing into the frontcourt")'),
    dict(id='fiba-33-no-charge-semicircle', topic='No-charge semicircle / restricted area', article='FIBA OBR 2024 Art. 33.10', status='RULEBOOK',
         summary='A defender inside the no-charge semicircle (1.25 m radius) cannot draw an offensive foul on a penetrating player in the air. House rule built on it: the low man stops the ball BEFORE the restricted area (009 V6).',
         used_in=['E2AL-009', 'E2AL-004', 'E2AL-044'], nba_difference='NBA restricted area arc is 4 ft (~1.22 m). REVIEW_REQUIRED (not live-verified).', source='E2AL-009 V6 ENTREGA (low man before the restricted area); detectors.py TH restricted=1.25'),
    dict(id='fiba-court', topic='Court geometry used by every tool', article='FIBA OBR 2024 Art. 2 (court)', status='RULEBOOK',
         summary='28 x 15 m; rim centre 1.575 m from the baseline; lane 4.9 m x 5.8 m; three-point line 6.75 m (6.60 m in the corners).',
         used_in=['all tools'], nba_difference='NBA court 94 x 50 ft; three-point line 23 ft 9 in (22 ft in the corners); lane 16 ft wide.',
         source='learn_qa.py constants (RIM, LANE_HALF 2.45, LANE_TOP 5.8, 15 x 28 m); court_svg.py'),
]

TACTICS = [
    dict(id='tac-corners-occupied', rule='Corners stay occupied on penetration; if a corner leaves, the nearest wing drops and fills it. "A corner never stays empty."', status='OWNER_CORRECTION',
         applies=['spacing', 'drive and kick'], source='owner review 20 Dec 2026, E2AL-015 V3 ENTREGA items 3, 6, 8, 9 (' + PF + 'E2AL-015_OFF_BALL_MOVEMENT/V3/)', check='K-CORNER-EMPTY'),
    dict(id='tac-offball-adjust', rule='Off-ball players adjust on drives: the weak-side wing slides up behind a middle drive; nobody stays static.', status='OWNER_CORRECTION',
         source='owner review 20 Dec, E2AL-015 V3 item 10', check='K-DRIVE-STATIC'),
    dict(id='tac-cut-not-driver-path', rule='Cuts never take the driver\'s path. Baseline drive: no baseline cut; the corner rises into the middle (between the restricted-area arc and the free-throw line) behind the helper and the wing fills the corner. Baseline and middle drives must look different.', status='OWNER_CORRECTION',
         source='owner review 20 Dec, E2AL-015 V3 items 4, 7; V005 session brief (COMMON)', check='K-CUT-DRIVER-PATH'),
    dict(id='tac-cut-timing', rule='Cut behind the help after the helper commits; cutting before the help arrives lets the defender go with you (015 Mistake #2). Refill the corner.', status='OWNER_CORRECTION', source='E2AL-015 V3 item 9'),
    dict(id='tac-low-man', rule='The main help against any penetration is the LOW MAN: he reads early and stops the ball BEFORE the restricted area; he never waits under the rim. After helping he stays with the driver (no second effort).', status='OWNER_CORRECTION',
         source='owner review 20 Dec (12 points), E2AL-009 V6 ENTREGA "Sistema que enseña ahora todo el vídeo"', check='K-HELP-LATE'),
    dict(id='tac-gap-stunt', rule='The nearest (gap) defender only stunts (one quick step, hands up) and recovers; he never abandons the nearest pass. Stunt <= 2.6 m from his man at the pass.', status='OWNER_CORRECTION',
         source='E2AL-009 V6 items 1, 6 + help_audit criteria; E2AL-013 V5 §2 (wing stunt vs X5 closeout: "the stunt is a fake, the closeout is real")', check='K-HELP-COMMIT'),
    dict(id='tac-x-out', rule='X-out after the low man helps: the high defender drops to the corner / to the low man\'s man, the beaten defender recovers to the open wing, the low man stays with the driver. Valid 3-player variant: top defender rotates to the wing and the beaten defender sprints to the top (009 V5 scene 4:21 marked correct by the owner).', status='OWNER_CORRECTION',
         source='E2AL-009 V6 items 5, 11; E2AL-012 V4 §1 (drive read: the wing helps, X1 X-out)', check='help_audit.py (branch 3kyk5w)'),
    dict(id='tac-short-corner', rule='Zone, corner -> short corner pass: the MIDDLE defender plays the ball, the low/corner defender stays with the corner shooter, the rim is never empty (2-1-2). In the 3-2: X4 out to the short corner, X3 rotates to the rim, X5 stays with the corner shooter. Never show the short corner as open when the baseline defender stays home (1-3-1 version B).', status='OWNER_CORRECTION',
         source='owner threads 20 Dec: "Corregir short corner del E2A Learn 057" (057 V3 CHANGES), 012 V4 §2, 014 V5 §3', check='K-SHORT-CORNER'),
    dict(id='tac-high-post-defense', rule='3-2 zone, ball to the high post: X1 closes the ball-receiver line during the pass, then pressures from the rim side (~0.9 m, between the high post and the rim); the wings close to the elbows ready to help; the low defenders stay home.', status='OWNER_CORRECTION', source='E2AL-012 V4 §1'),
    dict(id='tac-3v2', rule='3 v 2: the ball attacks the middle and forces a defender to stop it; one teammate wide in the corner, the other near the rim (low block, outside the lane). Two defenders, three problems: outside, inside and ball threat. Read the back defender: protects the rim -> corner; runs out -> inside; nobody stops the ball -> keep attacking.', status='OWNER_CORRECTION',
         source='owner 20 Dec 14:32Z, E2AL-019 V3 ENTREGA; E2AL-011 V4 correction 1', check='K-3V2-SPACING'),
    dict(id='tac-press-trailers', rule='After a beaten trap the three defenders return as trailers behind the ball line and arrive after the pass (the rotation must make sense).', status='OWNER_CORRECTION', source='E2AL-059 V3 §1'),
    dict(id='tac-press-gap-help', rule='Full-court man press: the helper (D3) sits in the gap shifted toward the ball but always one step toward the basket relative to his man (1.1 m; 0.6 m with the ball far).', status='OWNER_CORRECTION', source='E2AL-054 V3 CHANGES item 1'),
    dict(id='tac-screener-opens-away', rule='After a ball screen the screener opens to the side the ball leaves (away from the drive), never toward the attack; the inbounder after screening pops back to the open side as the outlet.', status='OWNER_CORRECTION', source='E2AL-054 V3 item 2; E2AL-055 V4 §2'),
    dict(id='tac-post-elbow', rule='Attacking the 1-2-2: in the right spacing the post sits HIGH at the elbow while the runner occupies the short corner (two attackers never on the same spot).', status='OWNER_CORRECTION', source='E2AL-051 V3 change 2', check='spacing_audit CLOSE'),
    dict(id='tac-drop-coverage', rule='Drop coverage: the big drops low (free-throw line) and stays between the ball and the roller; the pull-up is the window the defense gives.', status='OWNER_CORRECTION', source='E2AL-050 V3 CHANGES (3:52 DROP)'),
    dict(id='tac-handoff', rule='DHO defence: sell down backpedalling facing the ball; chase over goes straight through the gap between receiver and passer to the goal side; going under settles with defensive steps; on the switch the passer\'s defender drops to the rim side BEFORE the exchange; on a fake hand-off the defender who calls SWITCH commits and the passer keeps it.', status='OWNER_CORRECTION', source='E2AL-056 V4 ENTREGA corrections 1-6'),
    dict(id='tac-switch-goal-side', rule='Off-ball screen and switch: the defender who takes the cutter slides inside the cut and ends on the ball-defence spot between him and the rim (1.15 m).', status='OWNER_CORRECTION', source='E2AL-060 V4 §1', check='K-NOT-GOAL-SIDE'),
    dict(id='tac-reverse-mismatch', rule='Pre-switch can still leave the reverse mismatch (big on a quick guard): close the lane before the drive, cushion and control on the ball, every off-ball defender one step into the gap, rotation anticipated so the kick-out is contested.', status='OWNER_CORRECTION', source='E2AL-060 V4 §2'),
    dict(id='tac-zone-3-2-corners', rule='The corners are the biggest weakness of the 3-2: after a high-post catch both side players drop to the corners; low defender runs out -> paint opens; stays -> corner three. Screening the low defender who owns the corner = one screen, two threats.', status='OWNER_CORRECTION', source='E2AL-008 V4 ENTREGA items 2-3'),
    dict(id='tac-zone-1-3-1-wing', rule='1-3-1 corner rule: on a corner skip the near wing fakes help (stunt) and goes back, the baseline defender makes the real closeout; the weak wing protects the rim.', status='OWNER_CORRECTION', source='E2AL-013 V5 §2; E2AL-014 V5 §2'),
    dict(id='tac-matchup-top-floor', rule='2-3 matchup: top defenders follow a cutter across, hand him off and go straight back up (never below y 4.6 off the ball); the back-line defender reads a baseline screen early and beats the runner to the corner.', status='OWNER_CORRECTION', source='E2AL-053 V3 CHANGES items 2, 7'),
    dict(id='tac-strong-side-help', rule='Attacking closeouts example 3: see the strong-side helper and drive anyway; make him commit to the ball; his man in the corner stays open; kick to the corner. "The drive created the help, and the pass created the shot."', status='OWNER_CORRECTION', source='E2AL-020 V3 §1'),
    dict(id='tac-option-not-rule', rule='Present alternative actions as options, not rules (badge OPTION · NOT A RULE), e.g. the wing-corner exchange with an indirect screen in 017.', status='OWNER_CORRECTION', source='owner thread "Ampliar bloqueo indirecto del Learn 017", E2AL-017 V3 CHANGES'),
    dict(id='tac-screens-credible', rule='Screens are legal (stationary at contact), physical (defenders go around, slowed, never through) and create a visible advantage.', status='OWNER_RULE', source='V005 session brief (COMMON); QUALITY_RULES 19; E2AL-017 V3'),
    dict(id='tac-ball-realism', rule='Players dribble when moving with the ball; passes have coherent trajectories; defenders react. A good-looking animation that teaches something wrong is a failure.', status='OWNER_RULE', source='V005 session brief (COMMON) owner rules'),
]

CREATIVE = [
    dict(id='cr-one-screen-one-focus', pref='ONE SCREEN, ONE FOCUS: no split-screen or picture-in-picture during gameplay; one visual idea at a time; max 2 tactical overlays.', status='OWNER_RULE', source='V005 session brief (COMMON); CLAUDE.md rule 5 (visual standard)'),
    dict(id='cr-clarity-first', pref='Clarity > framework: dynamic editing must improve tactical understanding, never obscure it; one tactical camera per idea, no gratuitous orbits.', status='OWNER_RULE', source='CLAUDE.md rule 6; 12-lessons-rejected.md'),
    dict(id='cr-mistake-correct', pref='Mistake/correct comparisons show a REAL error from the same situation, each with MISTAKE #N and THE RIGHT WAY, both narrated; understandable without audio.', status='OWNER_RULE', source='V005 session brief (COMMON); QUALITY_RULES 9, 16; 053 V3'),
    dict(id='cr-narration-matches-picture', pref='Narration never contradicts the picture; graphics point at the player who actually does the action.', status='OWNER_RULE', source='V005 session brief (COMMON); 010 V6; 059 V3'),
    dict(id='cr-cite-by-title', pref='Other videos are cited by title, never by number (SYS-11).', status='OWNER_RULE', source='owner 13 Dec (SYS-11), 020 V2 _voice.py comment'),
    dict(id='cr-brand', pref='Navy #0B1C3D, gold #C9A24D, deep gold #A9842F, white; red only for errors; Anton + Inter; 2026 E2A Sports Academy logo (never redraw, never the old white logo).', status='OWNER_RULE', source='CLAUDE.md rule 4'),
    dict(id='cr-language', pref='Videos in English (US spelling, SYS-10); talk to the owner in Spanish; no AI labels unless required.', status='OWNER_RULE', source='CLAUDE.md rule 9; SYS-10'),
    dict(id='cr-principles-not-dogma', pref='Present debatable variants as "a common version; coaches adjust the details"; avoid absolute claims.', status='OWNER_CORRECTION', source='CORRECTION_TRACKER.csv 001-01/02/04'),
    dict(id='cr-no-formula', pref='Content type -> framework; do not reuse the same hook/structure for every video.', status='OWNER_RULE', source='12-lessons-rejected.md (formula fatigue); CLAUDE.md rule 6'),
    dict(id='cr-positioning', pref='E2A Learn positioning: "Develop your Basketball IQ. Understand the game. Make better decisions." Two products only: LEARN and CERTIFICATIONS (internal evaluations, never official titles).', status='OWNER_RULE', source='V005 session brief (COMMON) (V005 brief)'),
]

AV_NORMS = [
    dict(id='av-loudness', norm='-14 LUFS integrated +-1 LU, true peak <= -1 dBTP; fixed gain + limiter, keep dynamics. Approved -16 videos are not re-rendered.', status='OWNER_RULE', source='CLAUDE.md rule 10 (owner 29 Nov)', check='learn_qa --mp4 F-LOUDNESS/F-TRUEPEAK; audio_detectors.loudness'),
    dict(id='av-voice-first', norm='Voice-first mix: music clearly under the voice (>= 12 dB while speaking; mix v7 ~21 dB).', status='OWNER_RULE', source='COMMON.md; 12-lessons-rejected.md', check='K-MUSIC-LOUD'),
    dict(id='av-no-bounce', norm='Never any ball-bounce or sneaker sound (synthetic, sampled, baked in music).', status='OWNER_RULE', source='CLAUDE.md rule 2 (owner 18 Nov)', check='K-BOUNCE-SFX'),
    dict(id='av-narrator', norm='Narrator Nathaniel (ElevenLabs 9rR45HW0vcBmpCbkc4m9, eleven_v4), one continuous take, no voice settings; re-edits reuse the take; patches = one patch take cut inside measured silences.', status='OWNER_RULE', source='CLAUDE.md rules 1, 8'),
    dict(id='av-outro', norm='Standard Learn outro = E2AL-001\'s line "E2A Learn. More than a game." (template/public/learn/outro/e2a-learn-outro-ref.wav, outro_standard.py on branch vzmecj), starting when the end card is fully on screen (~0.18 s after), said once. Never generate a new outro.', status='OWNER_RULE', source='owner 20 Dec (010/012/014/018/020/051/054 corrections); ' + PF + 'OUTRO_ESTANDAR/README.md', check='K-OUTRO'),
    dict(id='av-stt', norm='Real STT (Scribe) of every new audio part and of the master\'s last 10 s; TTS alignment is not proof.', status='OWNER_RULE', source='CLAUDE.md rule 8'),
    dict(id='av-subtitles-style', norm='White minimal subtitles: no boxes, no karaoke.', status='OWNER_RULE', source='V005 session brief (COMMON)'),
    dict(id='av-sys3', norm='SYS-3: captions never cover the ball or the ball carrier (caption_cover.place_captions).', status='STANDARD', source='048 V2 CHANGES; caption_cover.py (episode branches)'),
    dict(id='av-sys4-5', norm='SYS-4: bottom captions at bottom 112 px without touching the legend; SYS-5: caption sub-line bold 700 22 px in the original red #E5483A.', status='STANDARD', source='016/017/019 V2 notes (00_SISTEMICOS)'),
    dict(id='av-sys6', norm='SYS-6: SRT <= 42 characters x 2 lines, cues 1.0-7.0 s, orphan tails merged.', status='STANDARD', source='048 V2 CHANGES; srt.py', check='K-SRT'),
    dict(id='av-sys7', norm='SYS-7: every caption/point stays on screen >= words/3.3 + 0.6 s (extended up to the next item; otherwise shorter text).', status='STANDARD', source='E2AL-017 V2; sys7_captions.py', check='S-CAP-SHORT'),
    dict(id='av-sys9', norm='SYS-9: framing keeps every relevant player in frame (frame-fit 0; full-court camera for panel shots).', status='STANDARD', source='060 V2/V3 commits; frame-fit.mts'),
    dict(id='av-silence', norm='Reels: no silence > ~2.9 s. Learn: silences > 6 s are reported for an owner decision (policy pending: 68 cases).', status='OWNER_RULE', source='CLAUDE.md rule 5; V004 report §7.3', check='S-SILENCE'),
    dict(id='av-dropout', norm='No mix dropouts: the bed must cover narration pauses (A-DROPOUT); fix without touching the voice.', status='STANDARD', source='mix_dropout_audit.py', check='A-DROPOUT'),
    dict(id='av-format', norm='Learn masters 1920x1080, 30 fps, H.264 + AAC; > 500 MB split into .partNN + .sha256 in the project folder.', status='STANDARD', source='learn_qa FILE_TH; COMMON.md'),
]

SYSTEMS = [
    dict(id='sys-integration-branch', what='Integration branch of all Learn tooling', where='e2a-tiktok-media claude/project-thread-yavgx0 (head a03106c on 21 Dec)', source='V005 session brief (COMMON)'),
    dict(id='sys-episode-branches', what='Per-episode source (plays.py, _gen, props, audio scripts) of the current versions', where='one claude/project-thread-<x> branch per episode; map /tmp/v005/latest_commit_branch.txt; props of current versions /tmp/learnreg/props_latest/NNN.json + SOURCES.tsv', source='V005 session brief (COMMON)'),
    dict(id='sys-learn-qa', what='Props QC scanner (43 + 20 detectors) + classifier + batch', where='template/learn/tools/learn_qa.py, learn_qa_v3.py, learn_qa_classify.py, learn_qa_batch.py; doc template/learn/QA_SCANNER.md', source='E2A_LEARN_V004_MASTER_REPORT.md'),
    dict(id='sys-k-detectors', what='Prevention detectors added by the continuous learning system (K-codes), text lint, audio detectors', where='tools/learn_knowledge/detectors.py, text_lint.py, audio_detectors.py', source='this system (V005)'),
    dict(id='sys-play-audits', what='Play audits (2D)', where='template/learn/tools/spacing_audit.py, ballhandling_audit.py, matchup_audit.py, lane3s_audit.py (prefer learn_qa T-3SEC: lane3s returns 0 silently on missing inputs)', source='QUALITY_RULES.md; STATUS §3'),
    dict(id='sys-3d-audits', what='3D audits (tsx + v33 engine)', where='template/learn/tools/leg_audit33.mts, ballgrip_audit.mts, ball_contact_audit.mts, pass_apex_audit.mts, motion_audit33.mts; template/scripts/frame-fit.mts, qc-realism-v33.mts', source='learn_qa.py docstring'),
    dict(id='sys-audio-tools', what='Audio audits and fixes', where='template/learn/tools/mix_dropout_audit.py / _fix.py / _master.py, splice_edge_audit.py / _fix.py, audio_review.py, take_map.py; tools/e2a_narration_validator.py, tools/e2a_script_integrity.py', source='V004 report'),
    dict(id='sys-masters-tools', what='Master editing without full re-render', where='template/learn/tools/master_splice.py (re-render changed GOPs only), sys7_captions.py, v3_splice.py (HISTORIC: caused splice remnants)', source='V004 report; INFORME_PALABRAS_CORTADAS'),
    dict(id='sys-engine-flags', what='Opt-in engine flags that fixed owner corrections', where='play.v33legs (+ v33legsJump, v33legsReach), v33faceUp, catchV2, shotFake, dribbleGuard, secure_catch; kits: matchup.py top_floor, manpress gap_help, horns ball_screen(drop_low)', source='episode ENTREGA notes 006/008/011/014/052/053/054/050; QUALITY_RULES 17'),
    dict(id='sys-resources', what='Lesson packs, diagrams, chapters', where='docs/e2a-learn/pilot-resources/ (build.py schema e2a.learn.lesson/v2, court_svg.py, chapters.json); docs/e2a-learn/content/ (concepts, glossary, assessments)', source='V004 report'),
    dict(id='sys-learn-unit', what='One lesson -> educational unit (summary, concepts, glossary, diagrams, questions, catalog item)', where='tools/learn_unit/build_unit.py; pipeline docs/e2a-learn/automation/PIPELINE.md', source='this system (V005)'),
    dict(id='sys-lab', what='Innovation Lab reusable tools (separate history)', where='branch claude/project-thread-r27ykq: tools/lab/pipeline/run.py (idea -> candidate), tools/lab/bbintel/, tools/lab/learnlab/', source='V005 session brief (COMMON)'),
    dict(id='sys-project-folder', what='Private deliverables (masters, renders, review packs)', where='/mnt/project-files/E2A_LEARN/E2AL-NNN_*/V*/ (current = highest V); V005 deliverables /mnt/project-files/E2A_LEARN/V005/<TEAM>/; folder adds a C2PA box to MP4s (compare framemd5)', source='V005 session brief (COMMON)'),
]

APPROVED_EXAMPLES = [
    dict(id='ex-001-outro', what='E2AL-001 V7 outro line "E2A Learn. More than a game." (Nathaniel take of 001)', status='OWNER_REFERENCED (standard outro)', where=PF + 'OUTRO_ESTANDAR/e2a-learn-outro-ref.wav', source='owner 20 Dec corrections of 010/012/018/020 ("la frase del VÍDEO 1")'),
    dict(id='ex-009-v5-421', what='E2AL-009 V5 scene 4:21: 3-player help variant (top defender to the wing, beaten defender sprints to the top)', status='OWNER_REFERENCED (marked correct in the 20 Dec review)', where='E2AL-009 V6 shows it as the variant', source=PF + 'E2AL-009_HELP_DEFENSE_ROTATIONS/V6/ENTREGA_V6.md'),
    dict(id='ex-006-v4-legs', what='E2AL-006 V4 leg quality level (v33legs residual: short crossover steps, 1-2 frame slides)', status='OWNER_REFERENCED (level accepted, cited by 059 V3)', where=PF + 'E2AL-006_BREAKING_DIAMOND_PRESS/V4/', source=PF + 'E2AL-059_PRESS_INTO_HALFCOURT/V3/ENTREGA_V3.md §2'),
    dict(id='ex-015-v2-corner-stays', what='Corner that STAYS when staying is right (pin "STAYS IN THE CORNER")', status='CORRECTED_VERSION (PENDING_HUMAN_REVIEW)', where='E2AL-015 V3 0:22', source='E2AL-015 V3 ENTREGA item 3'),
    dict(id='ex-057-v3-short-corner', what='2-1-2 short corner: the middle plays the ball, the low stays in the corner', status='CORRECTED_VERSION (PENDING_HUMAN_REVIEW)', where='E2AL-057 V3 2:18 (play e2al57-c5-short)', source='057 V3 CHANGES'),
    dict(id='ex-019-v3-3v2', what='3 v 2 with corner + near-rim spacing and three reads of the back defender', status='CORRECTED_VERSION (PENDING_HUMAN_REVIEW)', where='E2AL-019 V3 4:09-5:20', source='019 V3 ENTREGA'),
    dict(id='ex-note', what='NO E2A Learn video is owner-approved for publication (21 Dec 2026). "Corrected version" = the thread applied the owner correction; it still needs the owner/coach review.', status='STATUS_NOTE', where='-', source='V005 session brief (COMMON); STATUS doc (no OWNER_APPROVED)'),
]

METHODS = [
    dict(id='m-structure', method='Masterclass structure: intro -> chapters (one idea each, chapter cards) -> common mistakes (MISTAKE #N / THE RIGHT WAY) -> three possessions at game speed and slow-motion replay -> key takeaways -> standard outro.', status='OBSERVED_STANDARD', source='chapters.json (656 chapters of 60 masters); 009 V6 / 019 V3 / 020 V3 chapter lists'),
    dict(id='m-drill-progression', method='Drills in three stages: introductory -> decision making -> competitive / game situation, each with time and success criterion.', status='STANDARD', source='docs/e2a-learn/pilot-resources/build.py (STAGES)'),
    dict(id='m-read-options', method='Teach reads as "if the defender does A -> option 1; if B -> option 2" with the play animated for each read (e.g. 014 V5 reads 1/2; 019 V3 three reads).', status='OWNER_CORRECTION', source='014 V5 §2-3; 019 V3'),
    dict(id='m-one-start-many-answers', method='Same start, several answers ("ONE START · FIVE ANSWERS") to show decision making, summarised in a final table.', status='OBSERVED_STANDARD', source='020 V3 §1'),
    dict(id='m-option-badge', method='Mark alternatives with OPTION · NOT A RULE; show separation and spacing kept, and the new receiving options.', status='OWNER_CORRECTION', source='017 V3 CHANGES'),
    dict(id='m-questions-from-play', method='Comprehension questions derive their answer from the play data (who ends open, who helps, where the pass goes); anything not derivable is flagged COACH_REVIEW.', status='STANDARD', source='interactive/learn-iq build_scenarios selftest (V004); tools/learn_unit'),
    dict(id='m-verdict-visual', method='Verdict stamps large enough to understand without audio (red X MISTAKE, gold check CORRECT).', status='STANDARD', source='QUALITY_RULES 9'),
]

FEEDBACK_SCHEMA = {
    'fields': {'id': 'FB-YYYYMMDD-NN', 'date': 'ISO date', 'from': 'owner | coach | learner (role only, no personal data)', 'channel': 'thread name / review file',
               'video': 'E2AL-NNN Vn + timestamp', 'text': 'verbatim or faithful summary', 'type': 'correction | preference | approval | question',
               'linked_error': 'ERR-... id (add with learn_knowledge.py add-error)', 'status': 'OPEN | APPLIED | REJECTED'},
    'rule': 'Record only real feedback with its source. Never invent feedback. Approvals must quote the owner message.',
}
