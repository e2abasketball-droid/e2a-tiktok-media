# E2A Studio launch campaign "Make Your Game Seen": production report V1 (17 Dec 2026)

## Status of each deliverable
| Deliverable | Status |
|---|---|
| Reel A Make Them Stop (normal Reel) `*_Clean_Master.mp4` + `*_Clean_TRIAL_VARIANT.mp4` | **Internal V1, ready for owner review.** Commercially ready only after (1) consent for the real gym clips and (2) the ElevenLabs plan's commercial-use terms are confirmed. |
| Reel B 70,000 Reasons (Trial Reel) `*_Clean_Master.mp4` | Same as A |
| Reel C Built Different (Trial Reel) `*_Clean_Master.mp4` | Same as A |
| `*_INTERNAL_REFERENCE_MUSIC_NOT_CLEARED.mp4` (A/B/C) | **Internal reference only. Do not publish** (uncleared song) |
| `*_No_Reference_Music_Voice_Only.mp4` (A/B/C) | Voice only, for adding licensed music later or in-app |
| 8 Stories, 3 covers, 2 highlight covers | Ready for review (E2A-owned material only; Story 07 needs the native poll added in Instagram) |
| Portfolio teaser 16 s | Ready for review: only 3D, E2A's own reels and an empty court, original instrumental, no people |
| Stems (FLAC): Narration, Music_Original, Music_Reference_UNLICENSED, Full_Mix_Clean, Full_Mix_Reference_UNLICENSED, Music_Free_Mix | Delivered |
| Founder / Club Laietà footage | **Awaiting footage** (not found in Drive or on the linked PC). See the recording brief |

## How it was made
- **Scripts:** brief scripts A/B/C, unchanged except for removed ellipses (continuous narration standard). Circular hook: each take was generated with the
  opening line repeated at the end, so the last sentence keeps its run-on intonation. The edit cuts just before the repeat. The video loops into its own first line
  (A: "...makes your organisation special," → "Your best content might not exist yet."; B: "And that's why" → "70,000 people didn't follow us by accident";
  C: "ask yourself:" → "What if your sports content could look like this?"). Visual loop: A ends on the exact frame its first shot starts on; B ends on the 70,000 counter; C ends on the opening 3D shot.
- **Voice:** Nathaniel (E2A permanent narrator), eleven_v4, one take per reel (A 332.5 cr, B 319 cr, C 305.5 cr). Verified with ElevenLabs Scribe (0 cr) and with an independent local Whisper model,
  including the last 10 s of every master: the spoken text matches the script word for word.
- **Music:** the reference (Who's Lovin' You, neverbadagain Hoodtrap Remix, Jackson 5) was analysed (`07_AUDIO_ANALYSIS/E2A_Studio_Music_Analysis.json`: 105.6 BPM grid, intro 0–2 s, groove 2–36.6 s, breakdown 36.6–40.4 s).
  It is NOT cleared. A clean original instrumental was generated with ElevenLabs Music (60 s, 450 cr), time-stretched by 0.9809 so it sits on the same 105.6 BPM grid, and its drop placed on the same edit point as the reference groove, so the cut works with both.
  Drop points: A 2.84 s, B 3.56 s, C 2.92 s (the second sentence of each script). Cuts follow sentence starts; the "club / academy / brand" sequences cut on the voice.
- **Mix:** voice first. Voice −15 LUFS, bed −17.5 LUFS before ducking, sidechain ducking measured at 6.4–8.4 dB under speech (≈9–11 dB voice over music). Masters −14.0 to −14.2 LUFS, true peak ≤ −1.5 dBTP. No ball-bounce or sneaker SFX; no SFX at all.
- **Picture:** new Remotion composition `template/src/studio/StudioReel.tsx` (one picture at a time, phone frame shows ONE E2A reel, white minimal subtitles, Barlow type system, navy/gold).
  New clean Twirl Action V2 3D plates (no titles, look2) rendered for this campaign. Signature effect: real court → digital court wipe (OSE empty court → E2A 3D court).
  Real clips: gym training reel (text-free windows only), OSE empty court. E2A's own reels (Twirl, X-Out, 1-3-1, Stack PnR, Hide in Games, Eurostep, Break the Zone, Zone Comparison) appear only inside the phone frame as portfolio.
- **Your identity** is shown with a generic crest labelled CONCEPT · FICTIONAL CLUB. No real club, athlete or league is shown or implied.

## QC (signal-based; Claude cannot hear audio, so an owner listening pass is still needed)
All 21 videos: H.264 1080×1920 30 fps, AAC 48 kHz, −14 LUFS ±1, TP ≤ −1 dBTP, no black segments. Trial variant SSIM 0.72 vs master. Full detail in `E2A_Studio_Quality_Control.json`.
Known limits of V1: the real footage is thin (one gym reel, empty-court clips); a few real shots are slowed (0.65–0.9×) to avoid burned-in text; the phone-frame portfolio clips keep their original small subtitles.

## Shot replacement map for V2 (after the recording brief)
| Reel | Time | Now | Replace with (brief shot #) |
|---|---|---|---|
| A | 0.0–2.8 / 34.6–36.4 | empty OSE court (mono) | founder walking into the empty court (1) |
| A | 22.3–23.4 | gym hoodie clip | founder over-the-shoulder on a laptop (2) |
| A/B/C | real→digital wipe | OSE empty court | Laietà wide static play (4) → same play in 3D |
| B | 29.2–30.4, C 30.8–31.9 | concept crest | Laietà crest/jersey with the club's OK (6) |
| C | 17.7–18.9 | gym hoodie clip | coach whiteboard close-up (3) |

## Credits spent (ElevenLabs, standing owner approval)
Voices 957 cr + music 450 cr + Scribe 0 cr = **1,407 cr**. Nothing purchased; no licences bought; nothing published or sent.

## Re-render
`python3 campaigns/E2A_STUDIO_CAMPAIGN/tools/gen_reels.py && gen_stories.py && tools/mix.py && tools/render_all.sh && tools/mux.sh && tools/qc.py` (plates: `TWIRL_SET=v2 _gen-twirl-v2-plates.py --clean --look2`, frames 0-109, 178-372, 438-628, 630-737).
