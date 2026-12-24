
## Progress 24 Dec ~00:50Z
- Bridge 76rupw dd456010 applied to the V5 props: 53/53 shots, every ov3 type mapped, 29 plays baked (bodies.py). Sheet (--step 30, 410 pictures) checked: plays, captions, chapters OK. Exporter needs `--force`: the reel "replay" lint FAILs on Learn shots that reuse a play (expected in Learn).
- Missing in the bridge: shot.screen `pin` (77 in 014: CHASER/WING/GAP/IN FRONT...). Added here as gev2 scene labels (vfx/labels.ts) with opt-in `minPx` so 16:9 words are not drawn at the reel minimum: bridge-pin.patch (apply on 76rupw dd456010). Sent to the 001 thread to absorb.
- Full render started 00:50Z on V2.1 + patch: /home/user/e014work/full (about 2.6 s/frame, ~9 h for 12,275 frames, resumable). If V3 (~05:00Z) is ready and better, re-run there.
