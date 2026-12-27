# Video 02 V003 "THE EUROPEAN CHALLENGE" Signature Campaign (A + B)

Code only (no footage, frames or player images). Work dir during production: `/tmp/ose8` (ephemeral).

Pipeline: `tl3.py` (20-shot timeline, 36.5 s, voice events = V002A takes +0.50 s) → `build3.py A` (graded base picture, real
59.94 fps slow motion incl. a ramp) → `components/mattes3.py <shots>` → `components/track3.py <shot> <tag> <polygon>` →
`preroll3.py s8:8 s11b:10 t3:8` (B transitions) → `gfx3.py A|B [nosubs] [preview t…]` → `mix3.py A voice` →
`tools/audio/e2a_sound_events.py render events_V003.json` → `mix3.py A final` → gate → mux.
Same audio master for A and B (identical message). Second real make at Pv3 src 4.18 (src 8.4–9.2 is a MISS: never use it).
