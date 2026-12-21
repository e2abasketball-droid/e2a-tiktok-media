# E2A Learn V005 — whole-library audio audit (21 Dec 2026)

Agent libfix (TEAM E). 0 ElevenLabs credits. **Nobody listened**: every verdict below is an automated measurement (`VALIDATED_AUTO` at best), not a listening approval.

## Scope and sources

- Current version = highest `V*` folder of each `E2AL-NNN_*` in the project folder (resolver: `audio_audit_all.py resolve`).
- Audio read straight from the project-folder master (single MP4 or `.partNN` streamed with ffmpeg `concat:`), nothing joined on disk.
- 21–22, 044–047, 049 (current = V2, master not in the project folder): audited on the V004 A-DROPOUT candidate, whose audio equals the current V2 audio except inside the filled intro windows (null test in the V004 evidence) → their dropout verdict is "fixed in the V004 candidate", the rest applies to V2.
- 001, 002, 007, 026 (master not in the project folder): audited on `public/e2alNNN/mix.final.m4a` of the episode branch (its ENTREGA says the master audio is that file; not verified against a master here).
- 23 videos BLOCKED: their current master exists only on the owner PC / the deleted masters repo (003, 006, 016, 023–025, 027, 029–043, 048). Their last full audio audits are the 16 Dec cut-word audit (`AUDITORIA_AUDIO_PALABRAS_CORTADAS`, all 60, clean except 001/002/005/009/010/013/014, since fixed) and the V004 dropout table (026, 048).

## Checks (tool `template/learn/tools/audio_audit_all.py audit`)

| Check | Rule | Severity |
|---|---|---|
| Loudness | −14 ±1 LUFS integrated, true peak ≤ −1 dBTP (ebur128) | P1 |
| Clipping | sample peak ≥ −0.1 dBFS or ≥ 3 consecutive samples at ≥ 0.999 | P0 |
| A-DROPOUT | whole mix < −55 dBFS for ≥ 40 ms inside the narration (first word −0.2 s … last word +0.2 s), surroundings playing | P1 |
| Silence | whole mix < −50 dBFS for ≥ 6 s (P0 inside the narration) | P0/P2 |
| Narration gaps ≥ 6 s | from the props words (music plays there; info only, owner rule V-SILENCE "no action") | info |
| Abrupt ending | last 50 ms > −35 dBFS (the file stops while the programme plays) | P1 |
| Clipped words at splice points | see §Clipped words | — |

## Result summary

| Verdict | Videos |
|---|---|
| BLOCKED | 23 |
| P1 | 24 |
| PASS_AUTO | 13 |

Only one class of objective defect was found in the audited masters: **A-DROPOUT in the intro** (the intro pad of the E2A bed leaves a hole at each bar line; where it meets a silent pause of the take the whole mix drops to −57…−78 dBFS for 40–250 ms). 0 clipping, 0 silences ≥ 6 s, 0 abrupt endings, loudness and true peak in spec everywhere (−15.0…−13.9 LUFS, TP −5.5…−1.1 dBTP).

Of the 24 P1 (all A-DROPOUT): 19 now have a V005 candidate version (0 dropouts after, re-audited on the delivered copy; see `AUDIO_FIXES.md`), 056 is report-only (owner listen C-056-2 pending), 001/002/007/026 are BLOCKED (no master video to mux). The 7 V2 videos audited on their V004 candidate (021, 022, 044–047, 049) show PASS_AUTO because the V004 fix is in that audio; their current V2 master still has the dropout until the owner accepts the V004 candidate.

## Per video

| Video | Version | Audio source | Verdict | LUFS / TP | Dropouts (time, length, level, words ‖) | Narration gaps ≥ 6 s | End (last 50 ms) | Candidate / action |
|---|---|---|---|---|---|---|---|---|
| E2AL-001 | V7 | branch mix | P1 | -14.8 / -1.4 | 0:07.88 40 ms -67.2 dB “the zone works, ‖ where it is”<br>0:07.95 90 ms -66.9 dB “the zone works, ‖ where it is”<br>0:09.14 90 ms -70.3 dB “it is vulnerable, ‖ and how five”<br>0:09.24 110 ms -71.7 dB “it is vulnerable, ‖ and how five” | 0 | -135.1 dBFS | BLOCKED: no master video in the project folder to build a candidate |
| E2AL-002 | V6 | branch mix | P1 | -14.7 / -1.1 | 0:05.30 170 ms -71.8 dB “two-three zone defense. ‖ You will learn”<br>0:07.70 140 ms -60.0 dB “every defender does, ‖ how the five”<br>0:09.25 50 ms -75.6 dB “five move together, ‖ and how a” | 5:37.70–5:52.97 (15.27 s) | -133.5 dBFS | BLOCKED: no master video in the project folder to build a candidate |
| E2AL-003 | V4 | — | BLOCKED | | | | | current master not in the project folder nor in this container (deleted masters repo; copy only on the owner PC) |
| E2AL-004 | V7 | master | P1 | -14.9 / -1.7 | 0:08.51 50 ms -64.3 dB “the level, switch, ‖ blitz and Ice:”<br>0:08.59 40 ms -59.5 dB “the level, switch, ‖ blitz and Ice:”<br>0:10.05 110 ms -75.5 dB “blitz and Ice: ‖ how each works,” | 0 | -130.1 dBFS | V8 candidate (`V8` → A-DROPOUT 3→0) |
| E2AL-005 | V5 | branch mix | PASS_AUTO | -14.8 / -1.5 | 0 | 0 | -131.9 dBFS |  |
| E2AL-006 | V4 | — | BLOCKED | | | | | current master not in the project folder nor in this container (deleted masters repo; copy only on the owner PC) |
| E2AL-007 | V4 | branch mix | P1 | -14.8 / -1.4 | 0:05.64 80 ms -59.5 dB “European spacing. ‖ Not where to”<br>0:07.02 60 ms -60.2 dB “where to stand, ‖ but why players” | 7:01.39–7:08.23 (6.84 s)<br>7:28.91–7:36.69 (7.78 s) | -134.4 dBFS | BLOCKED: no master video in the project folder to build a candidate |
| E2AL-008 | V4 | master | P1 | -14.8 / -1.5 | 0:08.88 60 ms -61.9 dB “it, stretch it, ‖ and punish its”<br>0:09.15 70 ms -63.6 dB “stretch it, and ‖ punish its rotations.” | 6:46.33–6:54.32 (7.99 s)<br>7:00.02–7:07.52 (7.5 s)<br>7:13.51–7:20.16 (6.65 s) | -135.2 dBFS | V5 candidate (`V5` → A-DROPOUT 2→0) |
| E2AL-009 | V6 | master | P1 | -14.8 / -2.9 | 0:10.40 50 ms -65.4 dB “penetration, and recover, ‖ together. Five defenders”<br>0:10.48 90 ms -59.6 dB “penetration, and recover, ‖ together. Five defenders” | 6:36.52–6:46.06 (9.54 s)<br>7:07.97–7:16.80 (8.83 s)<br>7:29.26–7:38.28 (9.02 s) | -130.8 dBFS | V7 candidate (`V7` → A-DROPOUT 2→0) |
| E2AL-010 | V6 | master | P1 | -14.9 / -1.1 | 0:05.40 60 ms -58.7 dB “press. Three lines, ‖ one job: slow”<br>0:09.28 90 ms -62.6 dB “sideline, and trap ‖ only when the” | 0 | -132.8 dBFS | V7 candidate (`V7` → A-DROPOUT 2→0) |
| E2AL-011 | V4 | master | P1 | -14.9 / -1.2 | 0:05.48 100 ms -68.8 dB “two, one press. ‖ Two lines and” | 4:55.24–5:03.58 (8.34 s)<br>5:16.07–5:22.87 (6.8 s) | -137.2 dBFS | V5 candidate (`V5` → A-DROPOUT 1→0) |
| E2AL-012 | V4 | master | P1 | -14.8 / -1.4 | 0:03.07 140 ms -78.1 dB “ ‖ The three-two zone” | 0:35.04–0:43.86 (8.82 s)<br>6:25.08–6:36.82 (11.74 s)<br>6:40.47–6:52.40 (11.93 s)<br>6:56.98–7:08.70 (11.72 s)<br>7:12.95–7:23.80 (10.85 s) | -136.7 dBFS | V5 candidate (`V5` → A-DROPOUT 1→0) |
| E2AL-013 | V5 | master | P1 | -14.8 / -1.6 | 0:03.07 200 ms -74.0 dB “ ‖ The one-three-one zone”<br>0:05.47 120 ms -60.3 dB “one-three-one zone defense. ‖ Pressure the ball,”<br>0:09.43 100 ms -65.1 dB “the offense over. ‖ The formation, the”<br>0:09.57 90 ms -66.3 dB “the offense over. ‖ The formation, the” | 0 | -132.7 dBFS | V6 candidate (`V6` → A-DROPOUT 4→0) |
| E2AL-014 | V5 | master | P1 | -14.8 / -1.7 | 0:05.92 40 ms -56.9 dB “a one-three-one zone. ‖ Not one memorized”<br>0:06.00 90 ms -65.1 dB “a one-three-one zone. ‖ Not one memorized”<br>0:12.35 140 ms -62.0 dB “the defense moves. ‖ We built the”<br>0:16.27 130 ms -59.7 dB “we break it. ‖ One defender up”<br>0:16.44 90 ms -60.1 dB “we break it. ‖ One defender up” | 0 | -132.3 dBFS | V6 candidate (`V6` → A-DROPOUT 5→0) |
| E2AL-015 | V3 | master | PASS_AUTO | -14.4 / -1.8 | 0 | 4:38.60–4:51.99 (13.39 s)<br>5:12.84–5:20.96 (8.12 s) | -129.5 dBFS |  |
| E2AL-016 | V2 | — | BLOCKED | | | | | current master not in the project folder nor in this container (deleted masters repo; copy only on the owner PC) |
| E2AL-017 | V3 | master | PASS_AUTO | -14.9 / -1.5 | 0 | 5:39.57–5:49.04 (9.47 s) | -131.4 dBFS |  |
| E2AL-018 | V3 | master | P1 | -14.8 / -1.2 | 0:09.84 120 ms -65.9 dB “every defender: jump, ‖ trap, or recover?”<br>0:10.00 50 ms -61.0 dB “every defender: jump, ‖ trap, or recover?” | 0 | -134.3 dBFS | V4 candidate (`V4` → A-DROPOUT 2→0) |
| E2AL-019 | V3 | master | P1 | -14.8 / -2.5 | 0:08.89 120 ms -59.1 dB “than your defender. ‖ You have to”<br>0:10.17 150 ms -66.3 dB “to be calmer, ‖ and smarter. Chapter” | 4:54.71–5:04.22 (9.51 s) | -133.8 dBFS | V4 candidate (`V4` → A-DROPOUT 2→0) |
| E2AL-020 | V3 | master | P1 | -14.4 / -1.9 | 0:07.28 150 ms -60.5 dB “defense is recovering. ‖ Your job is” | 0 | -129.4 dBFS | V4 candidate (`V4` → A-DROPOUT 1→0) |
| E2AL-021 | V2 | V004 cand. | PASS_AUTO | -14.4 / -1.5 | 0 | 0 | -130.0 dBFS | V004 candidate (V004/MASTERS_AUDIO) still valid: current = its base V2 |
| E2AL-022 | V2 | V004 cand. | PASS_AUTO | -14.3 / -1.9 | 0 | 0 | -125.9 dBFS | V004 candidate (V004/MASTERS_AUDIO) still valid: current = its base V2 |
| E2AL-023 | V2 | — | BLOCKED | | | | | current master not in the project folder nor in this container (deleted masters repo; copy only on the owner PC) |
| E2AL-024 | V2 | — | BLOCKED | | | | | BLOCKED here; V004 measured the same V2 audio: 0 A-DROPOUT |
| E2AL-025 | V2 | — | BLOCKED | | | | | current master not in the project folder nor in this container (deleted masters repo; copy only on the owner PC) |
| E2AL-026 | V2 | branch mix | P1 | -14.9 / -1.4 | 0:05.96 160 ms -62.6 dB “1-2-2 full-court press. ‖ One defender in”<br>0:06.15 90 ms -66.3 dB “1-2-2 full-court press. ‖ One defender in”<br>0:07.44 180 ms -74.7 dB “defender in front, ‖ two in the”<br>0:08.53 50 ms -57.0 dB “in the middle, ‖ two deep. Beat” | 4:25.02–4:39.30 (14.28 s) | -136.5 dBFS | BLOCKED: no master video in the project folder to build a candidate |
| E2AL-027 | V2 | — | BLOCKED | | | | | current master not in the project folder nor in this container (deleted masters repo; copy only on the owner PC) |
| E2AL-028 | V3 | master | PASS_AUTO | -14.5 / -1.1 | 0 | 0 | -129.7 dBFS |  |
| E2AL-029 | V2 | — | BLOCKED | | | | | current master not in the project folder nor in this container (deleted masters repo; copy only on the owner PC) |
| E2AL-030 | V2 | — | BLOCKED | | | | | current master not in the project folder nor in this container (deleted masters repo; copy only on the owner PC) |
| E2AL-031 | V2 | — | BLOCKED | | | | | current master not in the project folder nor in this container (deleted masters repo; copy only on the owner PC) |
| E2AL-032 | V2 | — | BLOCKED | | | | | current master not in the project folder nor in this container (deleted masters repo; copy only on the owner PC) |
| E2AL-033 | V2 | — | BLOCKED | | | | | current master not in the project folder nor in this container (deleted masters repo; copy only on the owner PC) |
| E2AL-034 | V2 | — | BLOCKED | | | | | current master not in the project folder nor in this container (deleted masters repo; copy only on the owner PC) |
| E2AL-035 | V2 | — | BLOCKED | | | | | current master not in the project folder nor in this container (deleted masters repo; copy only on the owner PC) |
| E2AL-036 | V2 | — | BLOCKED | | | | | current master not in the project folder nor in this container (deleted masters repo; copy only on the owner PC) |
| E2AL-037 | V2 | — | BLOCKED | | | | | current master not in the project folder nor in this container (deleted masters repo; copy only on the owner PC) |
| E2AL-038 | V2 | — | BLOCKED | | | | | current master not in the project folder nor in this container (deleted masters repo; copy only on the owner PC) |
| E2AL-039 | V2 | — | BLOCKED | | | | | current master not in the project folder nor in this container (deleted masters repo; copy only on the owner PC) |
| E2AL-040 | V2 | — | BLOCKED | | | | | current master not in the project folder nor in this container (deleted masters repo; copy only on the owner PC) |
| E2AL-041 | V2 | — | BLOCKED | | | | | current master not in the project folder nor in this container (deleted masters repo; copy only on the owner PC) |
| E2AL-042 | V2 | — | BLOCKED | | | | | current master not in the project folder nor in this container (deleted masters repo; copy only on the owner PC) |
| E2AL-043 | V2 | — | BLOCKED | | | | | current master not in the project folder nor in this container (deleted masters repo; copy only on the owner PC) |
| E2AL-044 | V2 | V004 cand. | PASS_AUTO | -14.6 / -2.6 | 0 | 5:30.71–5:41.56 (10.85 s)<br>5:45.30–5:56.18 (10.88 s)<br>5:59.96–6:11.88 (11.92 s)<br>6:16.60–6:28.34 (11.74 s) | -129.6 dBFS | V004 candidate (V004/MASTERS_AUDIO) still valid: current = its base V2 |
| E2AL-045 | V2 | V004 cand. | PASS_AUTO | -14.9 / -2.7 | 0 | 0 | -128.4 dBFS | V004 candidate (V004/MASTERS_AUDIO) still valid: current = its base V2 |
| E2AL-046 | V2 | V004 cand. | PASS_AUTO | -14.9 / -1.5 | 0 | 4:54.51–5:15.98 (21.47 s) | -132.1 dBFS | V004 candidate (V004/MASTERS_AUDIO) still valid: current = its base V2 |
| E2AL-047 | V2 | V004 cand. | PASS_AUTO | -14.7 / -1.1 | 0 | 6:25.63–6:32.11 (6.48 s) | -130.0 dBFS | V004 candidate (V004/MASTERS_AUDIO) still valid: current = its base V2 |
| E2AL-048 | V2 | — | BLOCKED | | | | | BLOCKED here; V004 measured the same audio (V2 = V1 stream copy): 0 A-DROPOUT |
| E2AL-049 | V2 | V004 cand. | PASS_AUTO | -14.9 / -5.5 | 0 | 4:40.30–4:52.01 (11.71 s) | -128.0 dBFS | V004 candidate (V004/MASTERS_AUDIO) still valid: current = its base V2 |
| E2AL-050 | V3 | master | P1 | -14.6 / -2.4 | 0:10.26 40 ms -62.0 dB “the top. This ‖ is Horns: not”<br>0:13.97 120 ms -60.7 dB “start for many. ‖ How to run”<br>0:14.13 90 ms -65.1 dB “start for many. ‖ How to run”<br>0:15.50 140 ms -77.9 dB “to run it, ‖ read it, and” | 6:24.02–6:30.34 (6.32 s) | -130.4 dBFS | V4 candidate (`V4` → A-DROPOUT 4→0) |
| E2AL-051 | V3 | master | P1 | -13.9 / -2.8 | 0:06.54 100 ms -77.8 dB “Not the three-two, ‖ and not the” | 0 | -240.0 dBFS | V4 candidate (`V4` → A-DROPOUT 1→0) |
| E2AL-052 | V4 | master | P1 | -14.5 / -2.3 | 0:05.48 50 ms -57.2 dB “Great defense. A ‖ tough, contested shot.”<br>0:07.21 50 ms -70.3 dB “tough, contested shot. ‖ It misses. And”<br>0:08.21 60 ms -63.9 dB “shot. It misses. ‖ And the offense”<br>0:08.31 90 ms -66.2 dB “shot. It misses. ‖ And the offense”<br>0:10.82 60 ms -65.2 dB “the ball back. ‖ A defensive possession”<br>0:10.92 90 ms -64.6 dB “the ball back. ‖ A defensive possession” | 0 | -130.3 dBFS | V5 candidate (`V5` → A-DROPOUT 6→0) |
| E2AL-053 | V3 | master | P1 | -14.4 / -2.0 | 0:03.07 60 ms -63.1 dB “ ‖ You know what”<br>0:03.18 40 ms -65.2 dB “ ‖ You know what”<br>0:06.90 150 ms -59.9 dB “make one work. ‖ Every assignment, every”<br>0:07.09 50 ms -66.1 dB “make one work. ‖ Every assignment, every”<br>0:08.17 80 ms -57.9 dB “work. Every assignment, ‖ every exchange, every” | 6:03.60–6:14.77 (11.17 s)<br>6:24.32–6:37.27 (12.95 s)<br>6:43.14–6:54.87 (11.73 s) | -131.6 dBFS | V4 candidate (`V4` → A-DROPOUT 5→0) |
| E2AL-054 | V3 | master | PASS_AUTO | -15.0 / -2.2 | 0 | 0 | -135.9 dBFS |  |
| E2AL-055 | V4 | master | PASS_AUTO | -14.9 / -2.8 | 0 | 4:38.70–4:50.22 (11.52 s)<br>5:00.50–5:09.34 (8.84 s)<br>5:19.80–5:28.46 (8.66 s) | -135.0 dBFS |  |
| E2AL-056 | V4 | master | P1 | -14.6 / -2.5 | 0:07.65 50 ms -57.1 dB “becomes a screen. ‖ Two threats in”<br>0:10.26 120 ms -60.9 dB “in one second. ‖ The dribble handoff,”<br>0:10.42 90 ms -67.9 dB “in one second. ‖ The dribble handoff,”<br>0:13.02 180 ms -71.0 dB “the defense's side: ‖ recognize, talk, choose.” | 0 | -126.4 dBFS | report only (owner listen C-056-2 pending) |
| E2AL-057 | V3 | master | P1 | -14.9 / -1.6 | 0:02.08 90 ms -77.9 dB “ ‖ The two-one-two zone.”<br>0:05.82 110 ms -63.6 dB “in the middle, ‖ two on the” | 0 | -136.2 dBFS | V4 candidate (`V4` → A-DROPOUT 2→0) |
| E2AL-058 | V4 | master | P1 | -15.0 / -2.3 | 0:06.42 140 ms -66.0 dB “Two in front. ‖ One in the”<br>0:07.51 60 ms -64.1 dB “in the middle. ‖ Two at home.”<br>0:07.60 100 ms -64.0 dB “in the middle. ‖ Two at home.” | 0 | -132.3 dBFS | V5 candidate (`V5` → A-DROPOUT 3→0) |
| E2AL-059 | V3 | master | P1 | -14.7 / -2.5 | 0:05.68 90 ms -64.7 dB “broken. Now what? ‖ The next four”<br>0:05.81 90 ms -65.4 dB “broken. Now what? ‖ The next four” | 0 | -131.3 dBFS | V4 candidate (`V4` → A-DROPOUT 2→0) |
| E2AL-060 | V4 | master | P1 | -14.2 / -2.3 | 0:04.92 50 ms -59.8 dB “A switch. ‖ Now a small”<br>0:08.65 110 ms -59.4 dB “in the post. ‖ The entry is”<br>0:08.80 250 ms -72.3 dB “in the post. ‖ The entry is”<br>0:12.56 110 ms -60.4 dB “defense moves first. ‖ Today: the scram”<br>0:12.71 90 ms -65.0 dB “defense moves first. ‖ Today: the scram”<br>0:13.80 170 ms -64.4 dB “moves first. Today: ‖ the scram switch,”<br>0:15.10 80 ms -58.6 dB “the scram switch, ‖ and mismatch defense.” | 6:10.35–6:20.79 (10.44 s)<br>6:23.83–6:32.25 (8.42 s)<br>6:36.15–6:43.63 (7.48 s)<br>6:46.21–6:54.51 (8.3 s) | -128.9 dBFS | V5 candidate (`V5` → A-DROPOUT 7→0) |

## Clipped words at splice points

- The 16 Dec audit (all 60 then-current masters; detector + verification against the ElevenLabs take, validated on 004 V4→V5) found remnants/clipped onsets only in 001, 002, 005, 009, 010, 013, 014; those were fixed by 001 V7, 002 V6, 005 V5, 009 V4/V5, 010 V5, 013 V4 and 014 V4 (per their ENTREGAs; the later versions build on them; 009 V6 is a new single take).
- Audio changed after 16 Dec by voice patches (cuts inside measured silences per each ENTREGA; STT on the new lines where stated): 007 V4, 008 V4, 011 V4, 012 V4, 015 V3, 017 V3, 018 V3 (outro), 019 V3, 020 V3, 051 V3, 053 V3, 056 V4 (beep removed), 057 V3, 060 V4.
- V005 copied the 16 Dec verifier as `template/learn/tools/take_edge_verify.py` (importable) and ran it on 019 V3: 26 REMNANT / 41 CLIPPED-ONSET flags, most in stretches whose audio is identical to the V2 the 16 Dec audit found clean → without its manual second step it is not reliable on these mixes. Status **EXPERIMENT**; not used for any verdict. A trustworthy check needs the voice stem (`splice_edge_audit.py` on `voice.wav`, rebuilt by each episode `_voice.py`) or a listening pass at the patch points listed in each ENTREGA.

## Files

- `AUDIO_AUDIT.csv` (one row per video, all measurements); per-video JSON reports were produced in the session (`/tmp/libfix/aud/`), the CSV keeps every number used here.
- Re-run: `python3 template/learn/tools/audio_audit_all.py audit <master or concat:parts> --words <props.json> --id E2AL-NNN --json out.json`.

## Appendix — EXPERIMENT: mix rebuilt from the episode branch (videos without an accessible master)

Status **EXPERIMENT** (not a verdict). For the BLOCKED videos the episode `_audio.sh` chain (`_voice.py` → voice-dynamics → limiter, committed take + committed music, generator replaced by the committed meta) was re-run from the branch files (0 credits) and the rebuilt `mix.final.wav` audited with the same tool. Validation: on 021/022 the rebuild nulls against the real V004 audio outside the fill windows (SNR 38.5 / 37.8 dB, corr 1.000); on 044/046/049 the body matches (corr 0.995–0.997) but the intro differs (corr ≈ 0.33), and 024 has a later `_v2_audio.sh` chain. Rebuilds reproduce the **pre-V004 V1 audio**: 021/022/044/046/049 show the dropout V004 already fixed, and 024/048 show none (V004 measured 0 on the real audio) — so the rebuild predicts the presence of the intro dropout in the source mix but **cannot** say what the current master contains. No candidate is built from it. 025, 039, 043: not rebuilt (no music or no take in git).

| Video | Rebuild verdict | LUFS / TP | Dropouts (rebuild) | Reading |
|---|---|---|---|---|
| E2AL-003 | P1 | -14.8 / -1.6 | 0:03.08 110 ms -62.6 dB<br>0:03.23 60 ms -67.2 dB | likely affected — needs the master |
| E2AL-006 | P1 | -15.3 / -1.5 | 0 | loudness of the rebuild only (no dropout) |
| E2AL-016 | P1 | -14.4 / -2.2 | 0:04.02 50 ms -64.4 dB<br>0:07.82 60 ms -70.9 dB<br>0:09.32 110 ms -79.4 dB | likely affected — needs the master |
| E2AL-021 | P1 | -14.4 / -2.3 | 0:07.52 130 ms -61.9 dB<br>0:07.69 70 ms -66.4 dB | V004 fixed (cand. valid) |
| E2AL-022 | P1 | -14.2 / -2.2 | 0:03.96 50 ms -61.9 dB<br>0:04.25 40 ms -61.1 dB<br>0:05.28 120 ms -60.6 dB | V004 fixed (cand. valid) |
| E2AL-023 | P1 | -14.4 / -2.3 | 0:06.85 50 ms -58.4 dB | likely affected — needs the master |
| E2AL-024 | PASS_AUTO | -14.3 / -2.3 | 0 | agrees with V004 (0) |
| E2AL-026 | P1 | -14.9 / -1.5 | 0:05.96 160 ms -62.4 dB<br>0:06.15 90 ms -66.2 dB<br>0:07.44 180 ms -74.8 dB<br>0:08.53 50 ms -56.9 dB | agrees with branch-mix audit |
| E2AL-027 | P1 | -14.3 / -2.3 | 0:07.53 90 ms -65.6 dB | likely affected — needs the master |
| E2AL-029 | P1 | -14.3 / -2.3 | 0:05.05 110 ms -61.8 dB<br>0:05.20 40 ms -61.9 dB<br>0:10.26 120 ms -61.3 dB<br>0:10.42 50 ms -62.3 dB<br>0:14.50 90 ms -79.6 dB<br>0:16.93 270 ms -72.9 dB<br>0:18.09 120 ms -59.6 dB | likely affected — needs the master |
| E2AL-030 | PASS_AUTO | -14.3 / -2.3 | 0 | likely clean |
| E2AL-031 | P1 | -14.3 / -2.3 | 0:03.99 90 ms -59.2 dB<br>0:06.58 140 ms -59.0 dB<br>0:07.83 50 ms -56.0 dB<br>0:09.21 120 ms -59.8 dB<br>0:09.37 90 ms -66.2 dB<br>0:10.56 70 ms -65.7 dB<br>0:10.67 90 ms -64.8 dB<br>0:15.73 120 ms -60.8 dB<br>0:15.89 40 ms -62.1 dB | likely affected — needs the master |
| E2AL-032 | PASS_AUTO | -14.4 / -2.3 | 0 | likely clean |
| E2AL-033 | PASS_AUTO | -14.4 / -2.3 | 0 | likely clean |
| E2AL-034 | PASS_AUTO | -14.5 / -2.3 | 0 | likely clean |
| E2AL-035 | P1 | -14.8 / -1.6 | 0:05.05 80 ms -63.8 dB<br>0:05.17 90 ms -66.4 dB<br>0:06.66 70 ms -76.0 dB | likely affected — needs the master |
| E2AL-036 | P1 | -14.9 / -1.5 | 0:04.66 120 ms -60.6 dB<br>0:04.82 90 ms -61.1 dB<br>0:08.76 110 ms -67.3 dB<br>0:09.78 220 ms -61.7 dB | likely affected — needs the master |
| E2AL-037 | PASS_AUTO | -14.4 / -2.3 | 0 | likely clean |
| E2AL-038 | P1 | -14.9 / -1.6 | 0:04.73 140 ms -59.9 dB<br>0:08.81 230 ms -74.3 dB | likely affected — needs the master |
| E2AL-040 | PASS_AUTO | -14.5 / -2.3 | 0 | likely clean |
| E2AL-041 | PASS_AUTO | -14.4 / -2.3 | 0 | likely clean |
| E2AL-042 | PASS_AUTO | -14.4 / -2.3 | 0 | likely clean |
| E2AL-044 | P1 | -14.5 / -2.3 | 0:11.72 40 ms -62.6 dB<br>0:13.01 190 ms -74.6 dB | V004 fixed (cand. valid) |
| E2AL-046 | P1 | -14.8 / -1.6 | 0:04.73 40 ms -61.8 dB<br>0:07.54 60 ms -63.8 dB<br>0:11.45 40 ms -60.1 dB | V004 fixed (cand. valid) |
| E2AL-048 | PASS_AUTO | -14.5 / -2.3 | 0 | agrees with V004 (0) |
| E2AL-049 | P1 | -14.8 / -1.6 | 0:07.36 160 ms -74.5 dB<br>0:09.78 140 ms -68.5 dB | V004 fixed (cand. valid) |
