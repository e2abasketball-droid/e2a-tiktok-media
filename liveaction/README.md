# E2A live-action editing (real footage)

First used for **E2A Inside Basketball: collab Reel V1 + Stories V1** (Barcelona, 2026-11-29).

**Pipeline:**
1. Audit and verify makes: `tools/probe.py`, `tools/contact.py`, `tools/strip.py`. Frame strips from the originals are the proof that a basket was made.
2. Picture: `tools/render_segments.py` reads an EDL (`src/edl_reel_v1.json`, schema `e2a-liveaction-edl/1`) and renders graded 1080×1920 segments with ffmpeg. Speed ramps happen per piece. Concatenate the segments.
3. Graphics: Remotion (`src/InsideBasketball.tsx`) driven by `src/*.timeline.json`. Compositions are `InsideBasketballReel`, `InsideBasketballStory`, `CoverA` and `CoverB`.
   - Put the concatenated picture in `public/` (gitignored).
   - Render: `npx remotion render src/index.ts InsideBasketballReel out/x.mp4 --codec=h264 --crf=15 --muted`. The browser is set in `remotion.config.ts`.
4. Audio: `tools/mix_audio.py plan.json out.wav` places the presenter voice, VO phrases and the edited music, with ducking. Output is −16 LUFS. Mux the audio with ffmpeg.
5. Rim tracking: `tools/track_rim.md`.

**Rules:**
- Never fake a make.
- Keep the real presenter voice.
- Use the official narrator only, and reuse takes.
- No bounce SFX.
- Do not commit footage or frames (the repo is public).
