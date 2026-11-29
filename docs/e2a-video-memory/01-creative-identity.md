# 01 — Creative direction and E2A identity

## Who E2A is (context for every script)
- E2A Basketball / **E2A Sports** (brand on video: "E2A Sports Academy" logo). International sports company bridging
  **Australian and European (mainly Spanish) basketball**. Philosophy **MORE THAN A GAME**. [OWNER]
- Business lines: Spain basketball experiences, European Invitational, club/academy partnerships, clinics & camps,
  international opportunities. Current priority (Oct 2026): taking Australian players to Europe. [OWNER]
- The European-style academy *in Australia* is E2A's own but **PAUSED** — do not promote it. [OWNER]
- **Never mix with the FC Barcelona campus/academy project, never claim Barça affiliation.** [OWNER]
- Accounts: Instagram `e2a_basketball`, TikTok `e2a.basketball`, YouTube channel `UCdjEpbOnxtCaNn1m7YXyJqQ`
  (E2A Sports; also used for football with its own catalogue). Metricool brand `7681319`, tz Australia/Sydney. [CODE]
- Audience: Australian players 12–20, parents, coaches, clubs; after the Nov 2026 breakout, a global basketball
  audience (IG 742 followers on 1 Nov → ~25 k on 27 Nov; TikTok ~7.8 k on 28 Nov). [OUTPUT, hub content-intelligence]

## Positioning of the videos
- Professional basketball **education** with a **European basketball** angle (reads, spacing, zones, FIBA rules,
  EuroLeague comparisons, Basketball IQ). Credible coaching tone, not hype. [OWNER]
- **English** for all published content (AU/UK spelling acceptable); internal docs and owner chat in Spanish. [OWNER]
- Original E2A content only: no third-party footage, diagrams or frames in videos or in this public repo; references are
  analysed, never copied (script, captions, graphics, music). [OWNER]
- Don't attribute European origin to every tactic; no absolute rules ("read the defender, the help, the pass angle"). [OWNER, Film Room]
- Fact checks: rules/stats must be verifiable. A wrong MVP claim in a 17 Nov caption was flagged — avoid unverified claims. [OUTPUT]
- No AI-content labels unless required (owner decision 2026-11-13; `isAiGenerated:false`). [OWNER]

## Visual identity (permanent)
| Element | Rule | Source |
|---|---|---|
| Palette | Navy `#0B1C3D` (bg/main), Gold `#C9A24D` (accents on navy), Deep gold `#A9842F` (gold on white), White `#FFFFFF`. Roll/read blue `#8EC5F0` (visual standard). Red only for defensive errors / denial. | [OWNER] memory, preset |
| Logo | 2026 "E2A Sports Academy" (white E2A + Australia silhouette, basketball lines, gold ring). File `template/public/brand/e2a-logo-2026.png`, constant `LOGO` in `template/src/brand.ts`; variants `brand/e2a_logo_2026_{color,white,navy,on_navy}.png` (project folder `/mnt/project-files/brand/`). Never the old white E2A logo, never redraw. Small, last second / end card. | [OWNER 2026-11-19] [CODE] |
| Typography | DISPLAY **Anton** (titles, letter-spacing 2–4), BODY **Inter** (800 for kickers). `template/src/theme.ts`. | [CODE] |
| Kits (3D) | Attack navy `#0E2147` + gold; defence white `#F3F1EC` + maroon; IQ episodes: `play.kitSet 'iq'` (attack light/gold, defence navy). | [CODE] |
| Look | Premium, minimal, high-performance sports: `env:"cinema"` court, no fire/particles/flashes/crowd FX, clean typography, one idea at a time. | [OWNER visual standard v1] |
| Realism | Prefer believable, realistic basketball movement over generic AI aesthetics; tactical truth first. | [OWNER] |

Permanent vs per-video: palette, logo, fonts, narrator, no-bounce, trial variant, Chicago format + visual standard,
framework rule are permanent. Genre of music, hook wording, camera tricks (orbits, POV, split screens), env
`arena`/`academy`, special overlays are **per-video experiments** unless listed above.

## Series and formats in use
- **Tactical explainers** (Chicago format; two reads A/B): the core line. Strongest proven topics: zone defence
  (2-3, 3-2, 1-3-1), Spain pick-and-roll family, screen actions. [OUTPUT insights I-04]
- **Basketball IQ** quiz series (EP01 find the open player, EP02 beat the blitz; freeze + A/B/C choice). [OUTPUT]
- **Rules** (4 Rules parts 1–2, NBA vs EuroLeague). High 3-s retention. [OUTPUT]
- **Psychology / character** ("Hide in games" with faces engine). [OUTPUT]
- **YouTube comedy** "Every Court Has One" (toon characters ACE, AND1, BUCKETS; separate voices; YT-first). [OUTPUT]
- **Real footage** (First Training Australia; Inside Basketball Barcelona collab) — consent rules apply. [OUTPUT]
- **Football set pieces** (separate division, FB- ids, publishing OFF). [OWNER]
- Older 2D/"Pro" curiosity/history reels (photo-based, Oct–Nov) are [HISTORIC]: they stalled at ~150–300 reach.

## What the owner has consistently liked / disliked
- Liked: Spain PnR clean look (basket at top, high 3/4, short top titles, red ring on the deciding defender, CTA over
  moving play); HORNS V2 look; Nathaniel's energetic natural narration; aggressive challenge hooks for trials;
  dark/modern electronic music where it fits; clear rhythm without dead air.
- Disliked: realism gains "too small" (V3), loud SFX (whoosh/impact/whip), flicker, robotic/low-energy voice,
  graphic interruptions in real-footage edits, overcomplicated UIs (Film Room v0.8), dead silences > ~3 s.
