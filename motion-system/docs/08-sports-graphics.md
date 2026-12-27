# 08 · Sports graphics (MDS module `sports`)

Code: `template/src/mds/sports/` (import from `./mds/sports` → `index.ts`). Catalog: `motion-system/catalog/sports.json`.
Gallery: `MdsSportsGallery` (1080×1920, 62 s, 21 scenes) and `MdsSportsGallery16x9` (1920×1080, 18 s, E2A Learn proof).
Render: `/mnt/project-files/E2A_MOTION_DESIGN_SYSTEM/sports/MdsSportsGallery.mp4`; stills in `motion-system/showcase/sports/`.
Data visualisation and maps: see `09-data-visualization.md`.

## Contract (all components)
- Data only through typed props + `source` string (footer "Source: …"). `sample` shows a visible **SAMPLE DATA** tag.
  No invented stats: galleries use fictional teams/players flagged as sample; real values only where certain.
- Timing in frames relative to the component's own `<Sequence>`: `inAt` (entrance), `outAt` (fully gone; omit = stays).
  Entrances `EASE.enter`, exits `EASE.exit` at ~70 %; stagger budget ≤ 15 frames; count-ups land on exact values.
- `width` drives everything (`u = width / designWidth`), so the same card works at 9:16 (≤ 866 px safe width) and 16:9.
- `palette?: Palette` (default `E2A_PALETTE`) for client re-skins. Gold = leader / highlight. Never red/green for
  "better/worse" (red is only for defence errors). Numbers use Barlow Condensed tabular figures (no count-up jitter).
- Teams: `{name, short?, color?, crest?}` — colour swatch + code monogram; `crest` only for authorised images (staticFile).
  No league or club logos unless authorised. Player photos only owned/authorised (`PlayerCard.photo`), never auto-zoomed.

## Components
| Component | File | Notes |
|---|---|---|
| Scoreboard | scores.tsx | centre-out reveal, score count-up, `period`, deterministic `clock` (+`clockRunning`), `final` |
| ShotClock | scores.tsx | 24 s ring; whole seconds ≥ 5 s, tenths below (like real clocks); `start`, `stopAt`, `speed` |
| ResultCard | scores.tsx | winner row in gold, rows stagger, optional `note` |
| ContractCard, TransferCard, MoneyMagnitude | money.tsx | money count-ups; see 09 for magnitude rules |
| PlayerTag | court.tsx | dot + leader line + chip attached to `anchor` px; keep off faces/ball (`core/layout.placeAvoiding`) |
| TeamIntro | people.tsx | FULL FRAME: diagonal team-colour wipe, crest/monogram, name reveal (no zoom) |
| PlayerCard | people.tsx | photo slot (mask reveal) or neutral silhouette + 3–4 stats |
| CompetitionCompare | people.tsx | two leagues; differences in gold, equal rows "SAME"; per-row `sample` |
| Timeline | people.tsx | vertical on 9:16, horizontal on 16:9 (`orientation`) |

`FIBA_NBA_RULES` (register.tsx) holds the certain values: 3PT 6.75 m vs 7.24 m (23 ft 9 in); corner 6.60 m vs 6.71 m (22 ft);
quarter 10 vs 12 min; game 40 vs 48 min; shot clock 24 s both; foul-out 5 vs 6.

## Usage
```tsx
import {Scoreboard, PlayerCompare} from '../mds/sports';
<Sequence from={120} durationInFrames={96}>
  <Scoreboard home={{name: 'Home', short: 'HOM', color: '#14595E', score: 84}} away={{name: 'Away', short: 'AWY', score: 79}}
    period="Q4" clock={134} clockRunning outAt={96} source="Official box score, ACB, 14 Dec 2026" />
</Sequence>
```

## When to use / avoid
- Use for Weekly news, Stories, Learn (16:9), Team Tours, Creative Studio cards — one card at a time (one visual idea).
- Avoid over gameplay near the ball/players/rim; no split-screen during gameplay; don't stack more than one data card.
- Cards are designed for a clean navy field or a dimmed/blurred background plate, not raw busy footage.

## Limitations
- Text widths are not measured: very long team/player names can overflow (use `short`, keep names ≤ ~16 chars).
- PlayerTag does not auto-avoid subjects; pass a safe `anchor`/`side` (use `placeAvoiding`).
- SFX not wired (use the audio module / `e2a_sound_events.py`). Auxiliary labels (~22 px) are small on a phone: decorative/legal level only.
