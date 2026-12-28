# E2A content-services CTA (B2B) — reusable feature

Owner brief 2026-11-30 ("AUTOMATED CONTENT PROMOTION SYSTEM"). Goal: clubs, academies and brands watching an E2A video
discover that E2A makes this kind of content for them, and start a DM with the keyword **CONTENT**.

## Copy (default)
- Headline (white): **WANT VIDEOS LIKE THIS / FOR YOUR ACADEMY OR BRAND?**
- Action (gold): **DM US ‘CONTENT’**
- Visual only. No narration, no prices, no follower numbers, no list of services.

## Files
| What | Where |
|---|---|
| Component `E2A_ContentServicesCTA` + transparent composition `ContentServicesCTAOverlay` | `template/src/cta/E2A_ContentServicesCTA.tsx` (registered in `template/src/Root.tsx`) |
| Config `contentServicesCTA.*` (enabled, variant, duration, headline, action, animation, backgroundOpacity, placement, bottomY/topY, align, colors, fontScale, safe) + variants + copy tests | `config/content-services-cta.json` |
| Burn the CTA onto an already-rendered master (audio copied bit for bit, QC report) | `tools/apply_content_cta.py` |
| Tracker template | `produccion/content-services-cta/cta-tracker-template.csv` |

## Variants (compared 2026-11-30 on the 2-1-2 V3 close, phone size 390 px wide)
| Criterion | A — minimal overlay (DEFAULT) | B — branded lower third |
|---|---|---|
| Mobile readability | Good: Anton 56/64 px, soft navy scrim, white + gold | Very good: solid navy plate |
| Visual integration | Best: centred stack with the E2A logo and the subtitle, footage stays visible | Heavier: plate covers more floor, off-axis against centred logo/subs |
| Brand consistency | Gold rule echoes the E2A title underline | Eyebrow "E2A SPORTS" + gold accent rule |
| Speed of comprehension | Instant (question + action) | Instant (statement + action) |
| Retention risk | Lowest (reads as part of the outro) | Slightly higher (reads as a promo banner) |
| Aesthetic | Premium, minimal | Clean, more "broadcast graphic" |
**Selected default: A.** B stays in config as `variants.B_lowerThird` for deliberate tests.

## How to use
New Remotion episode: render `<E2A_ContentServicesCTA {...resolveCTA({...cfg.contentServicesCTA, from: <s>})} />` as the
last layer of the composition. Existing master:
```
python3 tools/apply_content_cta.py --video master.mp4 --out master-cta.mp4 --from <seconds> [--variant B_lowerThird] [--set bottomY=1470]
```
Placement rules (also in the config): start after the last tactical payoff (recap done), during the outro/replay; inside
the safe area x 80–930, y 220–1500; above the subtitle line; never over the ball, the scoring action, the logo or the
subtitles; ≥ 2.2 s on screen; if the video ends while it is visible, it ends on it (no exit, no black added).
Disable (`enabled: false`) on collaborations/sponsored/partner videos and flag them for the owner.

If the outro is shorter than ~2.2 s (e.g. 3-2 V6: 1.2 s end card), do not squeeze it in over the payoff: build the
next edit with a ≥ 2.5 s moving outro instead.

## Testing alternatives (one at a time)
`copyTests` in the config: "NEED CONTENT FOR YOUR ACADEMY?", "LET US CREATE YOUR NEXT BASKETBALL VIDEO.",
"YOUR CLUB. OUR CONTENT." Keep the action line `DM US 'CONTENT'` so DMs stay attributable. Record `cta_id` in the tracker.

## Tracking (no invented numbers)
One row per post in the tracker: views/reach from Metricool analytics; DMs containing CONTENT counted by hand from the
Instagram/TikTok inbox (no integration reads DMs); qualified inquiry = an organisation asking about a paid project;
client = signed/paid. Suggested: an Instagram saved reply / quick reply for "CONTENT" so every inquiry gets the same
first answer and is easy to count.
