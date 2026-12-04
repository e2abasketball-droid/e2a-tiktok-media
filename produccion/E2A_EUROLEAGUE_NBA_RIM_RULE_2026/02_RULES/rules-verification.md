# Rule verification — EuroLeague vs NBA: ball touched above the rim after rim contact

Checked 2026-12-04 (thread "EuroLeague vs NBA basket interference reel").

## The play shown in the video (one master action, both rulesets)
2-point shot hits the back of the ring (contact gap 6 mm, audited), pops up above the basket and comes down inside the
imaginary cylinder. A defender touches the ball with his fingertips **after it has touched the ring**, ball ~4 cm from
the basket axis, ball bottom ~14 cm above the ring. The defender never touches the ring, net or backboard
(`tools/motion/rimrule_audit.py` → RESULT PASS).

## EuroLeague = FIBA Official Basketball Rules (2026 v1.1) — **legal**
| Source | Text | Verified |
|---|---|---|
| FIBA OBR 2026 v1.1, Art. 31.2.1 | Goaltending: player touches the ball completely above the ring on its downward flight / after it touched the backboard | official PDF (assets.fiba.basketball), read |
| FIBA OBR 2026 v1.1, Art. **31.2.3** | "The goaltending restrictions apply until the ball: • No longer has the possibility to enter the basket. • **Has touched the ring.**" | official PDF, read |
| FIBA OBR 2026 v1.1, Art. 31.2.4 | Basket interference cases: touching basket/backboard while the ball is **in contact with the ring**; reaching through from below; defender touching the ball **within the basket** (slightest part below the ring); vibrating/grasping the basket | official PDF, read — none applies to our play |
| FIBA Interpretations 2026, 31-25 | "within the basket" = slightest part of the ball within and below the level of the ring | official PDF, read |
| EuroLeague | Plays under FIBA rules with its own adapted rules ("EB adapted rules"); secondary sources confirm EuroLeague applies the FIBA rule (ball may be played once it has touched the ring) | **secondary sources only**: euroleague.net / ftpserver.euroleague.net blocked by this environment's network policy; the EB-adapted list (31.A–C) was NOT read |

Wording in the video is deliberately prudent: "this play **can be** LEGAL".

## NBA — **basket interference**
| Source | Text | Verified |
|---|---|---|
| NBA Official Rules, Rule 11 Section I | Basket interference: a player shall not touch the ball when it is on or within the basket ring / within the imaginary cylinder above the ring while the ball has a chance to score | official.nba.com blocked; verified through search-result snippets of the official rule book |
| NBA Rule Authority / officiating explanations | Still interference after the ball bounced off the rim into the cylinder | search snippets |
| Penalty (defence) | Points awarded to the shooter (2 for this 2-point attempt) → "+2 POINTS" | search snippets |

## To verify directly (owner action, optional)
Allow `official.nba.com`, `www.euroleaguebasketball.net` / `ftpserver.euroleague.net` in the environment's network
settings (claude.ai/code → environment → network access) and re-run the check.
