# ZOOM RIP ACTION (27 Dec 2026), Graphics Engine gev2 V3

Owner brief "E2A BASKETBALL - ZOOM RIP ACTION": pindown into a dribble handoff (Zoom Action), then a rip back screen on the first
screener's defender; the first screener cuts, catches and scores. Same family as `SCREENER_THREAT.md` (continuous timeline), new
shot list for a set with two screens and a handoff.

| Piece | File |
|---|---|
| Scenario (both screens LEGAL, rip: X5 loses 2.2 m) | `tools/gev2/tactics/scenarios/zr/gev2-zr.json` -> play `gev2-zr` |
| Edit (12 shots, 28.3 s) | `tools/gev2/pieces/zoomrip.py` |
| Sound (envelope from the brief, E2A library only) | `tools/gev2/pieces/zoomrip_audio.py` |
| Story (cuts, cameras, titles, subtitles, clock) | `tools/gev2/pieces/stories/zoom-rip.json` (+ `zoom-rip.words.json`, real STT) |
| Script (master + 3 alternative hooks, one take) | `template/tactical/episodes/zoomrip/script.json`, take `template/public/zoomrip/take-nathaniel.mp3` |
| Opt-in gold keywords in subtitles | `template/src/gev2/edit/titles.tsx`: `*word*` in a cue paints it gold; cues without `*` unchanged |

```bash
python3 tools/gev2/tactics/scenario.py tools/gev2/tactics/scenarios/zr/gev2-zr.json
python3 tools/gev2/tactics/intel.py template/tactical/plays/gev2-zr.json
python3 tools/gev2/bodies.py gev2-zr --out /tmp/zr/anim                     # pip install scipy
python3 tools/gev2/pieces/zoomrip_audio.py tools/gev2/pieces/stories/zoom-rip.json --voice take_raw.wav --anim /tmp/zr/anim --out /tmp/zr/audio --under 17
python3 tools/audio/e2a_audio_gate.py --events /tmp/zr/audio/sfx/events.resolved.json --music /tmp/zr/audio/bed.wav --mix /tmp/zr/audio/mix.wav
python3 tools/gev2/pieces/zoomrip.py tools/gev2/pieces/stories/zoom-rip.json --anim /tmp/zr/anim --out /tmp/zr/edit0.json --srt /tmp/zr/subs.srt --mix /tmp/zr/audio/mix.wav
python3 tools/gev2/pieces/upgrade.py /tmp/zr/edit0.json /tmp/zr/edit.json --look v3
GEV2_ANIM=/tmp/zr/anim python3 tools/gev2/pieces/placement.py /tmp/zr/edit.json /tmp/zr/placed.json
# then bundle, lint, preview, ULTRA plate (--preset reel --profile ULTRA --budget 520 --segment 300) and overlay.sh, as in SCREENER_THREAT.md
GEV2_ANIM=/tmp/zr/anim python3 tools/gev2/qc/run.py --spec /tmp/zr/placed.json --out /tmp/zr/qc --all
```

## Lessons
- The defence of this scenario is very sensitive: changing the clear path of the handoff giver moved the rip contact by 0.6 s and made it
  illegal. What worked: keep the giver's path, bend the receiver's dribble AROUND the giver (`attack` via 4.4,6.3 -> 3.4,7.3) and let the
  giver clear 0.45 s after the catch. That removed a 26 cm trunk overlap (QC FAIL) and the rip stayed legal.
- Back screen spot: near/toward/want (as LTU2), never a fixed spot (late or illegal). X5 `hug 0.3` = he helps on the handoff (attention).
- Marks like `pin.end` / `rip.end` do not exist while actions run: use `pinuse.shoulder+X`.
- Recap floor words: `Branch.at`/`crowd` and floor painters share one frame here; place words beside the action, not on it.
- An oblique "detail" camera of the rip is crowded (six players within 2 m): a higher, closer view (`detail [-20, 40, 30]`) + stronger calm reads better.
- Passing lane: `passWindow` alone was hard to see at phone size; a gold dashed `pass` line from the release to the catch makes it readable (2 graphics max).
