# REFERENCE_23_ZONE_ANALYSIS: E2A "How to beat the 2-3 zone" V6.0

Source inspected (2026-11-30): `template/tactical/episodes/zone23v6/build/e2a-how-to-beat-23-zone-v1-master.mp4`,
its episode JSON (`build/ep-A.json`), word timings (`build/ep-A.words.json`), spans (`build/spans-A.json`),
music report (`music-report-A.json`) and QC (`build/qc-A/qc-video.json`). Values were measured, not recalled.
This is the version published on IG and TikTok on 29 Nov (IG reel DgUvpQmJ_Fp).

| Item | Measured |
|---|---|
| Duration | 28.79 s, 1080×1920, 30 fps, H.264 + AAC 48 kHz mono, 11.2 Mb/s |
| First frame | Elevated 3/4 oblique (pitch 52°, yaw −20°, dist 14.9 m, fov 66) of the half court with all 10 players already in a 2-3. The "E2A SPORTS" stamp is visible at frame 0. The title starts revealing at frame 0 (mask reveal) |
| Hook (0–2.56 s) | Title "STOP PASSING / AROUND IT." (gold line 2) over the ball being swung around the perimeter (white dotted ballPath O1→O3), with the zone coverage shapes drawn on the floor |
| First sentence | "Stop passing around the two-three zone!" (0.07–2.4 s). It names a mistake the viewer makes, as an imperative |
| Shots | 9 shots: hook, zone, here, choose, shoot, dump, kick, recap, close. Starts: 0, 2.56, 5.86, 9.67, 12.27, 15.07, 17.73, 21.93, 24.78 s |
| Camera changes | 8 shot boundaries, but only 3 are hard cuts (dump, kick, close). The rest are eased camera moves (0.35–0.65 s) from one rig to the next. ffmpeg `scdet` (threshold 12) detects only 1 cut (24.8 s), which confirms that most transitions are continuous moves, and that the dump/kick cuts land on nearly identical frames (rewind to the same catch) |
| Shot durations | 2.56 / 3.30 / 3.82 / 2.60 / 2.80 / 2.66 / 4.19 / 2.85 / 4.01 s (mean 3.2 s) |
| Camera rigs | Oblique 3/4 (pitch 52, yaw −20) → centred overhead (pitch 10, yaw 0, dist 19, fov 74) → closer oblique (pitch 44, dist 11.6) → side-high (pitch 62, yaw −40/−30, dist 9.8–14) → overhead recap (pitch 16) → oblique close (pitch 46). The basket stays at the top of frame in every shot |
| Freezes | 4 frozen spans totalling 7.84 s (27 % of the video): catch 0.63 s, choose 2.50 s, recap 2.50 s, close 2.21 s |
| Graphics | Coverage shapes (scheme 2-3m) with active-player keys; markers; gold route and spot; passLane; openSpace; shotWindow; closeout; covGhost; glow. Screen layer: stamps, mask-reveal titles (Anton, 104–112 px, y 250), pins (HERE / MIDDLE / LOW / UP / HELP), numbered section labels (01 STAYS LOW, 02 STEPS UP, 03 COLLAPSES), chips (SHOOT IT. / DUMP IT. / KICK IT.), "RESET · SAME CATCH" stamps, freeze badge, logo |
| Characters | 10 v33 athletes; offence white/cream, defence navy with numbers; env "cinema" (dark arena, light wood court, navy paint) |
| Defence | 2-3m scheme: X4 is the MIDDLE defender who has to choose; X5 is the corner/low defender who collapses in read 3 |
| Narration rhythm | 69 words in ~27.8 s (≈2.5 words/s) with deliberate pauses ("HERE...", "If he stays low..."). Nathaniel, eleven_v4, one take, per-line tags (urgent → quick → confident → slower → strong → excited → fast → controlled → punchy) |
| Subtitles | Block subtitles at y 1400, word groups 6/9/12/7/6/7/9/4/9, white caps with gold keywords (20 keywords), commas kept |
| Music | Licensed E2A cine-09 (ElevenLabs Music, E2A account), offset 0.56 s, ducked 4 dB under the voice, bed −26.8 LUFS; musical hits aligned to 13.6 / 16.2 / 19.8 / 22.1 s (the read reveals) |
| SFX | None (`autoSfx: false`); no ball-bounce sound |
| Ending | Replay of the entry into the catch with "MAKE THE ZONE / CHOOSE." and the E2A logo over the frozen court (last 2.2 s). It does not end on a dark card |
| Loudness | −16.0 LUFS integrated, −1.5 dBTP (made before the −14 rule of 29 Nov; legacy, not re-rendered) |
| Render config | Remotion `Tactical3DV2`, `athleteRenderer: v33`, `pinV2`, env cinema, gradeBottom 0.3, tail 1.0 s, CRF 16, `--gl=swangle`, muted video + separate mixed audio |

## What the 2-3 does well (measured, to keep as principles, not to copy)

1. The first sentence is an imperative about a mistake, readable in 2.4 s.
2. Every shot keeps the same court orientation (basket at the top), so the viewer never re-orients.
3. Camera transitions are mostly continuous moves, not cuts: the action reads as one possession.
4. One catch is the centre of the story; the "choice" is shown on court by one named defender.
5. Text layers are short (one to three words) and appear in rhythm with the narration.
6. It ends on the court with the takeaway and the logo, not on a dark card.

## What not to repeat in the 3-2

The 3-2 must not copy this sequence (rewind + three branches + recap). It uses one continuous scoring action
with a single replay, as asked in the V5.0 brief.
