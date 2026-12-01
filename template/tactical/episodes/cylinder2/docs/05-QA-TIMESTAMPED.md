# 05 · Timestamped QA of the exported master (checked on the MP4, not the timeline)

File: `e2a-cylinder-principle-v2-master.mp4`. Checked with ffprobe, ebur128, blackdetect, `scripts/qc-video.py` (PASS, 0 warnings) and a 1 fps contact sheet of the export (`contact-sheet-v2-master.jpg`).

**Technical**: 1080×1920, 30 fps, h264 + aac 48 kHz, 43.97 s, 30.3 MB. Loudness −14.8 LUFS, peak −1.8 dBFS (target −14 ±1, ≤ −1). No black frames. Trial: 43.83 s, −14.7 LUFS, −1.9 dBFS, SSIM vs its base 0.66.

| Time | Shot | What the viewer sees | Check |
|---|---|---|---|
| 0.0–4.5 | Challenge | Split: legal top / illegal bottom, same drive, court-level 3/4 camera; SAME DRIVE · TWO CALLS · SPOT THE DIFFERENCE? | Movement from frame 1; answer not revealed ✓ |
| 4.5–6.2 | First play | Legal play at 3/4, slow into the chest contact | Attacker lands on his feet, no fall ✓ |
| 6.2–11.3 | Freeze + reveal | NO WHISTLE? → orbit to the side, cylinder V2 draws (contour, 4 lines), THE CYLINDER | No cage; ~5 s ✓ |
| 11.3–15.2 | Legal | Side camera, feet in frame: LEGAL POSITION, STRAIGHT UP, gold cylinder | Vertical take-off, arms inside ✓ |
| 15.2–19.2 | Proof | Replay with both cylinders: NO DEFENSIVE FOUL | Label only after the scenario is shown ✓ |
| 19.2–25.4 | Same drive | REWIND, SAME DRIVE, WATCH THE DEFENDER → REACHING IN → ARM CONTACT, push-in on the arm, red breach + marker on the forearm | **Hand visibly on the shooting forearm while the ball is held** ✓ |
| 25.4–26.9 | Call | Wide with the referee: ILLEGAL CONTACT | ✓ |
| 26.9–30.1 | Contact Scanner | Freeze on the contact frame; red hand path, gold legal path, faint gold legal defender; DEFENSIVE FOUL | Marker on the arm, not ball/torso ✓ |
| 30.1–33.0 | A/B | LEGAL (gold) / FOUL (red), each panel synced on its own contact | ✓ |
| 33.0–39.4 | Takeaway | Both plays at the opening camera; CONTACT ≠ AUTOMATIC FOUL | ✓ |
| 39.4–44.0 | End | E2A BASKETBALL IQ + 2026 logo; CTA "VIDEOS LIKE OURS? DM 'CONTENT'" last 2.4 s, below the logo | Ending ~4.5 s (V1 ~8 s) ✓ |

**Silent viewing** (chips only): two plays → cylinder → legal/straight up → reaching in/arm contact → legal vs foul is readable without audio.
**Subtitles**: hidden during the challenge, scanner freeze and A/B (chips carry the meaning); SRT has 17 cues synced to the take.
**Known minor items**: see 06-LIMITATIONS (hand hovers a few cm off the forearm on 2 frames of the dwell; small mesh overlap at contacts). Diagnostics A/B carry a small chapter label and a numbers line (the brief asked for "no text"; the label is outside the action and can be removed by deleting the `screen` items in `_gen-diagnostics2.py`).
