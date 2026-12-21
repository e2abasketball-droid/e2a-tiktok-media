# E2A Learn V005 — audio fixes (A-DROPOUT) on the CURRENT versions (21 Dec 2026)

Agent libfix (TEAM E). 0 ElevenLabs credits. All candidates: **PRODUCTION_CANDIDATE + PENDING_HUMAN_REVIEW** (nobody listened; each folder has a 19 s before/after MP3 for the owner). No existing version folder was touched; every candidate is a NEW `V<n>` folder next to the current one, with `ENTREGA_V<n>.md`, `evidence_v005.json` and the listening MP3.

Method: `template/learn/tools/dropout_candidate_build.py` = `mix_dropout_audit.py` (narration span from the props words) → `mix_dropout_fix.py` (fills only the MUSIC bed inside the hole with the same pad of the episode bed, capped at the quiet-bed level; the voice is not touched) → `audio_candidate.py` (video stream copied bit for bit; audio AAC-LC 320k once; null test outside the windows; loudness; dropouts after; byte parts ≤ 400 MiB + sha256 + JOIN_PARTS.txt). Remux mode (050, 052, 058): the V004 fixed audio stream is copied onto the newer video only after proving by a null test that the current audio is the one the V004 fix was built on.

Acceptance (all 19 = yes): video stream md5 identical, 0 A-DROPOUT inside the narration after, −14 ±1 LUFS, TP ≤ −1 dBTP, delivered copy sha256 = produced file. Independent re-audit of the DELIVERED copies with `audio_audit_all.py`: see column "re-audit".

## 1. The 17 V004 candidates + 026 / 056 / 048 / 053

| Video | V004 candidate built on | Current version | V004 candidate | Dropout on current | Action | New candidate | Before → after | LUFS / TP after | Status |
|---|---|---|---|---|---|---|---|---|---|
| E2AL-009 | V5 | V6 (newer) | STALE (older video/audio) | yes (2) | rebuilt on current audio | `V7` | 2 → 0 | -14.9 / -2.8 | PRODUCTION_CANDIDATE, PENDING_HUMAN_REVIEW (re-audit PASS_AUTO) |
| E2AL-011 | V3 | V4 (newer) | STALE (older video/audio) | yes (1) | rebuilt on current audio | `V5` | 1 → 0 | -14.9 / -1.2 | PRODUCTION_CANDIDATE, PENDING_HUMAN_REVIEW (re-audit PASS_AUTO) |
| E2AL-018 | V2 | V3 (newer) | STALE (older video/audio) | yes (2) | rebuilt on current audio | `V4` | 2 → 0 | -14.8 / -1.2 | PRODUCTION_CANDIDATE, PENDING_HUMAN_REVIEW (re-audit PASS_AUTO) |
| E2AL-019 | V2 | V3 (newer) | STALE (older video/audio) | yes (2) | rebuilt on current audio | `V4` | 2 → 0 | -14.8 / -2.5 | PRODUCTION_CANDIDATE, PENDING_HUMAN_REVIEW (re-audit PASS_AUTO) |
| E2AL-020 | V2 | V3 (newer) | STALE (older video/audio) | yes (1) | rebuilt on current audio | `V4` | 1 → 0 | -14.4 / -1.9 | PRODUCTION_CANDIDATE, PENDING_HUMAN_REVIEW (re-audit PASS_AUTO) |
| E2AL-021 | V2 | V2 (same) | **VALID** (V004/MASTERS_AUDIO/E2AL-021, named V3) | fixed there | none (record) | — | V004: see A_DROPOUT_TABLE | V004 values | PENDING_HUMAN_REVIEW (V004) |
| E2AL-022 | V2 | V2 (same) | **VALID** (V004/MASTERS_AUDIO/E2AL-022, named V3) | fixed there | none (record) | — | V004: see A_DROPOUT_TABLE | V004 values | PENDING_HUMAN_REVIEW (V004) |
| E2AL-044 | V2 | V2 (same) | **VALID** (V004/MASTERS_AUDIO/E2AL-044, named V3) | fixed there | none (record) | — | V004: see A_DROPOUT_TABLE | V004 values | PENDING_HUMAN_REVIEW (V004) |
| E2AL-045 | V2 (repo file without suffix) | V2 (same) | **VALID** (V004/MASTERS_AUDIO/E2AL-045, named V3) | fixed there | none (record) | — | V004: see A_DROPOUT_TABLE | V004 values | PENDING_HUMAN_REVIEW (V004) |
| E2AL-046 | V2 | V2 (same) | **VALID** (V004/MASTERS_AUDIO/E2AL-046, named V3) | fixed there | none (record) | — | V004: see A_DROPOUT_TABLE | V004 values | PENDING_HUMAN_REVIEW (V004) |
| E2AL-047 | V2 (repo file without suffix) | V2 (same) | **VALID** (V004/MASTERS_AUDIO/E2AL-047, named V3) | fixed there | none (record) | — | V004: see A_DROPOUT_TABLE | V004 values | PENDING_HUMAN_REVIEW (V004) |
| E2AL-049 | V2 | V2 (same) | **VALID** (V004/MASTERS_AUDIO/E2AL-049, named V3) | fixed there | none (record) | — | V004: see A_DROPOUT_TABLE | V004 values | PENDING_HUMAN_REVIEW (V004) |
| E2AL-050 | V2 | V3 (newer) | STALE (older video/audio) | yes (4) | remux V004 audio (null-tested) | `V4` | 4 → 0 | -14.6 / -2.4 | PRODUCTION_CANDIDATE, PENDING_HUMAN_REVIEW (re-audit PASS_AUTO) |
| E2AL-051 | V2 | V3 (newer) | STALE (older video/audio) | yes (1) | rebuilt on current audio | `V4` | 1 → 0 | -13.9 / -2.9 | PRODUCTION_CANDIDATE, PENDING_HUMAN_REVIEW (re-audit PASS_AUTO) |
| E2AL-052 | V2 | V4 (newer) | STALE (older video/audio) | yes (6) | remux V004 audio (null-tested) | `V5` | 6 → 0 | -14.5 / -2.3 | PRODUCTION_CANDIDATE, PENDING_HUMAN_REVIEW (re-audit PASS_AUTO) |
| E2AL-057 | V2 | V3 (newer) | STALE (older video/audio) | yes (2) | rebuilt on current audio | `V4` | 2 → 0 | -14.9 / -1.6 | PRODUCTION_CANDIDATE, PENDING_HUMAN_REVIEW (re-audit PASS_AUTO) |
| E2AL-058 | V3 (repo file without suffix; no V3 folder) | V4 (newer) | STALE (older video/audio) | yes (3) | remux V004 audio (null-tested) | `V5` | 3 → 0 | -15.0 / -2.2 | PRODUCTION_CANDIDATE, PENDING_HUMAN_REVIEW (re-audit PASS_AUTO) |
| E2AL-026 | — | V2 | — | yes: 0:05.96, 0:06.15, 0:07.44, 0:08.53 (branch `mix.final.m4a`; V004 found 0:05.97/0:07.45 on the master) | **BLOCKED**: the V2 master is not in the project folder (deleted repo / owner PC), no video to mux | — | — | — | BLOCKED |
| E2AL-056 | — | V4 | — | yes: 0:07.65, 0:10.26, 0:10.42, 0:13.02 (V4 kept the V2/V3 intro audio; V4 only replaced a 70 ms beep at 3:08) | **report only** (owner listen C-056-2 pending) | — | — | — | PENDING_HUMAN_REVIEW |
| E2AL-048 | — | V2 | — | not measurable here (master not in the project folder); V004 measured the same audio (V2 = V1 AAC stream copy): 0 A-DROPOUT, one 20 ms dip −59 dBFS at 0:05.53 | none | — | — | — | BLOCKED (master) / V004: no issue |
| E2AL-053 | — | V3 (20 Dec, new patch) | — | **yes** on V3 (0:03.07, 0:06.90, 0:07.09, 0:08.17; V004 found none on V2) | rebuilt on V3 | see §2 | | | |

Note: the V004 candidates of 021, 022, 044–047, 049 are stored only in `V004/MASTERS_AUDIO/E2AL-NNN/` (names `…_V3.mp4`), not as version folders of the episodes; they stay the valid candidates.

## 2. All candidates built in V005

| Video | Base (current) | New version folder | Mode | Fixed points | A-DROPOUT before → after | LUFS before → after | TP before → after | Null SNR outside windows | sha256 (produced file) | Listening clip | Re-audit of delivered copy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| E2AL-004 | V7 | `E2AL-004_PNR_DEFENSIVE_COVERAGES/V8` | wav | 0:08.5, 0:10.1 | 3 → 0 | -14.9 → -14.9 | -1.7 → -1.6 | 48.3 dB | `d343b3fb62c7e764…` | listen_0m08_4s_before_after.mp3 | PASS_AUTO (0 dropouts, -14.9 LUFS / -1.6 dBTP) |
| E2AL-008 | V4 | `E2AL-008_ATTACK_3-2_ZONE/V5` | wav | 0:08.9, 0:09.2 | 2 → 0 | -14.8 → -14.8 | -1.5 → -1.6 | 45.2 dB | `a96c33edf137c67e…` | listen_0m08_8s_before_after.mp3 | PASS_AUTO (0 dropouts, -14.8 LUFS / -1.6 dBTP) |
| E2AL-009 | V6 | `E2AL-009_HELP_DEFENSE_ROTATIONS/V7` | wav | 0:10.4 | 2 → 0 | -14.8 → -14.9 | -2.9 → -2.8 | 43.4 dB | `92621e1cc7772117…` | listen_0m10_3s_before_after.mp3 | PASS_AUTO (0 dropouts, -14.9 LUFS / -2.8 dBTP) |
| E2AL-010 | V6 | `E2AL-010_221_PRESS/V7` | wav | 0:05.4, 0:09.3 | 2 → 0 | -14.9 → -14.9 | -1.1 → -1.1 | 44.5 dB | `383a0e60c652d49a…` | listen_0m05_3s_before_after.mp3 | PASS_AUTO (0 dropouts, -14.9 LUFS / -1.1 dBTP) |
| E2AL-011 | V4 | `E2AL-011_BREAKING_221_PRESS/V5` | wav | 0:05.5 | 1 → 0 | -14.9 → -14.9 | -1.2 → -1.2 | 43.5 dB | `a508342dfa0a3d56…` | listen_0m05_4s_before_after.mp3 | PASS_AUTO (0 dropouts, -14.9 LUFS / -1.2 dBTP) |
| E2AL-012 | V4 | `E2AL-012_3-2_ZONE_DEFENSE/V5` | wav | 0:03.1 | 1 → 0 | -14.8 → -14.8 | -1.4 → -1.4 | 44.4 dB | `9954af1d50184e07…` | listen_0m03_0s_before_after.mp3 | PASS_AUTO (0 dropouts, -14.8 LUFS / -1.4 dBTP) |
| E2AL-013 | V5 | `E2AL-013_1-3-1_ZONE_DEFENSE/V6` | wav | 0:03.1, 0:05.5, 0:09.4 | 4 → 0 | -14.8 → -14.8 | -1.6 → -1.3 | 44.8 dB | `0c2bed8275ae20c7…` | listen_0m03_0s_before_after.mp3 | PASS_AUTO (0 dropouts, -14.8 LUFS / -1.3 dBTP) |
| E2AL-014 | V5 | `E2AL-014_ATTACK_1-3-1_ZONE/V6` | wav | 0:05.9, 0:12.3, 0:16.3 | 5 → 0 | -14.8 → -14.8 | -1.7 → -1.6 | 45.0 dB | `0943f9688ca6f3df…` | listen_0m05_8s_before_after.mp3, listen_0m16_2s_before_after.mp3 | PASS_AUTO (0 dropouts, -14.8 LUFS / -1.6 dBTP) |
| E2AL-018 | V3 | `E2AL-018_RUN_AND_JUMP_PRESS/V4` | wav | 0:09.8 | 2 → 0 | -14.8 → -14.8 | -1.2 → -1.2 | 47.1 dB | `023dcccdc12bb400…` | listen_0m09_8s_before_after.mp3 | PASS_AUTO (0 dropouts, -14.8 LUFS / -1.2 dBTP) |
| E2AL-019 | V3 | `E2AL-019_BREAKING_MAN_PRESS/V4` | wav | 0:08.9, 0:10.2 | 2 → 0 | -14.8 → -14.8 | -2.5 → -2.5 | 44.9 dB | `83fbe60c72b221d5…` | listen_0m08_8s_before_after.mp3 | PASS_AUTO (0 dropouts, -14.8 LUFS / -2.5 dBTP) |
| E2AL-020 | V3 | `E2AL-020_ATTACKING_CLOSEOUTS/V4` | wav | 0:07.3 | 1 → 0 | -14.4 → -14.4 | -1.9 → -1.9 | 43.3 dB | `64cfc67d793a65fa…` | listen_0m07_2s_before_after.mp3 | PASS_AUTO (0 dropouts, -14.4 LUFS / -1.9 dBTP) |
| E2AL-050 | V3 | `E2AL-050_HORNS_OFFENSE/V4` | remux | 0:10.2, 0:13.9, 0:15.4 | 4 → 0 | -14.6 → -14.6 | -2.4 → -2.4 | 45.4 dB | `20b251e10b553d81…` | listen_0m13_9s_before_after.mp3 | PASS_AUTO (0 dropouts, -14.6 LUFS / -2.4 dBTP) |
| E2AL-051 | V3 | `E2AL-051_ATTACK_122_ZONE/V4` | wav | 0:06.5 | 1 → 0 | -13.9 → -13.9 | -2.8 → -2.9 | 42.7 dB | `3a0d4b174733a6f1…` | listen_0m06_5s_before_after.mp3 | PASS_AUTO (0 dropouts, -13.9 LUFS / -2.9 dBTP) |
| E2AL-052 | V4 | `E2AL-052_DEFENSIVE_REBOUNDING/V5` | remux | 0:05.4, 0:07.1, 0:08.1, 0:10.7 | 6 → 0 | -14.5 → -14.5 | -2.3 → -2.3 | 45.3 dB | `0357647ff72efb75…` | listen_0m05_4s_before_after.mp3 | PASS_AUTO (0 dropouts, -14.5 LUFS / -2.3 dBTP) |
| E2AL-053 | V3 | `E2AL-053_2-3_MATCHUP_ZONE/V4` | wav | 0:03.1, 0:06.9, 0:08.2 | 5 → 0 | -14.4 → -14.4 | -2.0 → -1.8 | 45.4 dB | `803b22c3ac889083…` | listen_0m03_0s_before_after.mp3 | PASS_AUTO (0 dropouts, -14.4 LUFS / -1.8 dBTP) |
| E2AL-057 | V3 | `E2AL-057_2-1-2_ZONE_DEFENSE/V4` | wav | 0:02.1, 0:05.8 | 2 → 0 | -14.9 → -14.9 | -1.6 → -1.6 | 44.9 dB | `7e2c7e5aec3b1738…` | listen_0m02_0s_before_after.mp3 | PASS_AUTO (0 dropouts, -14.9 LUFS / -1.6 dBTP) |
| E2AL-058 | V4 | `E2AL-058_212_THREE_QUARTER_PRESS/V5` | remux | 0:06.3, 0:07.4 | 3 → 0 | -15.0 → -15.0 | -2.3 → -2.2 | 43.2 dB | `754551f2edb87499…` | listen_0m06_3s_before_after.mp3 | PASS_AUTO (0 dropouts, -15.0 LUFS / -2.2 dBTP) |
| E2AL-059 | V3 | `E2AL-059_PRESS_INTO_HALFCOURT/V4` | wav | 0:05.7 | 2 → 0 | -14.7 → -14.7 | -2.5 → -2.4 | 43.2 dB | `0c9deb12eddcee67…` | listen_0m05_6s_before_after.mp3 | PASS_AUTO (0 dropouts, -14.7 LUFS / -2.4 dBTP) |
| E2AL-060 | V4 | `E2AL-060_SCRAM_SWITCH_MISMATCH_DEFENSE/V5` | wav | 0:04.9, 0:08.7, 0:12.6, 0:13.8, 0:15.1 | 7 → 0 | -14.2 → -14.2 | -2.3 → -2.3 | 44.3 dB | `7ec0f673e00a82da…` | listen_0m04_8s_before_after.mp3, listen_0m15_0s_before_after.mp3 | PASS_AUTO (0 dropouts, -14.2 LUFS / -2.3 dBTP) |

Full sha256 in each `ENTREGA_V<n>.md` / `evidence_v005.json`. The project folder may add a C2PA box to an uploaded MP4 (seen on 058 V5: joined-part sha differs from the produced file); decoded frames and audio are unchanged.

## 3. Not fixable here (BLOCKED)

- 001 V7, 002 V6, 007 V4, 026 V2: A-DROPOUT measured on the branch `mix.final.m4a` (001: 4, 002: 3, 007: 2, 026: 4 points) but the current master video is not in the project folder → no candidate. Unblock: put the current masters (owner PC copy) in the project folder, then run `dropout_candidate_build.py` (≈ 5 min each, 0 credits).
- 23 videos with no accessible master at all (003, 006, 016, 023–025, 027, 029–043, 048): not audited (see AUDIO_AUDIT.md).

## 4. Owner listening pack

`/mnt/project-files/E2A_LEARN/V005/FIXES/listen/`: one MP3 per candidate (9 s before + 1 s silence + 9 s after, the fix point in the middle of each half), plus `INDEX.md`.
