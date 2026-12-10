# 06 · Reusable modules (opt-in; earlier episodes render exactly as before)

| Module | Where | Reuse |
|---|---|---|
| `1-3-1b` coverage scheme (X1 TOP, X2/X4 WINGS, X3 MIDDLE, X5 BASELINE) | `src/t3d/coverage3d.tsx` | any half-court 1-3-1 lesson where the baseline defender is the subject; `1-3-1` unchanged |
| Two-branch read model with ONE decision frame: every runner that differs between branches plants at DEC, the shared runner (O2) stays continuous | `tactical/specs/_gen-z131iq.py` (`join()`) | any "make him choose" read (2-on-1, tag, closeout) |
| Branch validator with advantage timeline (time to contest, closing speed, help distances) and truth windows | `tools/z131iq_validate.py` | copy, change the branch truths |
| Formation lines from floor tethers (`tether` overlay with rest/snap above every distance = plain white lines that follow the defenders) | `tactical/episodes/_gen-z131iq.py` (`tether()`) | any zone shape (2-3, 3-2, 1-2-2) |
| Gold runner trail + red defender path (`route`, consume false) | generator | any cut / chase |
| Rewind to the same decision frame + "SAME ACTION. DIFFERENT READ." stamp | generator (`REWIND()`) | any branch lesson |
| Remap speed guard (`check_speed`): no shot may fast-forward the play (> 1.05x real time) | generator | every edit |
| Two editorial structures from one take (`--mode M|S`), with the short built from its own shot list | generator + `_voice-z131iq.py` | every episode that needs a 25-30 s cut |
| End card (navy scrim 0.9 + "E2A / BASKETBALL IQ" + "FOLLOW FOR MORE EUROPEAN BASKETBALL" + 2026 logo) | generator (`end_card()`) | the Basketball IQ series |
| Fixed-camera diagnostics (A full possession overhead, real time; B/C each read at real time then x0.5) | `_diag-z131iq.py` | brief requirement for branch lessons |
