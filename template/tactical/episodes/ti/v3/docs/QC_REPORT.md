# QC report, B V3 Coaching Challenge (31.35 s, 941 fr, 1080x1920 30 fps)

| Check | Result | How |
|---|---|---|
| Script integrity (raw take) | PASS 92/92 words, 0 extra, 0 repeats, ending OK, 3.04 w/s, selfsim 0.56 | Scribe on take + `tools/e2a_script_integrity.py` |
| Script integrity (processed + SRT) | PASS (SRT text = spoken text) | same tool; words = take STT shifted by lead 0.15 s |
| **Final 10 s test (master)** | **PASS**: real STT of master 21.35-31.35 s ends "...Which one would you use?" (use? ends 30.47 s), 0 words after | Scribe on audio extracted from the master (55 cr) |
| Final 10 s test (isolated voice) | PASS: after "use?" max 20 ms RMS −51.8 dBFS (fade), −112.8 dBFS from 30.75 s; 0 frames > −45 dBFS | signal analysis voice.proc.wav |
| Loudness | −14.1 LUFS, peak −2.0 dBFS, LRA 1.7 | ebur128 on master |
| Master audio = mix | PASS, residual SNR 34.8 dB, lag 0 | narration validator, render stage |
| Pauses | PASS: 0 inserted silences, sum of pauses 2.27 s (natural/micro) | narration validator |
| Play speed | all shots 1.0 (freeze 0.42 s on the question = 0); no acceleration | generator speeds assertion |
| Black frames | 0 | blackdetect |
| Floor flicker | 0 bad frames, 0 blinks | qc-floor-flicker |
| Framing | 0 warnings | tactical_framing.check |
| Player size (px) | formation 2-3 203 (C1 84), 3-2 152, hook 150 (100), recap 117 (84.5), split 262/239 | v2_lib.mcam report |
| One ball / animation | reused validated plays (ti_validate 116/116 in V2, plays unchanged) | not re-run on new edit timing |
| First 3 s | 0.0 layup in motion, 0.2 "THEY KEEP SCORING INSIDE." + red rim area + "+2", 1.95-2.37 freeze "HOW DO YOU STOP THEM?", 2.4 five defenders + YOUR CALL | stills |
| Muted test | each step has its own on-screen text (problem, question, 2-3 count, MORE HELP INSIDE, BUT FROM OUTSIDE?, NEXT POSSESSION, 3-2 count, PRESSURE THE WINGS, WATCH THE CORNERS, recap, question) | stills, internal |
| Beginner test | INTERNAL evaluation by Claude only (no real beginner) | see HUMAN_REVIEW_PENDING |
| Perceptual listening | NOT done (Claude cannot listen) | pending human |

Timeline: problem 0-1.95 · question 1.95-2.37 · solution 2-3 2.37-11.15 (2-3 named at ~8-9 s, V2 ~12 s) · visual proof 11.15-14.59 ·
new problem 14.59-17.27 · new solution 3-2 17.27-24.75 · comparison 24.75-29.29 · final question 29.29-30.47, end 31.35 (0.88 s after voice).
Known limits: stands visible at the top of formation shots; recap camera wider (117 px) to keep both zones identical.
