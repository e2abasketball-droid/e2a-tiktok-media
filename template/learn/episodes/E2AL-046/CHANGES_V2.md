# E2AL-046 V2 · Breaking the Run and Jump Press · audit corrections (13 Dec 2026)

Base: branch `claude/project-thread-mgxks2` @ ea4fd0a2 (E2AL-017 V2 shared SYS rules; it already contains the 046 V1 source).

| Prompt | Action |
| --- | --- |
| C-046-1 (P3, SYS-11) | Voice: "In E2A Learn eighteen," removed from the SAME take (no new voice). `_voice.py` `REMOVE` = raw 14.50–16.41 s (the silence before "In", −90 dB, to the dip before "we", −62 dB; 5 ms fades); "we" → "We". Pause "press." → "We" ≈ 1.0 s. Caption `E2AL-018 BUILT IT · NOW WE ATTACK IT` → `THE RUN AND JUMP PRESS · NOW WE ATTACK IT`. |
| C-046-2 (A-DROPOUT) | Deferred by the owner. |
| C-046-3 (apex 3.45–3.54 m) | No action (under the 4.0 m full-court cap). |
| C-046-4 (P4) | SYS-9: `06-pivot` close camera `C_TRAPW` keeps the outlet O3 in frame (all 10 players inside the frame for the whole shot); `09-m7-bad` starts on `C_MID` (the dribbler is in frame from the first frame) and moves to `C_FRONT` at the attack. SYS-7 reading time (0 short captions): TRIGGER 2/3, MOVE TO SPACE, THE OPEN PASS, FACE THE COURT shortened; the unspoken "THE RIGHT WAY" captions of mistakes 4 and 7 now start at the second sentence. SYS-3: captions moved to the top where the bottom strip covered the ball (167.5 s, 259.4 s). |

Duration 359.6 → 357.72 s (−1.91 s, the removed words). Because the timeline moved, the audio chain was rebuilt with
`_audio.sh` (same take, `music/e2a_music.py` bed regenerated for the new length, voice-dynamics `--preserve`, −14 LUFS).
Plays unchanged (`tactical/plays/e2al46-*.json`). The base `validate.py` three-second check flags the inbounder O4
standing behind the far baseline (y 28.75): false positive (E2AL-025 V2 restricts it to the attacked basket).

Render: `W=/tmp/e2al46v2/chunks CONC=4 bash learn/episodes/E2AL-046/_render.sh`, then `_finish.sh OUT.mp4`.
