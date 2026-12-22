# E2A WEEKLY — Virtual Presenter Guidelines (research v1, 2026-12-21)

Status: **[PROPOSAL] research and design only. Nothing has been generated or paid for.** The owner has not yet chosen
between a realistic avatar, a stylised 3D character or real faces.
Data: `weekly/research/presenter/tools.json` (22 tools), `concepts.json` (5 concepts + expression library),
`weekly/data/pricing.json` (unit prices for `costs.py`).
Caveat: in this container, page fetches to vendor sites are blocked. Prices come from web-search snippets of official
pages, checked 2026-12-21. Several vendors show conflicting numbers on their own pages (recorded in the JSON).
**Re-check the live page before paying.**

## 1. Recommendation
1. **Format 2 (hybrid, a 15–25 s presenter per episode)** is the working hypothesis. The presenter hooks, bridges and
   closes; graphics and footage carry the news.
2. **Primary track: Concept B "Theo Navarro-Reid"** (young analyst in navy/gold apparel; fictional) animated from
   **one saved master image** with the **existing Nathaniel take** as audio.
   Test it **inside ElevenLabs Creative** (already connected through the claude.ai connector; OmniHuman 1.5, Creatify Aurora,
   HeyGen Avatar and VEED Fabric are offered there). This needs no new subscription and keeps the same voice pipeline.
3. **Cheapest credible track: Concept E "PULSE"**, a minimalist tech presenter built in Remotion/three.js and driven by
   Rhubarb Lip Sync (MIT) mouth cues plus Scribe word timings. It costs $0, is fully consistent, renders with alpha,
   carries no likeness risk and runs in the container.
4. Fallbacks to keep:
   - HeyGen API: the lowest published per-minute rate for photoreal, $2.31/min for an Avatar IV photo avatar; official MCP exists.
   - Hedra Character-3: $0.05/s at 720p; strong on stylised faces.
   - Sync lipsync-2-pro: for the "own faces" option, re-syncing real footage.
5. Excluded:
   - Wav2Lip: non-commercial licence.
   - SadTalker: dated quality.
   - Synthesia: too corporate for this tone.
   - Tavus: built for conversational agents.
   - MuseTalk / LivePortrait: wait until the weight and InsightFace licences are cleared.

## 2. Formats and monthly cost (4 episodes)
Assumptions:
- Format 2 = 20 s × 4 = 80 s per month. Format 3 = 50 s × 4 = 200 s per month.
- Add ×1.5 for rejected takes, so 120 s and 300 s are generated.
- Voice cost is unchanged in every format: one Nathaniel take per episode, already budgeted.

ESTIMATES (USD, usage only, plan fees noted):

| Tool (route) | F1 none | F2 (120 s) | F3 (300 s) | Notes |
|---|---|---|---|---|
| Procedural PULSE (Rhubarb + Remotion) | 0 | 0 | 0 | design time only |
| HeyGen API Avatar IV photo ($2.31/min) | 0 | ≈ 4.6 | ≈ 11.6 | $5 minimum deposit; web Creator $29/mo instead |
| Hedra Character-3 720p ($0.05/s) | 0 | ≈ 6 | ≈ 15 | + plan ($15–20/mo, pages conflict) |
| Kling Avatar v2 Std / Pro (fal) | 0 | ≈ 6.7 / 13.8 | ≈ 16.9 / 34.5 | |
| OmniHuman 1.5 (BytePlus $0.12/s?) | 0 | ≈ 14.4 | ≈ 36 | rate unclear; resellers $0.13–0.25/s |
| Creatify Aurora 720p (fal $0.14/s) | 0 | ≈ 16.8 | ≈ 42 | API plan $99/mo = 500 cr |
| VEED Fabric 1.0 720p ($0.15/s) | 0 | ≈ 18 | ≈ 45 | H3 1080p $0.20/s, 14 s clip cap |
| Mirage API ($0.15/s) | 0 | ≈ 18 | ≈ 45 | app ≈ 8 cr/s, far dearer |
| ElevenLabs Creative Avatars | 0 | not public | not public | uses existing plan credits; quote with `estimate_only` |

Trade-offs:
- **F1 (no presenter)**: cheapest and fastest to produce; nothing to disclose. Weakest personal connection, and it looks
  like every recap account.
- **F2 (hybrid)**: gives a face for hook and CTA, builds brand recall, keeps risk and cost low, and lets news visuals
  dominate. Adds one more QC pass (lips, hands, eyes).
- **F3 (presenter most of the episode)**: strongest "show" identity. 2.5× the cost, more uncanny exposure and less room
  for real news visuals. Only consider it after F2 retention data.

## 3. Concepts (details in concepts.json)
| ID | Name | Type | Cost class | Main risk |
|---|---|---|---|---|
| A | Mara Quinlan | photoreal news anchor | medium | generic, uncanny, disclosure mandatory |
| B | Theo Navarro-Reid | young analyst in E2A apparel | medium | photoreal disclosure; logo added in post |
| C | Kai "K2" Okafor-Lind | semi-realistic 3D (three.js / Audio2Face) | low marginal, high setup | modelling work, GPU |
| D | Rookie Vega | stylised animated-film mascot | low | credibility for news |
| E | PULSE | minimalist tech host (code) | free | less human warmth |

All names and faces are invented. Reject any generation that resembles a real player, coach, creator or journalist.
Do this at the image stage, by human review.

## 4. Disclosure (hard rule for any presenter)
- First appearance in every episode: small on-screen tag "Virtual presenter". Caption line: "Hosted by our virtual presenter".
- **Photoreal (A/B, or any realistic human)**: platform labels are **required**.
  - TikTok: AI-generated content toggle. The Community Guidelines require labels on realistic AI people; the label
    cannot be removed after posting.
  - Instagram/Facebook: the Meta "AI info" disclosure tool is required for photorealistic digitally created video.
    Unlabelled content may lose recommendation eligibility.
  - YouTube: altered/synthetic disclosure.
- Stylised C/D/E: TikTok does not require its toggle for anime/cartoon-style content. We still show the on-screen tag,
  as this brief requires.
- Owner rule 9 ("no AI labels unless required") does **not** conflict for photoreal presenters, because a label is
  required there. For stylised presenters, the owner decides about the platform toggle; the on-screen tag stays.
- Never clone a real person's face or voice. "Own faces" means a consenting team member: HeyGen requires an on-camera
  consent video for a digital twin. Never use player footage.
- The narrator stays Nathaniel. The presenter lip-syncs to Nathaniel; it never gets a new voice.

## 5. Consistency protocol
1. Generate the master portrait once, then a reference sheet (views + 12 expressions). Store them in
   `/mnt/project-files/E2A_WEEKLY/presenter/`, **never in this public repo**.
2. Animate the saved master image. Do not regenerate the face. Use the platform's saved identity
   (ElevenLabs Avatar / HeyGen Photo Avatar).
3. Keep a fixed identity prompt block, set plate, framing (chest-up, right third), lighting block, and a grade LUT in Remotion.
4. Expressions come from the clip's motion prompt per script intent, not from new images.
   Map: HOOK→enthusiasm, STATISTIC→stat_reaction, HUMOR→humour, IMPORTANT_NEWS→emphasis/reflection, CONCLUSION→smile.
5. QC per clip:
   - face matches the master (side-by-side still);
   - lips in sync ±2 frames against Scribe timings;
   - no hand/teeth artefacts, no text artefacts;
   - logo composited in post.
6. Remotion: avatar MP4s have no alpha, so generate on a flat navy (#0B1C3D) background and composite (key or mask).
   C/E render natively with alpha.

## 6. Paid test plan — NEEDS OWNER APPROVAL (nothing spent yet)
Goal: choose the model for Concept B on one 15 s clip, judged on phone screens.
Audio: a **15 s excerpt of an already approved Nathaniel take**. No new voice generation (owner rule 3/8: reuse the take).

| Step | What | Where | Cost to approve |
|---|---|---|---|
| T0 | Concept E PULSE prototype, 15 s, Rhubarb + Remotion | container | **$0** |
| T1 | 1 master portrait + 1 reference sheet for Concept B (2 images) | ElevenLabs `creative_generate_image` | quote with `estimate_only` first (not public) |
| T2 | Same image + same 15 s audio through 3 models: OmniHuman 1.5, Creatify Aurora, HeyGen Avatar, 1080p | ElevenLabs Creative Avatars / Image & Video | quote with `estimate_only`; **proposed ceiling 25,000 credits total** (abort if the quote is higher) |
| T3 (only if T2 is not possible) | HeyGen API Avatar IV photo, 15 s | heygen.com API | $5 minimum deposit (usage ≈ $0.58) |
| T4 (optional) | Hedra Character-3 720p for stylised Concept D | hedra.com | 1 month Basic $15–20 (cancel after) |

Decision rule:
- Score each clip 1–5 on identity, lip sync, gesture naturalness, brand fit and "would I watch".
- Owner vote on a phone.
- Pick the best paid model vs PULSE, then run a 4-episode A/B: F1 vs F2.
- Measure 3 s hold, average watch % and completion.

Rules during the test:
- One generation per model; never retry blindly.
- Log the credits actually charged in `costs`.
- No publishing.
- Delete rejected outputs from shared folders.
