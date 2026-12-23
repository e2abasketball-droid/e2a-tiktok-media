# E2A narration takes — measured (take_metrics.py)

Raw Nathaniel takes (eleven_v4) with take-time word timings; no API call. Pitch = autocorrelation F0 on voiced frames.
Endings: F0 of the last 35 % of the sentence-final word minus the sentence median (st); negative = falling.

| Take | Status | Styles | Words | WPM | Artic. WPM | W/sent | Stop pause med | Comma med | ? med | F0 med Hz | F0 std st | F0 p10-p90 st | Stmt end st | ? end st | Word contrast dB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| iq01v3 | APPROVED REFERENCE, published (Basketball IQ 01 V3) | curiosity_suspense, high_energy_social | 108 | 203.5 | 251.7 | 5.7 | 0.29 | 0.31 | 0.32 | 179.6 | 4.2 | 11.41 | -0.28 | -1.7 | 9.13 |
| iq02 | published (Basketball IQ 02 V2) | curiosity_suspense, high_energy_social | 67 | 177.1 | 234.5 | 4.5 | 0.32 | 0.26 | 0.34 | 166.9 | 4.37 | 12.05 | 0.48 | 2.87 | 7.16 |
| shuffle_v2 | published (Shuffle Cut V2) | high_energy_social, tactical_authority | 77 | 177.7 | 192.7 | 5.5 | 0.2 | 0.08 |  | 198.9 | 4.27 | 11.86 | 0.0 | None | 12.43 |
| z23v2 | 2-3 zone V2 take (zone line; publication of this exact take not verified) | tactical_authority | 86 | 161.7 | 186.3 | 8.6 | 0.4 | 0.24 |  | 149.8 | 4.3 | 11.41 | -1.12 | None | 9.21 |
| hidden_layup_v4 | Hidden Layup V4 (engine reference lineage) | tactical_authority | 58 | 168.4 | 175.7 | 4.8 | 0.237 | 0.054 |  | 165.8 | 4.41 | 11.87 | -5.37 | None | 12.02 |
| tsz2 | Triple Screen Zone Overload V2 | tactical_authority | 107 | 167.8 | 202.3 | 7.1 | 0.34 | 0.28 | 0.43 | 163.1 | 4.53 | 12.12 | 0.59 | 0.95 | 8.34 |
| bhbs | Box Handoff into Back Screen (club example, story element) | tactical_authority, documentary_storytelling | 97 | 175.5 | 216.0 | 6.1 | 0.32 | 0.29 |  | 159.5 | 4.23 | 11.21 | 1.15 | None | 6.82 |
| lastman_v2 | OWNER-CHOSEN (The Last Man V002, delivered) | curiosity_suspense, tactical_authority | 94 | 163.1 | 206.4 | 7.2 | 0.44 | 0.32 | 0.52 | 144.3 | 4.23 | 11.39 | 5.89 | None | 9.64 |
| pointguard_v2 | The Art of Playing Point Guard V002 (aphoristic, reflective) | documentary_storytelling | 73 | 123.6 | 155.9 | 3.6 | 0.305 | 0.04 | 0.12 | 159.1 | 4.59 | 12.74 | -1.3 | 2.8 | 18.07 |
| e2al002 | E2A Learn lesson 002 (16:9 course) | educational_clarity | 780 | 157.8 | 164.0 | 6.3 | 0.08 | 0.04 |  | 140.2 | 4.11 | 11.04 | -0.4 | None | 11.43 |
| e2al008 | E2A Learn lesson 008 | educational_clarity | 843 | 169.1 | 174.7 | 9.3 | 0.047 | 0.054 |  | 132.8 | 4.08 | 10.97 | 0.42 | None | 12.16 |
| e2al012 | E2A Learn lesson 012 | educational_clarity, documentary_storytelling | 802 | 153.2 | 158.1 | 6.0 | 0.12 | 0.08 | 0.1 | 141.5 | 4.1 | 10.99 | 0.88 | -2.36 | 11.83 |
| styles21_tactical_authority | REAL Lab take (21 Dec 2026, styles demo; not published) | tactical_authority | 21 | 164.5 | 187.8 | 5.2 | 0.27 | 0.09 |  | 145.8 | 3.81 | 10.19 | 3.04 | None | 5.76 |
| styles21_curiosity_suspense | REAL Lab take (21 Dec 2026, styles demo; not published) | curiosity_suspense | 20 | 167.1 | 182.9 | 4.0 | 0.245 |  |  | 158.6 | 4.56 | 12.43 | 0.02 | None | 5.64 |
| styles21_documentary_storytelling | REAL Lab take (21 Dec 2026, styles demo; not published) | documentary_storytelling | 21 | 162.2 | 193.8 | 7.0 | 0.47 | 0.24 |  | 129.9 | 4.16 | 11.89 | -4.02 | None | 9.5 |
| styles21_high_energy_social | REAL Lab take (21 Dec 2026, styles demo; not published) | high_energy_social | 20 | 166.4 | 172.4 | 4.0 | 0.21 |  |  | 196.4 | 3.75 | 10.08 | -1.83 | None | 4.94 |
| styles21_educational_clarity | REAL Lab take (21 Dec 2026, styles demo; not published) | educational_clarity | 21 | 146.9 | 171.4 | 5.2 | 0.39 | 0.15 |  | 138.0 | 3.9 | 10.74 | -6.31 | None | 7.4 |

Rows with real=True / use_for_targets=False (e.g. styles21_*) are REAL directed takes measured with an energy
alignment (script_align.py, not TTS / STT); they are listed but NOT used for the per-style targets below.

## Per style (min / median / max over the takes assigned to it)

### curiosity_suspense (3 takes: iq01v3, iq02, lastman_v2)
- wpm_min_med_max: [163.1, 177.1, 203.5]
- artic_wpm_min_med_max: [206.4, 234.5, 251.7]
- words_per_sentence: [4.5, 5.7, 7.2]
- full_stop_pause_median_s: [0.29, 0.32, 0.44]
- comma_pause_median_s: [0.26, 0.31, 0.32]
- question_pause_median_s: [0.32, 0.34, 0.52]
- pitch_std_st: [4.2, 4.23, 4.37]
- pitch_range_st: [11.39, 11.41, 12.05]
- statement_ending_st: [-0.28, 0.48, 5.89]
- question_ending_st: [-1.7, 0.59, 2.87]
- word_contrast_db: [7.16, 9.13, 9.64]
- pause_share: [0.19, 0.21, 0.24]

### high_energy_social (3 takes: iq01v3, iq02, shuffle_v2)
- wpm_min_med_max: [177.1, 177.7, 203.5]
- artic_wpm_min_med_max: [192.7, 234.5, 251.7]
- words_per_sentence: [4.5, 5.5, 5.7]
- full_stop_pause_median_s: [0.2, 0.29, 0.32]
- comma_pause_median_s: [0.08, 0.26, 0.31]
- question_pause_median_s: [0.32, 0.33, 0.34]
- pitch_std_st: [4.2, 4.27, 4.37]
- pitch_range_st: [11.41, 11.86, 12.05]
- statement_ending_st: [-0.28, 0.0, 0.48]
- question_ending_st: [-1.7, 0.59, 2.87]
- word_contrast_db: [7.16, 9.13, 12.43]
- pause_share: [0.08, 0.19, 0.24]

### tactical_authority (6 takes: shuffle_v2, z23v2, hidden_layup_v4, tsz2, bhbs, lastman_v2)
- wpm_min_med_max: [161.7, 168.1, 177.7]
- artic_wpm_min_med_max: [175.7, 197.5, 216.0]
- words_per_sentence: [4.8, 6.6, 8.6]
- full_stop_pause_median_s: [0.2, 0.33, 0.44]
- comma_pause_median_s: [0.05, 0.26, 0.32]
- question_pause_median_s: [0.43, 0.47, 0.52]
- pitch_std_st: [4.23, 4.29, 4.53]
- pitch_range_st: [11.21, 11.63, 12.12]
- statement_ending_st: [-5.37, 0.29, 5.89]
- question_ending_st: [0.95, 0.95, 0.95]
- word_contrast_db: [6.82, 9.43, 12.43]
- pause_share: [0.04, 0.15, 0.21]

### documentary_storytelling (3 takes: bhbs, pointguard_v2, e2al012)
- wpm_min_med_max: [123.6, 153.2, 175.5]
- artic_wpm_min_med_max: [155.9, 158.1, 216.0]
- words_per_sentence: [3.6, 6.0, 6.1]
- full_stop_pause_median_s: [0.12, 0.3, 0.32]
- comma_pause_median_s: [0.04, 0.08, 0.29]
- question_pause_median_s: [0.1, 0.11, 0.12]
- pitch_std_st: [4.1, 4.23, 4.59]
- pitch_range_st: [10.99, 11.21, 12.74]
- statement_ending_st: [-1.3, 0.88, 1.15]
- question_ending_st: [-2.36, 0.22, 2.8]
- word_contrast_db: [6.82, 11.83, 18.07]
- pause_share: [0.03, 0.19, 0.21]

### educational_clarity (3 takes: e2al002, e2al008, e2al012)
- wpm_min_med_max: [153.2, 157.8, 169.1]
- artic_wpm_min_med_max: [158.1, 164.0, 174.7]
- words_per_sentence: [6.0, 6.3, 9.3]
- full_stop_pause_median_s: [0.05, 0.08, 0.12]
- comma_pause_median_s: [0.04, 0.05, 0.08]
- question_pause_median_s: [0.1, 0.1, 0.1]
- pitch_std_st: [4.08, 4.1, 4.11]
- pitch_range_st: [10.97, 10.99, 11.04]
- statement_ending_st: [-0.4, 0.42, 0.88]
- question_ending_st: [-2.36, -2.36, -2.36]
- word_contrast_db: [11.43, 11.83, 12.16]
- pause_share: [0.03, 0.03, 0.04]

