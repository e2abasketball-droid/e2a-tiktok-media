# MDS type — gallery photo assets (not committed)

The gallery (`MdsTypeGallery`) uses frames from the E2A founders' own videos (owner material). They are **not committed**
because this repository is public (personal data). Regenerate them locally:

```bash
SRC=/mnt/project-files
OUT=template/public/mds/type
ffmpeg -ss 1.0 -i "$SRC/Video2_Alfred.MP4"       -frames:v 1 /tmp/alfred_1.png
ffmpeg -ss 1.0 -i "$SRC/Video2_Adria1_4 (1).MP4" -frames:v 1 /tmp/adria_1.png
# 1) cover the third-party venue banner (x 690-1035, y 395-775) with a flat dark panel, save JPG q80 (< 250 KB):
#    -> $OUT/alfred_court.jpg, $OUT/adria_court.jpg
# 2) alpha cut-out (offline, python3 -I, venv): rembg + onnxruntime, model u2net_human_seg
#    -> $OUT/alfred_cut.webp, $OUT/adria_cut.webp  (same 1080x1920 framing as the plate)
```
Without these files the photo scenes (LineReveal is photo-free; OccludedTitle, PhotoFillText, Lockup scene) show missing images.
