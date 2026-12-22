# E2A WEEKLY — asset rights policy (v1, 22 Dec 2026)

Gate 2 of `weekly/ARCHITECTURE.md`. Enforced in code by `e2aweekly.assets.rights_gate` and QA checks R1–R5.
The repository is PUBLIC: third-party photos, cut-outs and footage never go into git (only `LICENSES.md` metadata).

## 1. Publishable licences
| Class | Examples | Publishable | Conditions |
|---|---|---|---|
| CC0 / Public domain | Commons CC0, PD-USGov | yes | credit still recommended |
| CC BY | CC BY 2.0 / 3.0 / 4.0 | yes | author + licence burned in + in caption |
| CC BY-SA | CC BY-SA 2.0 / 4.0 | yes | as CC BY **and** the adapted image (crop, cut-out) is CC BY-SA too: licence link in caption |
| OWNED | E2A recordings, E2A SFX library, E2A illustrations | yes | owner reference recorded |
| LICENSED | paid/agency/club licence | only with proof | `authorisation` = contract/licence reference |
| Blocked | CC BY-NC, CC BY-ND, "all rights reserved", unknown, "fair use", social-media embeds, TV/league highlights | **no** | — |
AI-generated images of real people or real events: never. Illustrations: labelled "E2A ILLUSTRATION · NOT GAME FOOTAGE".
Team/league logos: not used unless licensed (trademarks).

## 2. Register fields (schema `asset`)
source, source_url, author, date (photo date), event_date, licence, conditions, authorisation, attribution_needed,
attribution, restrictions, pictured_team, current_team, width/height, watermark (none|present|unknown), review_state
(PENDING|APPROVED|REJECTED|NEEDS_INFO), flags. Voice, music and SFX are registered too (provenance check R3).

## 3. Automatic flags (warnings for the editor, not blocks)
| Flag | Rule | Required handling |
|---|---|---|
| `file_photo_label_needed` | photo date ≠ event date (> 1 day) | credit line "(file)" + year; never imply it is from this week's game |
| `other_club_jersey_risk` | pictured_team ≠ current_team, or note says "other club"/"kit" | face/head crop + jersey mask, say "other club", or no player photo |
| `low_resolution` | short side < 1080 px | avoid full-bleed; use as card/cut-out or find another |
| `watermark_unknown` | nobody checked | check the file page/original before publishing |
A flag counts as handled when `restrictions` record the handling (e.g. "label as file photo with year", "jersey masked").
Hard blocks: watermark present, review REJECTED, missing author for BY/BY-SA, LICENSED without proof, OWNED without reference.

## 4. Search (assets.requirements)
Per story: player, team, game, coach, arena, trophy, celebration, history, map, stat, real video. Each gets Commons and
Openverse query strings (name + team + year; Openverse filtered to `cc0,by,by-sa`). Stats and maps are drawn by E2A (no
rights). Real video only with licence/owned footage. Arena/venue photos are the safe fallback (fewer personality/jersey issues).
Commons rate-limits the container (HTTP 429): search in a browser, retry with sleeps (EP001 lesson LRN-005).

## 5. Credits on screen
Every shot with `img` must carry `credit` (QA R2): "Place, YEAR (file) · Author / Licence". Cut-outs inherit the source
licence. Caption: list all attributions + licence links (CC BY-SA requirement).

## 6. Human decisions (never automated, QA R5 = PENDING)
Personality rights / editorial use of athletes' images, ElevenLabs music licence tier for social media (EP001 [ASSUME]),
any LICENSED asset, any doubtful case. Unauthorised material anywhere → episode stays INTERNAL PROTOTYPE.

## Owner rule, 22 Dec 2026 (supersedes the Commons search workflow above)
Never search for or download photos from the internet for E2A Weekly. Only material supplied or approved by the owner,
with its status in the episode manifest (`assets.photos[ID].status`). Missing photo → labelled PLACEHOLDER (V2 composition
draws it), never a random or AI image. `assets.requirements()` search terms are now a PHOTO REQUEST list for the owner.
