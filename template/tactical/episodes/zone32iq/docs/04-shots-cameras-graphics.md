# 04 · Shot list, cameras and graphics

**Episode generator:** `template/tactical/episodes/_gen-zone32iq.py --mode M|S`. It writes `build/props-{M,S}.json` (Remotion props) and `build/fit-{M,S}.json` (framing checks).

The engine is Remotion with Tactical3DV2 (three.js). **There is no Blender scene or Blender source**: the cameras are orbit cameras defined in the props.

## Master shot list (31.6 s)
| From (s) | Shot | Camera | Play time | Content |
|---|---|---|---|---|
| 0.00 | hook | A0 → A1, high oblique (pitch 52, yaw −30, fov 58) | alignment | Title "BEAT THE / 3-2 ZONE" visible on frame 0. Hook A line. |
| 2.55 | form | B, front overhead (pitch 22, fov 62) | alignment | Tethers X2-X1-X3 and X4-X5. "3-2 ZONE · THREE UP. · TWO DOWN." |
| 5.40 | circ | C, left-wing oblique | dribble + first pass | Ball moves. O1 cuts through. |
| 7.13 | flash | D, wider oblique | flash + high-post catch | Gold O5 path and "HIGH POST" pin. |
| 10.00 | **rot** | **E → F, one continuous camera move with no cut** | catch → commit → cut → pass → catch | Slow motion (down to 0.077x at the commit). Red "HELP ROTATION" pin only inside the help_commit window. Gold floor opening, gold O4 cut arrow, O5→O4 pass lane. |
| 18.34 | fin | G, low oblique toward the rim | catch → layup → make | "FINISH." chip |
| 20.60 | replay | H, high oblique (pitch 38) | commit → make | Chips "HELP STEPS UP" (red), "SPACE OPENS", "BASELINE CUT" |
| 25.90 | close | CL, front overhead (pitch 22, target y 3.6 so the titles clear the backboard) | end | "ATTACK / THE MIDDLE.", "PUNISH / THE ROTATION.", then the E2A logo and "FOLLOW FOR MORE EUROPEAN BASKETBALL." over the court (no dark end card) |

**Short (21.0 s):** hook (C line) 0 → circ 3.0 → flash 4.28 → rot 7.4 (continuous) → fin 13.29 → close 15.9.

The brief's A-H labels map onto these shots. Camera E is the rotation shot and has no cut, as the brief requires.

## Rules applied from the 1-3-1 lessons
- The title is on frame 0 (reveal "block", hold 2). The 1-3-1 used a mask reveal, which starts empty.
- **Not achieved:** the basket goes in on screen at about 19.8 s in the master (about 15 s in the short). That is later than the 1-3-1 (about 17 s), because of the slow-motion rotation section (8.3 s). The play itself is complete by 4.9 s of play time. If speed to the first basket matters more than the slow-motion explanation, the short is the better version.
- Only one read (no two-read structure) and at most 2 text layers at once.
- No explicit freezes. Slow motion is used instead, so the defence keeps moving.
- Ends on the court, not on a dark card.
- Overhead cameras are centred (V6 family) to avoid the side-light blobs seen in the 1-3-1.
- Each remap segment is at most 1.05x speed (`check_speed`). Nothing is sped up enough to look fake.

## Graphics (Ov3), gated by truth windows
| Graphic | Colour | Window |
|---|---|---|
| 3-2 coverage guide + tethers | white/gold | shape_32 |
| O5 path + "HIGH POST" | gold | o5_flash / hp_catch |
| "HELP ROTATION" pin on X5 | red | help_commit (X5 has already moved 0.3 m toward O5 at > 1.2 m/s) |
| Floor opening behind X5 | gold | space_open |
| O4 cut arrow | gold | o4_open |
| O5→O4 pass lane | gold | lane_open → pass |
| Subtitles with gold keywords | white/gold | whole video |

## Framing
`frame-fit.mts` / `fit-search.mts` were run per shot. The only remaining flags occur during camera transitions. The hoop stays in frame for the whole rotation shot and the finish, which fixes 1-3-1 problem #4.
