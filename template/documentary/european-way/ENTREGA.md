# E2A — THE EUROPEAN WAY · "THE NBA'S EUROPEAN SECRET" — V01 (7 Dec 2026)

**Status: delivered, NOT published.** Nothing scheduled in Metricool.

## 1. Files
- Master: `E2A_THE_EUROPEAN_WAY_NBA_DOCUMENTARY_V01.mp4` (1080x1920, 30 fps, H.264 + AAC 256k, 57.9 s)
- Trial variant: `E2A_THE_EUROPEAN_WAY_NBA_DOCUMENTARY_V01_TRIAL.mp4` (same voice take; 3 % zoom, +8 % saturation, +5 % contrast, soft voice EQ, re-encode)
- Cover / thumbnail: `E2A_THE_EUROPEAN_WAY_cover.jpg` · Subtitles: `E2A_THE_EUROPEAN_WAY_NBA_DOCUMENTARY_V01.en.srt`
- Source sheet: `00_RESEARCH/SOURCE_SHEET.md` · Script: `00_RESEARCH/script.json`
- Editable project (media repo, branch `claude/project-thread-58uy08`): `template/src/documentary/EuropeanWay.tsx` (composition `EuropeanWay`),
  `template/documentary/european-way/` (words, curve, audio + SFX scripts, map builder, props, SRT),
  3D: `template/tactical/specs/_gen-ew.py` → `tactical/plays/ew-three-skills.json`, `template/tactical/episodes/european-way/_gen-ew-3d.py`.
  Render: `npx remotion render src/index.ts EuropeanWay out.mp4 --props=documentary/european-way/props-v01.json --gl=swangle ...`

## 2. Final narration (Nathaniel 9rR45HW0vcBmpCbkc4m9, eleven_v4, ONE take, 1,155 cr; Scribe timings 0 cr)
STOP overlooking European basketball. / From 2019 to 2024, European-born players won five of six NBA MVP awards. / Giannis twice. Jokić three times. /
And seventy Europeans made NBA opening-night rosters this season. / So where did they learn the game? / Luka joined Real Madrid at thirteen,
and reached the first team at sixteen. / Before the NBA, he was already EuroLeague MVP. / Jokić developed in Serbia. Giannis played in Greece.
Wembanyama came through French basketball. / Different journeys. But look at the skills. / Read the game: see the help coming. Move without the
ball: cut into space. Make the right decision: the extra pass. / Germany even won the 2023 World Cup, and the 2025 EuroBasket. /
The NBA is the biggest stage. Europe helps build the stars. / Learn the European Way.
Change vs brief: "Europeans" → "European-born players" (Embiid has been a French citizen since July 2022; owner approved on the card).

## 3. Storyboard (seconds = narration)
| Time | Narration | Visual | Accent |
|---|---|---|---|
| 0.0–3.1 | STOP overlooking European basketball | Kinetic STOP / OVERLOOKING / EUROPEAN (gold) / BASKETBALL over our own 3D arena (blurred), crossfade to the Europe map | one impact on STOP |
| 3.1–13.5 | 2019–2024 … five of six … Giannis twice, Jokić three times | Award plates 2019–2024 (year → name → flag), 5 gold + 2023 grey "EMBIID · born in Cameroon · not European-born", big 5/6, Giannis rows then Jokić rows highlighted | low hit on 5/6, ticks |
| 13.5–18.5 | seventy Europeans … opening-night rosters | gold plates collapse into a giant 70; map: FRA, DEU, SRB, GRC, SVN lit, arcs heading west | whoosh + hit |
| 18.5–20.4 | So where did they learn the game? | editorial question (subtitle hidden), map flies to Spain | — |
| 20.4–28.9 | Luka … 13 … 16 … EuroLeague MVP | Spain lit, Madrid pin; timeline 13 (2012) → 16 debut (2015) → EuroLeague MVP (2018, gold) → NBA (2018) | 3 ticks |
| 29.0–35.0 | Jokić Serbia / Giannis Greece / Wembanyama France | one continuous map move Madrid → Belgrade → Athens → Paris region with dashed gold trail; flag + country + name + club | soft whips |
| 35.2–37.7 | Different journeys. But look at the skills. | 4 pins (Spain, Serbia, Greece, France) + DIFFERENT JOURNEYS, zoom into the court | whoosh |
| 37.6–45.5 | Read the game / move without the ball / right decision | original E2A 3D, one 4v4 possession, no screens: drive → X2 helps → kick (01); O4 back-cuts behind ball-watching X4 → pass (02); X3 steps up → extra pass → corner three (03) | 3 ticks |
| 45.5–51.0 | Germany … 2023 World Cup … 2025 EuroBasket | Germany lit, flag, two champion cards (generic cup icon) | one impact |
| 51.0–57.9 | The NBA is the biggest stage … Learn the European Way | map pulls out over the Atlantic: EUROPE → NBA arcs from 6 cities; LEARN THE EUROPEAN WAY + 2026 logo, ends on the last word +0.5 s | music resolves |

## 4. New format: what is reusable ("E2A — THE EUROPEAN WAY")
One continuous map camera for the whole film (Natural Earth, public domain) so every transition is a camera move with meaning; award plates;
data-number collapse transition (5 gold plates → 70); journey trail; editorial chips over 3D; three text systems kept apart (data / editorial /
narration subtitles, subtitles hidden when an editorial line says the same thing); subtitles show numbers as digits.

## 5. QA
- Facts: see SOURCE_SHEET (all VERIFIED; nba.com/fiba.basketball direct fetch blocked in the cloud, confirmed via search + independent outlets).
- 3D: play validator `test-play.mts` 29/29 (no overlaps ≥ 0.5 m, no teleports, open lanes, legal shot, claims match narration). Fixed 2 defender poses
  (leg split when a defender moved in "stance" toward the faced player): stance now only when set. Stills inspected every ~0.5 s.
- Audio: −14.6 LUFS integrated, true peak −1.3 dBTP, LRA 2.8; fixed gain + limiter, no bus compression. Music = original E2A synth bed (cine_a, --no-sfx).
  SFX only impact/whoosh/tick/whip (19 events); no bounce, squeak, swish, rim or crowd.
- Subtitles: words = Scribe timings of the same take, 130/130 words match the script; digits for years/numbers; SRT 28 cues.
- Rights: no player photos, no footage, no NBA/EuroLeague/Real Madrid/FIBA logos (names only), no AI likeness. Flags simplified (Serbia civil tricolour).
  Fonts Anton/Inter (OFL). Map Natural Earth (public domain). Logo = E2A 2026.

## 6. Limitations
- No real player imagery (by design, rights): stars appear as typography + flags. If licensed photos are obtained later, they slot into the name cards.
- Anton's Ć has its acute slightly to the right (font design); Č/Ć glyphs come from the OFL Anton latin-ext subset.
- 3D players are small in the wide shot (11 m spread of a 4v4 in 9:16); the possession reads but faces are not visible.
- Not a seamless loop (the ending lands on the map + logo).

## 7. Social package (DRAFT — do not publish without owner OK)
- YouTube Shorts title: **Why EUROPE Is Producing NBA Superstars 🏀 #Shorts** · Alt: **The NBA Has a European Secret… 🇪🇺🏀 #Shorts**
- Instagram caption:
  From 2019 to 2024, European-born players won 5 of the 6 NBA MVP awards. 🏆
  And 70 Europeans were on NBA opening-night rosters in 2026–27.
  Different paths — Madrid, Belgrade, Athens, Paris — but the same habits: read the game, move without the ball, make the right decision.
  Great players are built everywhere. Europe has become one of the best places to build them.
  Who's the best European-developed player you've ever watched? 👇
  #EuropeanBasketball #NBA #BasketballIQ #Jokic #Giannis #LukaDoncic #Wembanyama #E2ASports
- Pinned comment: Which European-developed player influenced your game the most?
- Thumbnail: cover.jpg (5/6 award plates + EUROPE'S NBA IMPACT).
