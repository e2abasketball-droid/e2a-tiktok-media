# E2AL-019 V5 (Graphics Engine gev2) — state

Owner ask 23 Dec 23:38Z: remake E2A LEARN 001–030 with the new graphics (Opus 5.6 engine, latest version). This file = 019.
Thread: "Rehacer Learn 019: romper presión individual". Branch claude/project-thread-jncoxj (from pdnr9w V3 596d902).

## Base (V4 = V3 picture + A-DROPOUT audio fix, 0 credits)
- Masters repo e2al-019/…_master_V4.mp4 sha256 aba4ce85… (C2PA copy; produced 83fbe60c…). Parts in /mnt/project-files/E2A_LEARN/E2AL-019_BREAKING_MAN_PRESS/V4/.
- Mix for the bridge: `ffmpeg -i V4.mp4 -vn -c:a pcm_s24le mix_v4.wav` (48 kHz mono, 390.10 s). Voice NOT regenerated.
- Props: e2al019.props.json (V3 timing, duration 390.086 s, 53 shots, 24 plays, env cinema, v33).

## Full court: REQUIRED
- manpress coords: y=0 attacked basket, centre line y=14, throw-in baseline y=28. Plays span y −6.5..27.6.
- Most shots look at the backcourt (camera targets y 15–24: inbound, V-cut, screens, protect, jump switch); 11-* and 13-summary use the front court (y≈6).
- Overlays used (ov3): marker 520, ring 50, passDash 33, passLane 15, groupBand 9, route 6, floorText 4, openSpace 4.

## Chapters
| # | title | start s |
|---|---|---|
| 0 | Intro | 0.0 |
| 1 | Introduction | 11.926 |
| 2 | Recognizing man-to-man pressure | 31.886 |
| 3 | Creating separation before receiving | 53.366 |
| 4 | Inbound positioning | 81.536 |
| 5 | Using screens to receive the ball | 108.186 |
| 6 | Protecting the ball under pressure | 131.236 |
| 7 | Changing pace and direction | 159.066 |
| 8 | Passing ahead | 180.646 |
| 9 | Recognizing jump switches | 199.086 |
| 10 | Escaping double teams | 223.576 |
| 11 | Attacking the resulting advantage | 249.186 |
| 12 | Common mistakes | 327.582 |
| 13 | Key takeaways | 363.692 |

## Plan
1. Wait for the Learn→gev2 bridge (thread 001, branch claude/project-thread-76rupw) + full-court opt-in (thread 005).
2. Test render a few stills / one chunk per court half; compare with V4 frames (players, overlays, subtitles white, outro).
3. Full render on V3 engine if frozen and better (≈05:00Z), else V2.1. Mux V4 audio (copy AAC stream if timing equal).
4. QC: duration 390.09, −14 LUFS ±1, TP ≤ −1, STT last 10 s, contact sheet. Push master to masters repo branch claude/project-thread-jncoxj, PR; never replace V4 without owner OK.

## Log
- 23 Dec 23:58Z: inputs located, full court confirmed, state file written. Waiting for bridge commit.
- 24 Dec 00:55Z: branch rebuilt on the FINAL bridge cadee60c (76rupw; engine V3 frozen e1632b5a, pins, full-court floor, shot.again, kits whiteGold/navy). My own fixes 5913eb3/78ed457 are superseded by the bridge's. Full render started: bridge.py → /tmp/e019/v3 → run.sh.

## 24 Dec 15:40Z — DELIVERED (awaiting owner)
- Full render on engine V3 finished: /tmp/e019/v3/master.mp4 (not durable), 390.10 s, 11,703 frames, 388 MB.
- QC: −14.8 LUFS, TP −2.5 dBTP; audio = V4 mix (corr 0.99999); 10 frames compared with V4; lint 0 FAIL.
- Masters: e2a-learn-masters branch claude/project-thread-jncoxj, PR #30, file e2al-019/..._master_V5.mp4,
  sha256 b5f6e7fdf6f3a34991f0819d5f20003ae29c584d866c7fca3dcb2a8b09c792be (verified on fresh LFS pull). V4 kept until owner OK.
- Minor: "5" of "5 SECONDS" floor text hidden by a player ~1:35; "BASELINE" partly hidden in ch. 4.
