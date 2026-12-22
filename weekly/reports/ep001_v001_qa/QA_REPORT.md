# QA report — E2A_Weekly_EP001_V001_MASTER.mp4

Generated 2026-12-22T00:17:52+00:00 · automatic result **WARN** · verdict: AWAITING HUMAN REVIEW (never auto-approved)
Counts: {'PASS': 20, 'WARN': 5, 'FAIL': 0, 'NOT_RUN': 0, 'PENDING': 5}

| id | area | level | status | evidence |
|---|---|---|---|---|
| J1 | JOURNALISM | auto | PASS | 12 claims used; not CONFIRMED: none |
| J2 | JOURNALISM | auto | PASS | claims without source: none |
| J3 | JOURNALISM | auto | PASS | window 2026-12-14..2026-12-20; outside: none; no date: none |
| J4 | JOURNALISM | auto | PASS | rumour claims without on-screen RUMOR label: none |
| J5 | JOURNALISM | auto | PASS | headline numbers ⊆ claim numbers; violations: none |
| J7 | JOURNALISM | journalistic_review | PENDING | editor re-reads every on-screen/voice fact against SOURCES.md |
| R1 | RIGHTS | auto | WARN | 15/15 visual assets publishable; blocked: none; open flags: ['watermark_unknown']; handled by label/crop: ['other_club_jersey_risk'] |
| R3 | RIGHTS | auto | WARN | provenance recorded for ['music', 'sfx', 'voice']; missing: none; needs owner confirmation: ['music'] |
| R2 | RIGHTS | auto | PASS | shots showing a photo without burned-in credit: none |
| R4 | RIGHTS | auto | PASS | 19 SFX from E2A library; missing files: none; bounce-like ids: none |
| R5 | RIGHTS | human_av_review | PENDING | owner: personality rights / editorial use of athlete photos, CC BY-SA caption attribution |
| A1 | AUDIO | auto | PASS | integrated -14.0 LUFS (gate −14 ±1) |
| A2 | AUDIO | auto | PASS | true peak -1.3 dBTP (gate ≤ −1) |
| A3 | AUDIO | auto | PASS | silences > 2.9 s (−50 dB): none |
| A4 | AUDIO | auto | PASS | sample peak -1.330795 dBFS (clipping if ≥ −0.1) |
| A5 | AUDIO | auto | PASS | last 0.3 s RMS -47.94547 dBFS (abrupt end if > −35) |
| A6 | AUDIO | human_av_review | PENDING | listen to the full master on phone speakers: voice clarity, music ducking, NO ball-bounce |
| V1 | VISUAL | auto | PASS | black segments ≥ 0.1 s: none |
| V2 | VISUAL | auto | WARN | static holds > 1.5 s (freezedetect @270 px): [{'start': 29.7667, 'duration': 2.1}, {'start': 74.6667, 'duration': 1.7}] — intended holds (end card) need human confirmation |
| V3 | VISUAL | auto | PASS | text y within 200–1560 (layout table from shots.tsx): outside none; unknown types none |
| V4 | VISUAL | auto | WARN | 65 captions; 4 shorter than 0.6 s (min 0.32 s) |
| V5 | VISUAL | auto | WARN | 37 shots, mean 2.10 s, min 0.64 s, max 4.78 s; <0.35 s: 0; >4.5 s: [4.64, 4.78] |
| V6 | VISUAL | human_av_review | PENDING | contact sheet + phone-size review: doubled players, jerseys, legibility, file-photo labels |
| T1 | TECHNICAL | auto | PASS | 1080×1920 |
| T2 | TECHNICAL | auto | PASS | 30 fps |
| T3 | TECHNICAL | auto | PASS | video h264 / audio aac |
| T4 | TECHNICAL | auto | PASS | file 77.533 s vs props 77.541 s (Δ 0.008) |
| T5 | TECHNICAL | auto | PASS | 54.8 MB (5.7 Mb/s) |
| T6 | TECHNICAL | auto | PASS | top-level atoms ['ftyp', 'uuid', 'moov', 'free', 'mdat'] (moov before mdat = faststart) |
| P1 | PUBLISH | publish_authorisation | PENDING | explicit owner order in the thread; trial version (same voice take) prepared |

Human items pending: J7, R5, A6, V6, P1
