"""E2A QC V2 - numeric limits used by the new motion checks, with where each number comes from.

Two kinds of numbers live here and they are labelled so nobody mistakes one for the other:
  PHYSICS / LITERATURE  a bound a real player cannot exceed (ERROR when exceeded). Sources are cited; they were NOT
                        live-verified from this container (coaching / journal sites are DNS-blocked), they are the
                        commonly quoted values and are deliberately generous so an ERROR is provable.
  ENGINEERING           a tolerance for THIS animation style, inherited from an existing E2A audit tool (named) or chosen
                        here; exceeding it is a HEURISTIC alert, never an ERROR.
"""

LIMITS = {
    # ---------- root (body centre) kinematics, from the engine dump (scripts/dump-play-frames.mts)
    'speed_error': 10.0,        # m/s. PHYSICS: Usain Bolt's peak 100 m speed is ~12.3 m/s, reached only after ~60 m
                                # of straight acceleration (IAAF Berlin 2009 biomechanics report; Graubner & Nixdorf 2011,
                                # New Studies in Athletics 26). A half court is 14 m: no basketball player reaches 10 m/s.
    'speed_warn': 8.0,          # m/s. ENGINEERING: tools/motion/motion_validate.py THRESH v_max ("elite sprint in a
                                # half-court action rarely exceeds ~8"); player-tracking peaks are ~7-8 m/s.
    'teleport': 12.5,           # m/s between two consecutive dump frames = a position jump (faster than Bolt's peak).
    'acc_error': 14.0,          # m/s^2 averaged over acc_window. PHYSICS: horizontal acceleration (speeding up, braking
                                # or turning) needs floor friction: a <= mu*g; reported shoe-on-hardwood mu ~0.8-1.3
                                # -> <= ~12.7 m/s^2; 14 m/s^2 (mu 1.43) leaves a margin so an ERROR is provable.
                                # Team-sport athletes cover 5 m from a standing start in ~1.0-1.1 s (mean ~9 m/s^2).
                                # Team-sport GPS studies report peak decelerations around -8 to -10 m/s^2 (Harper, Carling
                                # & Kiely 2019, Sports Medicine 49:1923-1947, systematic review).
    'acc_warn': 8.0,            # m/s^2. LITERATURE: above the typical "high-intensity" band (> 3 m/s^2) and near
                                # the reported peaks: an animation sustaining it over 0.1 s reads abrupt (start/stop pop).
    'acc_window': 0.10,         # s, central-difference window for velocity -> acceleration (filters 1-frame noise)
    'jerk_warn': 250.0,         # m/s^3 over the same window. ENGINEERING only (no reliable human benchmark for
                                # whole-body jerk at this rate); used to rank transitions, never an ERROR.
    'yaw_warn': 600.0,          # deg/s body heading, sustained yaw_frames. ENGINEERING: motion_validate.py yaw_rate
                                # ("an athletic plant-and-turn peaks ~400-700 deg/s for < 0.15 s").
    'yaw_error': 1080.0,        # deg/s (3 turns per second) sustained yaw_frames: a whole-body spin, not a pivot.
    'yaw_frames': 4,            # consecutive 60 Hz frames (0.067 s)
    'yaw_min_speed': 0.0,       # the body yaw check applies at any speed (standing spins are the typical defect)
    # ---------- facing vs travel (body heading from rig.ts bodyRowAt vs velocity direction)
    'side_speed': 4.5,          # m/s: faster than this with the body 60-120 deg off the travel direction = sideways
                                # sprint (a defensive slide tops out ~3-4 m/s). ENGINEERING, HEURISTIC.
    'back_speed_warn': 3.5,     # m/s backward (> 120 deg) sustained 0.3 s: backpedal faster than a normal drop step.
    'back_speed_error': 6.5,    # m/s backward (> 135 deg) sustained 0.2 s. LITERATURE: the fastest backward-running 100 m
                                # times are ~13-14 s (~7 m/s average, specialists after a long run-up): no player
                                # backpedals at 6.5 m/s inside a half court.
    # ---------- bodies
    'overlap_error': 0.40,      # m centre-to-centre for >= overlap_dur: trunks intersect (ball_state_audit33 COLLIDE 0.40;
                                # e2a_ball_rules_ext BODY_OVERLAP 0.42). PHYSICS: trunk depth ~0.25-0.30 m per player.
    'overlap_dur': 0.10,        # s
    'overlap_warn': 0.50,       # m for >= 0.30 s: shoulder-to-shoulder at a screen is legal; deeper looks clipped.
    'capsule_r': 0.15,          # m trunk capsule radius (pelvis->neck) for the skeleton check (two radii = 0.30 m)
    # ---------- feet (solved skeleton, scripts/motion-dump-v4.mts)
    'skate_frame_error': 0.04,  # m one frame of a planted foot (support > 0.9). Port of ball_state_audit33 SKATE.
    'skate_stance_error': 0.08, # m over one stance. Port of ball_state_audit33 SKATE.
    'skate_roll': 0.025,        # m single frame 2.5-4 cm = 'roll' (foot rolling onto the ball): HEURISTIC.
    'creep_lo': 0.12, 'creep_hi': 0.5, 'creep_min': 0.8, 'creep_disp': 0.25,  # root-only proxy (learn_qa_v3 A-FOOT-SLIDE)
    'slide_geom': 1.2,          # m/s toe on the floor (toe z < 6 cm, ankle z < 16 cm): leg_audit33 SLIDE (HEURISTIC here)
    'drift': 0.45,              # m pelvis vs tactical root (motion_audit33 DRIFT)
    'pelvis_jump': 0.30,        # m pelvis per 30 fps frame (motion_audit33 JUMP, = 9 m/s)
    'palm_gap': 0.10,           # m held ball (no dribble, no flight) to the nearest palm (ball_state_audit33 PALM)
    'dribble_xy_gap': 0.35,     # m live dribble: ball xy to the nearest palm xy (the hand stays over the bounce). Measured
                                # max 0.22 m on onemore-b-commit (legacy pose, 4.15 s of dribble) -> 0.35 m (playfix, 20 Dec)
    'dribble_xy_error': 0.60,   # m beyond this no hand reaches the dribbled ball: ERROR (0.35-0.60 = HEURISTIC: V3.3 crossover
                                # bounces measure 0.36-0.46 m mid-switch on e2al10-*, a hand-path lag, not a floating ball)
    'dribble_above_palm': 0.25, # m live dribble: ball centre above the highest palm (a dribbled ball never floats over the hand)
    # ---------- editing (rendered mp4)
    'black_luma': 16.0,         # mean luma (0-255) below which a frame is black (BT.709 video black = 16)
    'frozen_diff': 0.35,        # mean abs luma diff between consecutive frames (0-255) = identical frame
    'frozen_min': 0.6,          # s (qc-render-tech.py freezedetect >= 0.6 s)
    'repeat_min': 2.0,          # s of identical moving content at a lag >= 1 s = a repeat
    'double_loop_share': 0.40,  # a repeat covering >= 40 % of the video at a lag ~ half its length = double-loop file
    'safe_top': 252,            # px (1080x1920). E2A lesson: titles clipped in the top band -> title y >= 252
    'safe_bottom': 1540,        # px. [ASSUME] ~20 % bottom band covered by the Reels caption / buttons
    'safe_side': 60,            # px
    'lufs_target': -14.0, 'lufs_tol': 1.0, 'true_peak_max': -1.0,  # owner rule 10 (2026-11-29)
    'voice_tail': 0.15,         # s: last word must end >= 0.15 s before the program end (audio gate G13)
    'silence_max': 2.9,         # s without voice (visual standard: no silence > ~2.9 s)
}
