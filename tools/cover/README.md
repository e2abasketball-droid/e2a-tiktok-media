# E2A Defensive Masterclass — cover template (2026-12-02)

Reusable Instagram Reel cover for every Defensive Masterclass episode. Fixed identity; per episode only the
headline, the pose and the focus change.

| Element | Fixed | Per episode (config) |
|---|---|---|
| Format | 1080×1800 JPG, custom thumbnail (`videoThumbnailUrl`), never a video frame | — |
| Still | clean 3D still from the episode's own props (V2 athletes, `athleteFix`), no overlays, no subtitles | `candidates[]`: play, t, camera (yaw, pitch, dist, fov, z) |
| Depth of field | arena blurred and pushed into navy; players sharp, using the green matte (`athleteFix.matte`, cover stills only) | `cover.blur` |
| Light | navy top for the type, vignette, warm key on the players, soft gold floor glow | `cover.glow` |
| Kit | red trim remapped to E2A gold | — |
| Type | identifier (Inter, gold, tracked, gold rules) / 2-line Anton headline: line 1 white, line 2 gold #C9A24D / gold-framed navy tag | `cover.identifier`, `cover.headline`, `cover.tag` |
| Brand | small 2026 E2A Sports Academy logo at the top | — |
| Safe areas | all text inside the Instagram 3:4 grid crop (y 180–1620) and above the Reel caption area | check `cover-crops-check.jpg` |

## Run
```bash
cd template && npx remotion bundle src/index.ts --out-dir /tmp/bundle-cover
python3 ../tools/cover/dm_cover_still.py ../tools/cover/configs/dm-part01.json --out /tmp/cover   # still + matte (scale 2)
cd .. && python3 tools/cover/dm_cover_compose.py tools/cover/configs/dm-part01.json \
  --still /tmp/cover/still-final.png --matte /tmp/cover/still-final-matte.png --out cover.jpg
```
New episode: copy `configs/dm-part01.json` to `dm-partNN.json`; change `episode_props`, `composition`, the candidate
(play, time and camera; try a few with distinct names first) and `cover.headline` / `cover.tag` / `cover.identifier`.

Pick the pose from a medium shot (players full or knees-up). Close-ups expose the V3.2 mesh limits: faces without
detail, bulky torso and jersey hem.

Part 01: "STOP GETTING / COOKED." · "5 DEFENSIVE FIXES" · contain play t=0.15 s. The defender X1 is in the foreground
from behind, in a low stance with his arm in the lane; the attacker O1 dribbles and faces the camera.
