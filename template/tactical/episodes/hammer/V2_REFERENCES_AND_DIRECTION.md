# EP03 The Hammer Action V2: references consulted and how they were applied

Honesty note (owner rule): in this cloud session the design press sites (itsnicethat.com, creativepool.com, newscaststudio.com,
engadget.com) are blocked by the network policy, so the pages below were consulted **through web-search summaries only** (title,
publisher and the summary text), not opened in full. No video reference was watched: the tools cannot play video. Nothing was copied
(no identity, no template, no font of those brands).

| Reference (search, 14 Dec 2026) | Principle taken | Where it is applied in V2 |
|---|---|---|
| Bureau Mirko Borsche x Nike Basketball graphic language (It's Nice That, 2016) | "the athletes are the focus; the design never conflicts with the content"; bold type next to athlete portraits without overpowering the photo | Collective hero: the year "2014" is an OUTLINE behind the players, the title sits below them; Popovich: name behind, coach in front |
| DIA Studio, Nike Basketball "JDI" posters (dia.tv, 2018) | posters as typographic objects, type at architectural scale | depth typography (outline year 560 px, GREGG / POPOVICH 210 px) |
| ESPN International rebrand by Superestudio (creativepool) | a grid system derived from one brand angle; a custom secondary palette | E2A Vertical Editorial Grid v1 (fixed margins / zones / type scale) and the Spurs palette (black, charcoal, silver, white + selective gold) |
| NBA on ESPN package (newscaststudio): flat design with tactile detailing instead of glossy 3D worlds | restraint, tactile texture, no chrome | brushed-metal texture at 0.5 opacity max, no glow, no bevels, thin rules |
| NBA on TNT packages (SVG 2010 / 2021, newscaststudio 2015) | a recognisable package = one consistent system across segments | the same three layouts reused across the film (broadcast, editorial hero, full-bleed photo) |
| NBC "NEWstalgia" NBA package (SVG, 2026) | motion built on responsiveness, not predictable transitions | transitions only where motivated: line -> court, directional wipes that follow the action |
| Second Spectrum / Genius Sports augmentation (NBA PR, Sportico, Broadcast Now, SVG on Trail Blazers) | graphics anchored to tracked positions on the court, automated from optical data; most used on replays | broadcast detail window keyed in source time + rings at measured feet positions (frame-checked every 0.3 s); replay-only tracking for Duncan / Durant / Green |

## Art direction applied
Designed black (charcoal / graphite radial light, faint brushed metal, one court drawing), silver for context, white type, E2A gold only
for what the viewer must follow (the trio reveal line, the hammer path, Green's ring, the final line). Real footage and photos keep their
colour (light contrast only). Typography system B (Barlow Condensed 800 + Barlow Semi Condensed 600, the system approved in EP02 V3 and
verified in `src/cinematic/e2aElite.tsx` TYPO.B).
