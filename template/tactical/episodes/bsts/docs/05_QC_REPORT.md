# QC report, E2A_Box_Screen_The_Screener_9x16_master.mp4 (11 Dec 2026, commit 1b5b503)

Only checks that were actually run are listed. Claude cannot hear audio: every audio statement is signal analysis or STT.

| Check | Result |
|---|---|
| Format | 1080x1920, 30 fps, 32.36 s, H.264 + AAC 256k |
| Tactical validator tools/bsts_validate.py | 72/72 PASS (box, legal screens, contact, recovery, handoff, STS, cut, lob, finish) |
| scripts/test-play.mts | 30/30 generic checks + all claims PASS |
| qc-handoff.mts | 1 FAIL: O1 fingertip 0.05 m inside the ball at play 5.02 s, 0.24 s before the hand-to-hand exchange (receiver reaching) |
| qc-realism-v33 ball-body (O1, O4, O5) | O4 0; O1 ~1 cm forearm touches (minor); O5 ball brushes the head at release (2-4 cm) and after the make (play 10.1 s, 2 frames); the thigh contact at play 10.8 s is never shown |
| qc-bounds | 103 rows, all top/bottom positions of the approved VISUAL SYSTEM V2 layout (titles y 135, subtitles y 1610, CTA y 1560), same as the 10 Dec reels; 0 frame-edge cuts, 0 right-rail hits |
| Black frames | 0 |
| Floor flicker | 0 blinks (1 dip at the box freeze 2.9 s = BOX SET links appearing) |
| Loudness | -14.1 LUFS integrated, LRA 1.6 LU, sample peak -2.0 dBFS (limiter -2.2 dB; TP <= -1 dBTP) |
| Audio gate e2a_audio_gate.py | OVERALL PASS, 8 events, no WARN |
| Master audio = mix | narration validator render stage PASS (lag 0 ms, SNR 34.6 dB) |
| Script integrity (real STT of the take) | 95/95 words, no repeats, ending PASS ("defense" spelling only) |
| Final 10 s STT (Scribe on the master audio) | "...before the help arrives, the player who started by setting screens ends up finishing the play. That's the power of screening the screener." = approved close, no restart |
| First 3 s | voice at 0.12 s, frame 0 = O5 gold + O2 back screen tag + X5, no logo/music intro |
| No-audio test | titles + subtitles carry the story (contact sheet checked at 1 and 2 fps) |
| Hook previews A-D | 3.2 / 3.46 / 3.54 / 3.2 s, -14.0/-14.0/-14.1/-14.0 LUFS |
| Human listening | PENDING (owner) |

Known limits: finish is a layup (engine has no dunk; the reference finish type is not provable at its resolution). Replay shot
(13.2-16.0 s) runs at 2.3x with the camera far enough to show all ten, so players are small there.
Files: https://github.com/e2abasketball-droid/e2a-tiktok-media/blob/1b5b5035/media/manual/E2A_Box_Screen_The_Screener
