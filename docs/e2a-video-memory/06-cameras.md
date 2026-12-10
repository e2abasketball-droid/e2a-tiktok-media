# 06 — Camera system

**Lesson that defines the rule:** a camera can look spectacular while failing to explain the basketball. We need both.
Default (visual standard v1): **one clear tactical camera per idea, basket up, behind the offence**; move the camera only
when it adds understanding; no gratuitous orbits or roll; drop any zoom that pushes a relevant player out of frame. [OWNER]

## 1. Model (`template/src/t3d/camera3d.ts`) [CODE]
- `orbit(target | follow players, dist, pitch, yaw, fov, spin?)`. **pitch is measured from vertical**: 1.5–8 ≈ overhead
  (1.5 = perpendicular top-down; 0 degenerates), 40–48 ≈ high 3/4, 56–62 ≈ 3/4, 68 ≈ low. yaw 0 = from behind the
  offence with the basket at the top; yaw ≈ 90 looks across the court (court width vertical, rim on the right — needed
  for full zones in 9:16).
- `pov` = behind one player looking at another (defender-perspective shots, e.g. behind X10 at height 1.7).
- Keys blend in orbit space (log distance, shortest yaw path); `"spin": true` interpolates yaw linearly for orbits > 180°.
- Follow offsets: in tactical cam (yaw 0) a NEGATIVE follow y moves players down the frame. TOP overhead: screen x is
  mirrored; more negative target x moves players LEFT; visible width ≈ 0.31 × dist.
- Limits: ≤ 0.9 m camera travel per frame inside a shot; never below 0.8 m height; never within 0.5 m of the basket
  structure or with glass > 10 % of the frame (`qc-tactical3d`, after the Stagger V2 "camera through the backboard" band).

## 2. Proven framings (reuse as starting points) [OUTPUT]
| Purpose | Camera | Source |
|---|---|---|
| Spain-PnR look (viral) | basket at the top, yaw ~0, high 3/4, short top title | Spain PnR 15 Nov |
| Read frame incl. rim | pitch 56, dist 15.5–17.5 | Veer |
| Stack read | yaw −10, pitch 62, dist 13.2, target [0.85, 9.85] | Stack PnR |
| 2v1 both wide players | orb([−0.7,6.1,0], 18.5, 42, −22) | One more dribble |
| All ten + rim top (3-2 zone) | orb([−1,6.5,0], 24, 50, −10) | Break the 3-2 |
| Corner shooter | centre on the shooter, dist ~7.4 | Gortat |
| Wide corner + paint | dist ≥ 18.5, target x −3 | Gortat |
| Wing action from behind | yaw 30 | Gortat V2 |
| Trap close-up | orb([5.6,0.9,0.6], 10.5, 46) | 1-3-1 zone |
| Hero orbit | 203° spin around the key player, top-down 80° | BLOB V2 |
| Hook in flight | yaw −40 on the skip pass | 1-3-1 V2 |
| Faces | camera on the subject's front side, away from the defender | Hide in games |
| Passer camera | behind the passer toward half court | Hide V2 |
| Top-downs in env cinema | dist ≤ 19, widen fov (above ~20 m white light blobs) | Zero Cut |

## 3. Choosing the camera (rules)
- Oblique **across the passer–receiver line**, never from the passer's back (hides hand-offs). Same side of the axis for
  consecutive shots; case A/B overheads use the **same** framing; no 180° cuts.
- Follow the cutter **and** the screeners (following the cutter alone hides the screen).
- Overheads: the involved group ≥ half the frame width; hold TOP until the key action before easing to TOP_IN.
- CTA: every player fully in or fully out of frame; lower target y moves players down away from the CTA title.
- 9:16 + 8–10 relevant players → width is the binding limit; players render small: accept and tell the owner, or split
  the idea into two shots.
- From the sideline a curl past a screener occludes → replay at yaw −20, pitch ~40.
- Ball tracking between passes: cut on the release, keep the same angle until release + 6 frames; trail fades ≥ 6 frames
  before the receiver's hands.

## 4. Tools (pick numbers, not eyeballing) [CODE]
`fit-search.mts` (grid search for the smallest orbit that keeps listed players' feet+head and ball in the safe frame;
`--rim`), `frame-fit.mts` (whole edit through the blended camera: 0 flagged frames in the 380–1330 px band),
`qc-camera.mts --orbit shot:player:deg --topdown shot:elev:sec` (sweep, elevation, per-frame turn/step, roll),
`cam-probe.mts`/`camera-probe.mts` (per-frame position), `stills.mts` and `remotion still --scale=0.25` on a pre-built
bundle (~16 s/still), projected-separation grids (yaw × pitch × dist) as in `_gen-ddtr2.py`.

## 5. Pending [PROPOSAL]
Floor compass for orientation in orbits; automatic camera selection from play events; keep the ball visible during
orbits (BLOB V2 hid it 0.3 s).

## 6. Mobile-First Tactical Camera (VISUAL SYSTEM V2, 2026-12-10) [CODE] [OUTPUT]
For every situation fit three candidates with `v2_lib.mcam`: C1 = the V1 diagonal (yaw −40, pitch 40, fov 44, all ten players),
C2 = elevated and closer (yaw 0, pitch 38–44, fov 38), C3 = near-overhead (pitch 30; pitch 20 made players < 4 % of frame height).
Record player px and floor px/m (`CAMERA_REPORT`); aim for +15–25 % player size or more versus C1. Basket at the TOP for every
formation and comparison; same camera for the 2-3 and 3-2 versions of a comparison. Split panels get their own camera fitted to the
panel aspect (1080/960). Measured gains in Triple Impact V2: A/B +27–105 %, C overhead formations +1 % (foreshortening) but floor +64 %.
