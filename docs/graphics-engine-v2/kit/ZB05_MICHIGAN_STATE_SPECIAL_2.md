# E2A Zone Busters 05 · Michigan State Special 2 vs 2-3 (gev2 V3)

Reel 9:16, 25.3 s, 30 fps. One play, one Nathaniel take, Graphics Engine V3. Owner brief 1 Jan 2027
(`E2A_ZB_05_Michigan_State_Special_2.txt` in the project folder). Not published, no trial version.

## Files
| What | Where |
|---|---|
| Play (scenario, validator PASS) | `tools/gev2/tactics/scenarios/zb05/gev2-msu2.json` → `template/tactical/plays/gev2-msu2.json` (+ `.intel.json`) |
| Zone opt-ins used by the play | `tools/gev2/tactics/defense.py` coverage `shadow` (X5 rides the cutter) and `follow` (X3 chases 1 to the corner) |
| Voice (ONE take, never regenerate) | `template/public/zb05/take-nathaniel.mp3` (natural, 218 wpm) → `take-179a.flac` (the same take at 179.0 wpm with ffmpeg atempo, used) · `take-179.flac` (rubberband, superseded), script `template/tactical/episodes/zb05/script.json` |
| Real STT | `take.stt.json` (natural take), story `zb05-michigan-state-special-2.words-179.json` (Scribe of take-179: the picture is cut on it) and `…words-179a.json` (Scribe of take-179a, the voice in the mix: 49/49 words, every start within 0.02 s of words-179) |
| Edit | `tools/gev2/pieces/msu2.py` + story `tools/gev2/pieces/stories/zb05-michigan-state-special-2.json` |
| Sound | `tools/gev2/pieces/msu2_audio.py` (cine-03 bed 20.5 dB under the voice while he speaks, duck 10 dB, +3 dB after the last word, tail effects raised by story `sound.rel`, 7 library effects, −14 LUFS) |
| Opt-in graphics | painters `zoneShell`, `passOption` (`template/src/gev2/vfx/painters.ts`); REPLAY layer `speed: false` (`template/src/gev2/edit/graphics.tsx`) |

## Voice rate (brief: 165-180 wpm)
Nathaniel read the 49 words in 13.48 s = 218 wpm (3.64 words/s: `e2a_script_integrity` rate FAIL). The take was NOT regenerated:
it is time-stretched once (story `voice`):
`ffmpeg -i take-nathaniel.mp3 -af "aresample=48000,atempo=0.82,atrim=start=0.017,asetpts=PTS-STARTPTS"` → `take-179a.flac`,
16.42 s from the first to the last word = 179.0 wpm (2.98 words/s, integrity PASS with its real STT, narration validator PASS raw /
processed / render, first word 0.10 s). atempo (WSOLA), not rubberband, as ZB-02/07/09/12/13 measured: on this take rubberband 0.82
lost 2.1 LU and shifted the median f0 +2.4 %, and its consonant onsets rose 7.6 dB/5 ms (p99) against 11.1 with atempo and 13.9 in the
raw take. atempo runs ~7 ms earlier than rubberband, so it trims 17 ms (not 24) and the time line stays: every word start of take-179a
is within 0.02 s of `words-179.json` (the first cut was made on the rubberband version), so the picture and the subtitles did not change.

## Commands (from the repo root; scratch in /tmp/ms)
```bash
python3 tools/gev2/tactics/scenario.py tools/gev2/tactics/scenarios/zb05/gev2-msu2.json
python3 tools/gev2/tactics/intel.py gev2-msu2
python3 tools/gev2/bodies.py gev2-msu2 --out /tmp/ms/anim
ffmpeg -i template/public/zb05/take-179a.flac -c:a pcm_s24le /tmp/ms/take-179a.wav
S=tools/gev2/pieces/stories/zb05-michigan-state-special-2.json
python3 tools/gev2/pieces/msu2.py $S --anim /tmp/ms/anim --check                       # sync, real speed, loop, subtitles (+ SPEEDS of the clock)
python3 tools/gev2/pieces/msu2.py $S --anim /tmp/ms/anim --out /tmp/ms/edit/edit0.json --srt /tmp/ms/edit/subs.srt
python3 tools/gev2/pieces/upgrade.py /tmp/ms/edit/edit0.json /tmp/ms/edit/edit.json --look v3
GEV2_ANIM=/tmp/ms/anim python3 tools/gev2/pieces/placement.py /tmp/ms/edit/edit.json /tmp/ms/edit/placed.json --report /tmp/ms/edit/placement.json
python3 tools/gev2/pieces/msu2_audio.py $S --voice /tmp/ms/take-179a.wav --anim /tmp/ms/anim --out /tmp/ms/audio
python3 tools/audio/e2a_audio_gate.py --events /tmp/ms/audio/sfx/events.resolved.json --music /tmp/ms/audio/bed_mix.wav --mix /tmp/ms/audio/mix.wav   # bed_mix = the bed at its mix level (G5b means something)
mkdir -p /tmp/ms/anim_final && cp /tmp/ms/anim/gev2-msu2.anim.json /tmp/ms/anim_final/
cd template && GEV2_ATHLETES=/none GEV2_ANIM=/tmp/ms/anim_final GEV2_SEQ=/none bash scripts/gev2-bundle.sh /tmp/ms/bundle
python3 -c "import json;e=json.load(open('/tmp/ms/edit/placed.json'));e['layers']=[];json.dump(e,open('/tmp/ms/edit/plate.json','w'))"
node scripts/gev2-export.mjs /tmp/ms/edit/plate.json /tmp/ms/plate.mp4 --preset reel --profile ULTRA --serve /tmp/ms/bundle --frames /tmp/ms/fr_plate --budget 420 --segment 180 --force
bash ../tools/gev2/pieces/overlay.sh /tmp/ms/edit/placed.json /tmp/ms/bundle /tmp/ms/fr_plate /tmp/ms/MASTER.mp4 /tmp/ms/audio/mix.wav
```
The plate needs `--force` (the edit lint asks for a REPLAY mark that only the titles pass has). ULTRA ≈ 6.5 s a frame
in the cloud (≈ 80 min). Change a title or a subtitle: edit the story, run msu2 → upgrade → placement, then only
`overlay.sh` (the 3D is not drawn again). A changed camera re-renders only the frames whose signature changed.

## What the edit does (and why)
- ONE forward play clock setup → screen → finish (`Reel.clock()`, shot clock only there): passes and the shot at real
  speed (1x from a frame before the release to a frame after the catch), the running between the passes slowed evenly
  (0.78x with this take) so that 4 catches at the top on "top" and the screen hits X3 on "screen"; the formation stands
  still 1.3 s under the 2-3 shell (`setup_hold`), the hit runs at 0.42x into the decision frame, the picture pauses 2.2 s
  on X3 while "buys one just enough time" is said, the finish comes back to 1x for the skip ("corner", `skip_at` 0.26 s
  into the word), the catch ("Catch") and the shot ("shoot"). `--check` prints SPEEDS.
- Time tables are **densified** (`msu2.dense`: a key every 0.1 s, keys on frames). The renderer bends a time table into a
  monotone cubic (`vfx/time.ts playAt`): with sparse keys a real-time stretch next to a pause eased in and out and ran up to
  1.5x (the replay label read x1.2/x1.5). `film()` and the speed checks read the renderer's curve, sampled on the frames.
- Every camera keeps the brief's free zones: `SAFE = (0.05, 0.16, 0.215, 0.3)` (right 15 % for the app, titles above,
  subtitles below); `CORNER` = floor beyond the left corner so the guard never runs out of the edge.
- Replay from higher on the same side: wide for the 1 ↔ 4 swap, then nearer on O1/X3/O5 for the chase and the decision
  frame with ONE `passOption` 1 → 5. The REPLAY layer hides its speed (`speed: false`): a replay that pauses read x0.0.
- Close: the camera waits under the question (`close_move` 1.1 s) and then lands on the first frame (loop). With the
  camera moving the whole time, `placement.py` REMOVED the question (the rim rose into its room). No end logo: the 2026
  logo is on the floor and the banners; the question stands 2.6 s above the floor logo.

## Music under the voice (brief: at least 18 dB)
Measure it PER SENTENCE and in 3 s windows of speech, not only integrated (ZB-04 note). With `under` 18.5 the integrated gap
passed but "One gives it up and cuts right through the zone." sat 17.8 dB over the bed and the 3 s window across "at the top. /
Watch five" (the falling end of a sentence) 16.5. Story `sound`: `under` 20.5 + `duck` 10 (the deeper duck keeps the replay and
the question, which have no voice, at the same bed level as a flat −1 dB would): every sentence 19.9-25.2 dB, every 3 s window
of speech ≥ 18.3 dB, integrated 20.5; mix −14.1 LUFS, LRA 8.3, TP −2.1. Only the audio is muxed again (`-map 0:v -c:v copy`,
AAC 192k 48 kHz as overlay.sh): the picture decodes to the same MD5.

After the voice the duck lets the bed up 10 dB, and the tail effects (set against the voice) sank under it: in their least-masked band
the net was 6.9 dB, the rewind whoosh 8.6 and the final sting 11.5 dB under the bed, and the gate's G5b saw rises of 0.05-0.6 LU (=
inaudible; give the gate `bed_mix.wav`, the bed at its mix level, or G5b compares against a bed 11 dB too loud). Story `sound.rel`
{net −1, replay −6, decision −14, end −2.5, back_to_start −17} + `outro_lift_db` 3 (smoothstep 0.5 s from the last word + 0.15 s; the trim
and the lift are folded into `bed_mix.wav` before the 24-bit save, peak asserted < 0.99, mixer at `--music-db 0`): net +2.5, whoosh +1.2,
shutter +2.6 dB over the bed in their band, sting −2.0 dB with a 3.4 LU rise (G5b limit 4); replay/question −17.8 LUFS against −13.0
with the voice (ZB-13: −17.7 / −13.1), master −14.1 LUFS, LRA 5.2, TP −2.0.

## Accepted judge findings (reasons)
- camera `too-small` on the wide tactical shots (whole formation in 9:16) and the hero teaser (10-14 % vs 17 %).
- camera `ball-out` in teaser A, the screen shot and the end of the close: those shots follow the point guard / the weak
  side on purpose (the ball is with 2 or 4 off the picture).
- camera `cut-contact` screen → finish: the cut comes after the pause ON the held screen (brief: pause on X3's decision,
  then natural speed); the contact has been seen.
