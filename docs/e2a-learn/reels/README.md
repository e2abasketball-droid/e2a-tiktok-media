# E2A Learn reel generator (V004, workstream 10)

Turns the 60 long E2A Learn masterclasses (16:9, 5-8 min) into **independent 25-45 s 9:16 reels**: strong hook, ONE tactical
idea, the master's validated play shown with a mobile-first camera, continuous Nathaniel narration, word-timed captions,
max 2 tactical overlays, complete close (question + CTA + 2026 logo). Not arbitrary cuts: every reel is a self-contained
concept segment with a clear play and a read. **Nothing is published or scheduled. Every output is REVIEW_REQUIRED (coach)
and needs owner approval + human listening.**

## Pipeline

| Step | Code | Output |
|---|---|---|
| 1 Segment detector | `tools/learn_reels/segments.py` (`detect_all`) | every window of consecutive shots inside one chapter, scored 0-100 (read / play / visual / fit / standalone) |
| 2 Concept selection | `segments.select` | best window per chapter, greedy by score, max 1 per episode, dedupe (concept tokens Jaccard >= 0.5, or same play family + overlap) |
| 3 Hook proposals | `tools/learn_reels/hooks.py` | 6 template hooks in >= 4 categories (contrast, mistake, question, challenge, pov, rule), hard constraints (3-10 words, <= 60 chars, no stats/digits except formations, no AI / "in this video" / NBA claims); the curator picks |
| 4 Script adaptation | `tools/learn_reels/script.py` | auto draft from the master sentences; checks: 55-90 words, sentences <= 16 words, hook = line 1, tags via `tools/narrator.py` (continuous, <= 2 tags, <= 12 words), no digits, support vs master narration >= 0.6 (else REVIEW_REQUIRED), est. 25-45 s |
| 5 Vertical edit | `tools/learn_reels/vertical.py` | Tactical3D props: beats anchored on narration phrases, master shot's play window replayed at 0.45-1.0x, mobile-first C2 camera (yaw 0 = basket up, pitch 38) fitted on the beat's focus players + rim inside the mobile safe box, gentle push-in, markers + max 2 reused master overlays, one title/chip per beat, end card |
| 6 Subtitles | `tools/learn_reels/subtitles.py` | 2-4 word blocks from the REAL Scribe words, no overlap, formation names as digits, SRT |
| 7 Audio | `tools/learn_reels/audio.py` | Audio System V2: the take as is + lead-in + end card, light polish, original E2A bed (`music/e2a_music.py --no-sfx`, owned) 14 LU under the voice, one fixed gain to -14 LUFS + limiter (TP <= -1) |
| 8 QC | `tools/learn_reels/qc.py` | duration, script, integrity (real STT), narration validator raw/processed/render, loudness, silence > 2.9 s, no-bounce, captions, overlays <= 2, play speeds, frame-fit, last 10 s |
| 9 Export | `python3 -m tools.learn_reels deliver <slug>` | `/mnt/project-files/E2A_LEARN/V004/REELS/<slug>/`: master, trial variant (`trial-variant.sh`), SRT, cover, previews, contact sheet, QC.md, audio, script |

## Commands (repo root)

```
python3 -m tools.learn_reels concepts-md              # docs/e2a-learn/reels/CONCEPTS.md (20 concepts)
python3 -m tools.learn_reels check-script <slug>      # before any paid generation
# ONE ElevenLabs take: python3 tools/narrator.py params template/learn/reels/<slug>/script.json -> creative_generate_speech
#   (estimate_only first, generations_count 1, never retry) -> download take-raw.mp3 -> attach the take URL to the flow
#   (creative_attach_reference_file) -> creative_transcribe_audio on THAT node (real Scribe) -> scribe-words.json
#   NOTE: transcribing directly from the TTS node returns the TTS alignment (identical words incl. the [tag]), not real STT.
python3 -m tools.learn_reels voice  <slug>            # words.json (reel time, from STT) + voice.wav
python3 -m tools.learn_reels audio  <slug>            # voice.proc.wav, music.mp3, mix.final.wav (-14 LUFS)
python3 -m tools.learn_reels props  <slug>            # /tmp/reels/<slug>/props.json + req.json + meta.json
python3 -m tools.learn_reels render <slug>            # 240-frame chunks, each under flock /tmp/e2a_render.lock, --concurrency 2, muted + mix muxed
python3 -m tools.learn_reels qc     <slug>
python3 -m tools.learn_reels deliver <slug>
python3 -m pytest tools/learn_reels/tests -q
```

Render composition: the existing `Tactical3DV2` (1080x1920, duration from the episode prop), `--public-dir` = the main
checkout's `template/public` (audio assets in `template/public/learn-reels/<slug>/`, untracked).

## Reel plan format (`template/learn/reels/<slug>/plan.json`)

`{slug, episode, title, voice, track, drop_phrase, payoff_phrase, end_card:{lines, gold}, keywords, beats:[{id, anchor (first
words of the beat in the take; beat 1 starts at 0), shot (master shot id), play_from/play_to (optional play seconds), focus /
focus_add (player ids for the camera), cam (C2|C3), keep (overlay types), title, gold, accent, chip, chip_tone, scrim_end}]}`

## Known limits

- Hooks are templates; the final hook is human-curated (as for the 3 rendered candidates).
- Overlays are reused from the master shot (max 2 by priority); no new tactical graphics are authored.
- The master's last-10 s STT is proven indirectly (master audio == mix by residual, words = real STT of the uploaded take); a
  direct STT upload of the rendered master needs a public URL (not available without pushing).
- Human listening, phone viewing and coach review are always pending until a person does them.
