# Reusable components (repo e2a-tiktok-media, branch claude/project-thread-difcbo)
- template/tactical/specs/_gen-tsz.py — triple-screen overload generator; three reads from one decision state; writes ZONE_OVERLOAD_DECISION_STATE.json (positions, velocities, screens).
- tools/tsz_validate.py — tactical checklist on engine dumps (screen legality, blind angle, 2v1, identical pre-decision, pass lanes).
- tools/reference/overhead2d_v.py — vertical 2D reconstruction renderer (basket on top, trails, zone lines, screen bars, captions).
- template/tactical/episodes/_gen-tsz-reel.py — audio-first reel; helpers: sim() SEQUENTIAL SCREEN IMPACT SYSTEM (floor T aimed at the defender + contact ring + SCREEN n pin), two_v_one() dynamic 2v1 area (hull of real positions), dil() dilemma lines, comparison of options drawn on one frozen decision frame, --hook B head builder.
- template/tactical/episodes/tsz/_voice-tsz.py (one-file voice, --part main|hookb), _audio-tsz.sh, _audio-tsz-hookb.sh (same gain), _srt-tsz.py (SRT from final take timings, trial shift).
