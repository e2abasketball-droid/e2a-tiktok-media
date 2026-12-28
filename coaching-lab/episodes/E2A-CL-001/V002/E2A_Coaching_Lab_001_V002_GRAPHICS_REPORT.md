# Graphics integration report · Coaching Lab 001 V002

## Which engine
The newest graphics line of the project: **Graphics Engine V2.1 with the V3 floor and basket** (`template/src/gev2`, branch `claude/project-thread-b1vo7c`, commit `0994474`, 23 Dec 2026).
It is three.js inside Remotion, rendered on the processor. **It is not Unreal Engine:** E2A has no Unreal project with this drill, and the V2.1/V3 line is the one that has been tested in E2A films.
V001 used the older engine (Tactical3D, "v33" athletes).

## Used in this film
| Part | What it gives | Where to see it |
|---|---|---|
| V2.1 bodies: foot planting, two-hand catch, ball in the hand, dribble refit | believable runs, stops and passes | 10.9–13.0, 27.0–28.3, 36.0–38.0 |
| V2.1 light, skin, clothes, shoes, eight different players | people the coach can tell apart; each keeps his number when he changes team | whole film |
| V3 floor (varnish, grain, soft reflections) and V3 basket and net | court that looks like a gym floor, net that moves with the ball | 3.4–4.4, 14–15.6, 30.3–31.4, 44.1–45.5 |
| Two looks on the same play: `socialV21` (player level) and `tacticalV21` (elevated) | one repetition can be felt and then understood | 25.4 against 27.0 |
| Camera solver (`see`, `follow`) | finds the pose that fits the named players inside the free part of the picture | every shot |
| Calm light | what does not matter goes darker when the picture stops | 2.0–3.4, 18.8–19.7 |
| Floor graphics that lie on the wood: rings, lanes, spacing lines, routes | explained on the floor, players walk over them | 6.7–8.3, 16.1–17.3, 33.6–35.7 |

## New in the engine, all opt-in (nothing changes in older films)
| Addition | File | Use |
|---|---|---|
| Second basket at the other end (`arena.basket2`) | `Arena.tsx` | a full-court drill needs two real baskets |
| Running lanes (`lanes`) | `floorLayer.ts` | three lanes as one graphic |
| Words over players (`roles`) | `edit/reel.tsx` | OPEN, TOP, RIM, #4 ATTACKS, #1 ALONE: drawn on the finished picture, so they stay sharp. The older in-scene labels were blurred by the lens effect and were replaced |
| Shade that holds between two titles (`join`) | `edit/reel.tsx` | removes a flash of brightness that the draft showed at 19.0 s |
| Floor graphics over the whole court (`court.reach`) and a solid route (`ghostRoute` with `solid`) | `floorLayer.ts`, `Court.tsx`, `vfx/painters.ts` | the graphics layer ended just past half court: the attack routes of the transition were cut and the ring under #4 was missing. Found in the final render, fixed there |
| Coaching Lab format | `tools/gev2/pieces/coaching_lab.py` | the reusable template |

## Left out, and why
| Not used | Reason |
|---|---|
| Unreal | no E2A project for it; a new pipeline would not have been validated |
| V3 light presets | tested on this film: pale patches of light under small players on the varnish. The V2.1 light stays, reflections of the light banks are turned down |
| V3 hands and the last round of leg work | still in tests in the engine thread on the day of production |
| Motion blur tier (`ULTRA`) | several times slower to render; the action reads without it |
| Ball trail on every pass | together with the ring and the title it made three graphics; it stays only where the pass has no other mark |
| Holograms, heat maps, statistics panels | they decorate, they do not tell the coach what to do |

## Untouched
The V001 film, its plays, its narration, its Remotion compositions and all shared animation assets are as they were. V002 has its own plays (`cl2-*`), its own voice take and its own folder.
