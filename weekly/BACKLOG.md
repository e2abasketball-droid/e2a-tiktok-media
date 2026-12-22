# E2A WEEKLY — BACKLOG (ordered: quality → automation → growth; cost/difficulty in brackets)
1. **EP002 dry run on the real radar** (21–27 Dec): pick 8 leads from `var/radar`, verify on A/B sources, run script → owner approves voice → real STT → `episode_v2.build` → render. [0 € until voice; medium]
2. **Owner photo pipeline**: PHOTO_REQUEST generated from `assets.requirements()` per story; owner drops files; manifest status flow. [0 €; low]
3. **Wire motion library into V2 overlays** (CountUp, Scoreboard, RecordBar, TransferArrow…) with the V2 thread. [0 €; medium]
4. **Radar quality**: competition from content not from the query label; official sources without RSS (NBA.com, EuroLeague, ACB, NBL) via manual intake checklist; more noise patterns; dedup threshold tuning on 2 more real weeks. [0 €; medium]
5. **Claims from leads**: semi-automatic claim extraction from a verified article (numbers, scores, dates) into the claim register. [0 €; medium]
6. **Analytics loop**: import Metricool export after EP001/EP002 publish; fill 24 h / 72 h / 7 d snapshots; start EXP-001/EXP-003. [0 €; low]
7. **PULSE presenter prototype** in Remotion (concept E, $0) driven by the voice amplitude, 15 s. [0 €; medium]
8. **The Tactical Detail segment** (5–12 s) using Innovation Lab 3D plays, labelled illustration. [0 €; high]
9. **Orchestrator → scheduled task** prepared (Mon–Sat radar, Sun selection) — enable only with owner order. [0 €; low]
10. **Paid presenter test** (OmniHuman/Aurora/HeyGen via ElevenLabs, 15 s each, estimate_only first). [credits; owner approval]
Decided not to do: Postgres/Neon (no need yet), scraping NBA stats, RSSHub, NewsAPI paid plan, photoreal avatar as default.

## Añadido 22 dic 19:13 UTC
- **Emisor `episode_v3`**: el hilo V003 creó la composición `E2AWeeklyV3` (rama bhpp47, commit 355b03b0; `template/src/weekly/v3`, `tools/weekly/build_v3.py`). Props: `scenes[]` con `type`, `variant`, `start`, `end`, `cues`, `tin`, `light/accent`, más `captions` y `assets`. El auto-montaje nuevo debe apuntar a V3 (tabla de layout por tipo de noticia en `E2A_WEEKLY/EP001/V003/docs/05_COMPONENTES_REUTILIZABLES.md`). `episode_v2.py` queda como referencia.
