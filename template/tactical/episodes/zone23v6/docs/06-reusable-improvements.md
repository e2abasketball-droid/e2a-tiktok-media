# 06 · Reusable improvements (all opt-in; earlier episodes render exactly as before)

| Component | Where | Reuse |
|---|---|---|
| Branch model: one canonical common state + N independent branches, joined by `join()` so every branch shares the same tracks until the read | `tactical/specs/_gen-zone23-v6.py` | any "read" lesson (pick-and-roll reads, closeout reads, zone reads) |
| Branch validator: common-state identity check, catch fidelity, OPEN pass lanes with reach envelopes, defensive-cause audit, truth windows per claim | `tools/zone23v6_validate.py` | copy and change the branch truths |
| `2-3m` coverage scheme (X4 = MIDDLE, X3/X5 = LOW) | `src/t3d/coverage3d.tsx` | any 2-3 lesson where the middle defender is the subject; `2-3` is unchanged |
| RESET pattern (rewind 0.28 s on the new branch's own play + "RESET · SAME CATCH" stamp + numbered `section` tag) | `tactical/episodes/_gen-zone23-v6.py` | shows alternatives without implying a sequence |
| Voice edit that snaps line splits to measured silences and corrects Scribe drift (0.03–0.24 s late on this take) | `tactical/episodes/zone23v6/_voice-zone23v6.py` | any take whose word times feed cuts and captions |
| Two openings from ONE take (main hook + alternative hook recorded as the last line), so the trial reel needs zero extra credits | same script, `--hook A|C` | every new episode: always record the alt hook at the end of the take |
| Fixed-camera diagnostic with RESET cards (ffmpeg concat filter) | `docs/03-play-definition.md` (command in the QA report) | brief requirement for branch lessons |
| Camera fit per shot with `scripts/fit-search.mts` then `frame-fit.mts` per shot and id list | generator header | any vertical tactical edit |
