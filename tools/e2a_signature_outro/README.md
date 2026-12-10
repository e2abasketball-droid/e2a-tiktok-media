# E2A_SIGNATURE_OUTRO

Reusable E2A Sports branded end screen (v1.0, 8 Dec 2026). First used on *Reel 1 E2A V3*.

**Look:** navy `#0B1C3D` plate · official 2026 "E2A Sports Academy" colour logo
(`assets/e2a_logo_2026_color.png`, transparent, never redrawn) centred at 42 % of frame width ·
soft reveal (opacity + 94 → 100 % scale) · diagonal light sweep masked by the logo's own alpha, with a
logo-shaped bloom that follows the light · ~1 % pulse when the light crosses the centre · slow 0.8 %
settle push · clean hold. No text, no sound. 1.8 s.
Derived from the approved gym-training end screen (29 Nov 2026, same blue/logo/size/sweep), tightened for Reels.

All timings and strengths are in `preset.json`.

## Use

```bash
# 1) Standalone clip for any editor (Premiere/Resolve/Remotion overlay), any size:
python3 tools/e2a_signature_outro/outro.py --w 1080 --h 1920 --fps 30 --out outro.mp4 [--png-dir frames/] [--start navy]

# 2) Append to a finished H.264 video WITHOUT re-encoding it (lossless body):
python3 tools/e2a_signature_outro/append_outro.py --src FINAL.mp4 --out FINAL_SIGNATURE_OUTRO.mp4 [--cut-frame N]
```

`--start black` (default) dips from the source's fade-to-black into the navy plate (0.2 s) with a soft
bloom; `--start navy` starts directly on navy (use after a hard cut).

### How append_outro.py keeps the original untouched
- Cut point: first frame of the trailing black run (YMAX ≤ 20) unless `--cut-frame` is given.
- Video packets 0..cut-1 are stream-copied byte for byte. Requires **no B-frames** in the source
  (checked; otherwise re-encode instead). The outro is x264 with **its own SPS/PPS id (1)**, same
  profile/level/resolution/fps; both parameter sets are written to the MP4 `avcC`, so decoders that
  only read `avcC` (e.g. Apple VideoToolbox) also work. The only byte change in the body is that
  packet 0 carries the outro's SPS/PPS next to the original ones (decoded pixels identical).
- Audio packets are copied untouched; digital silence (same codec/rate/layout) is appended to cover the outro.
- Verification written to `splice_report.json`: decoded body framemd5 identical, `-xerror` full decode,
  decoded PCM identical over the original audio length. The script refuses to finish if the body changed.

Needs: python3, numpy, Pillow, ffmpeg with libx264. Render ≈ 1 min at 2160×3840.
