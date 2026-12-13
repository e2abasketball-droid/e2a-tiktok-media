# E2AL-059 V2 (13 Dec 2026): owner QA C-059-1..3

- C-059-1 (3 s): mid rim runs end at the dunker spot (2.75, 2.4) (trap2 (-2.75, 3.2), layup v_gather 3.0); long/long-bad O5 catch above the lane; zone kit O5 high post (-0.6, 6.1); seal ends (2.8, 2.5); talk O5 (-2.8, 4.6). 038 V2 plays (p3, c9-drag, m-trailer: rim runs out of the lane) reused. validate 180/180 (3-sec 0 fails, was 10 plays failing).
- C-059-2 (high passes): keep_catch opt-in in setup_rec (capped pass released later, catch time kept); long lob arc 4.8 -> 4.0 (full-court cap; 3.8 gave a 16 m/s ball on 17 m). Rendered apex (pass_apex_audit) 7.35 -> 3.34 m.
- C-059-3: SYS-7 reading time + SYS-3 caption_cover in _gen; 4 captions shortened. Caption bottom 112 / bold sub-line from ea4fd0a2.
- Checks: validate_tr 58/58, test-play 306/306, ball_contact 0 CONTACT/INTERCEPT, ballgrip 0. Duration/cuts identical (359.5 s): V1 AAC stream-copied.
