# Audio audit of V1 (E2A_How_The_2_3_Zone_Really_Works_9x16_master.mp4)

Method: precise word timings of the raw ElevenLabs take with Scribe (`v1-take-raw.scribe.json`), mapped onto the V1 timeline
through the cut list of `_voice-z23.py`; 10 ms RMS audit (`scripts/audio-gap-audit.py`) on the raw take, the edited voice,
the music bed, the final mix and the audio decoded from the MP4.

## Where each stage stands
| Stage | Finding |
|---|---|
| A. ElevenLabs generation | One take for the whole script (not word-by-word). The model made pauses at every full stop and comma: 0.20-0.42 s inside lines ("top, \| three" 0.42 s where the script had a full stop; "steps out. \| The other four" 0.30; "five defenders, \| one" 0.42) and an emphasis pause with no punctuation ("Watch \| all" 0.24 s). The first long direction tag was read aloud. |
| B. Segmentation (our edit, `_voice-z23.py`) | **Main cause.** The take was cut into 8 lines and re-joined with inserted DIGITAL SILENCE (0.1-1.6 s) and 8 ms fades; breaths and room tone between lines were removed, so every line restarts from dead air. Cut points were placed with the TTS alignment timings, which were up to 0.1-0.3 s off: the cut after "adjusts again." fell **inside "Watch"** (first 50 ms of the word, then 1.6 s of silence, then "...atch"), and the cuts before "Five" and "Follow" clipped the onset of those words. |
| C. Remotion timeline | Not a cause: one continuous `voiceMix` file + one music file from frame 0, no Sequences, no trims, no playback rate. |
| D. Processing | Music generator `silenceBeforePayoff` (audio-mix.json) mutes the bed before the payoff word; combined with the digital-silence gap in the voice this gives **0.18-0.27 s of true digital silence** at 31.8-32.05 s. voice-dynamics has no gate; limiter only on peaks. |
| E. Export | MP4 audio = final mix (difference -57 dB, AAC noise only); packets continuous. |

## Owner intervals
| Interval (s) | What is there | Class | Origin |
|---|---|---|---|
| 04.46-04.96 | "trouble." -> "Two": 0.58 s, digital silence under music | B pause, made artificial (dead air) | Segmentation |
| 06.26-06.60 | "up top, \| three behind" 0.42 s | Grammatical but too long for one phrase | Generation (full stop in script) |
| 07.54-08.06 | "behind." -> "When" 0.60 s, digital silence | Pause made artificial | Segmentation |
| 09.44-09.58 | "to the wing, \| the" 0.20 s | Natural comma pause | Generation (OK) |
| 11.58-11.82 | "steps out. \| The other four" 0.30 s | Breaks one explanation in two | Generation (full stop) |
| 14.68-15.28 | "him." -> "In the corner" 0.63 s digital | Pause made artificial | Segmentation |
| 16.04-16.18 | "corner, \| the" 0.24 s | Natural | Generation |
| 17.78-17.92 | "ball \| while" 0.20 s | Natural breath | Generation |
| 20.60-21.00 | "rim." -> "Reverse" 0.60 s digital | Pause made artificial | Segmentation |
| 24.36-24.70 | **"again." + first 50 ms of "Watch"** | **D artificial: cut inside a word** | Segmentation |
| 24.84-25.20 | 1.6 s inserted digital silence before "...atch" | D artificial | Segmentation |
| 26.66-26.76 | "Watch \| all" model emphasis pause, after the split word | D (perceived) | Generation + segmentation |
| 28.08-28.18 | "defenders. \| Every" 0.36 s | Grammatical | Generation |
| 30.46-30.62 / 30.86-30.96 | release of "positions." then 1.2 s inserted silence | Pause made artificial | Segmentation |
| 31.85-32.02 | voice gap + music strategic silence = 0.18 s digital silence | E digital silence | Processing (music silenceBeforePayoff) + segmentation |

## Fix for V2
New single continuous generation (owner's V2 script, short tags, sentences joined with commas/"while"), used as ONE file:
no line cuts, no inserted digital silence; edit adapts to the voice (audio-first); music bed continuous
(`silenceBeforePayoff` 0 for this video); word timings from Scribe on the final voice; gap audit on every stage.

## Verification with the new audit tool (`scripts/audio-gap-audit.py`, 10 ms windows)
- V1 edited voice: 8 class-E digital silences (every line join, 0.09-1.59 s) + the fragment of "Watch" isolated between 24.37 and 24.69 s.
- V1 final mix: class E at 31.77-32.05 s (0.24 s of true digital silence: voice gap + music `silenceBeforePayoff`).
- V2 voice (raw take as one file): 0 class D/E inside the narration (the only E is the 0.3 s tail pad after the last word, covered by music).
- V2 final mix and V2 MP4 audio: **D 0, E 0**; LUFS -14.0, TP -1.5 dBFS, 0 clipped samples.
JSON reports: `audit-v1-voice.json`, `audit-v1-mix.json`, `audit-v2-voice.json`, `audit-v2-mix.json`, `audit-v2-mp4.json`.
