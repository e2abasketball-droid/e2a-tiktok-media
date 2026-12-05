# QC: E2A_EUROLEAGUE_NEW_FOULS_2026_FINAL_V01 (2026-12-05)

| Check | Result |
|---|---|
| Format | 1080×1920, 30 fps, H.264 + AAC 48 kHz 256k, 38.20 s (1,146 frames), 33.3 MB (crf 19) |
| Loudness | −14.7 LUFS integrated (target −14 ±1), true peak −1.8 dBTP (≤ −1), fixed gain + limiter, no bus compression |
| qc-video.py | PASS, 0 warnings (after the fix below) |
| Black / frozen video | none (blackdetect 0.2 s, freezedetect 2.9 s) |
| Floor flicker (qc-floor-flicker.py) | 0 blinks; small luma/gold dips only at the designed flashes (contact punch, flagrant tint fade, counter ticks, DISQUALIFIED stamp) |
| Disruptive contact (grab) | hand reaches the jersey from behind at the grab, reaction only after contact (opt-in v33react), min body distance 0.67 m |
| Flagrant contact (arm to shoulder) | probe: hand-to-trunk gap 3 cm during the 0.14 s contact hold, no penetration before or during contact, reaction starts at contact; min body distance 0.58 m |
| Subtitles | word-synced, 2–5 words per unit, white + gold active word, hidden on the end card; SRT matches the burned-in units |
| Graphics vs action | labels top (y ≈ 200), chips bottom (y ≈ 1480), subtitles y 1290; the contact point stays visible in every freeze |
| Trial variant | separate file (3 % zoom, +10 % saturation, +5 % contrast, light sharpen, soft voice EQ): SSIM 0.70 vs master, −15.0 LUFS, TP −1.0 dBTP |

## Fixes during production
- Flagrant strike first landed at neck/head height and glowed on the face; lowered to the shoulder (dz 0.0, out 0.19) and smaller contact glow.
- First full render: the split-screen frames timed out (33 s) → re-rendered in 4 chunks, concurrency 3, 180 s timeout.
- QC found a 0.6 s navy blackout at the end of the flagrant replay (camera passed behind the baseline/through the defender) → camera moved to a side 3/4 view, wider; that chunk re-rendered, QC re-run: 0 warnings.

## Not verified / known limits
- Official EuroLeague sources were unreachable here; the EuroLeague adoption (announced 15 Sep 2026) rests on secondary sources. FIBA rule text verified on the official PDF.
- EuroLeague logo = owner-supplied file (24 Nov upload); permission for commercial/social use NOT confirmed.
- No reference video was received, so no reference analysis was done; edit built from the brief only.
- The athletes are stylised 3D characters (E2A v33 look), not photoreal.
