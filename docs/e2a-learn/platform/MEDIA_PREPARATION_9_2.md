# E2A Learn: media preparation for web delivery (PROJECT 9.2)

Status: **READY_FOR_REVIEW** (measurements VALIDATED_AUTO; costs = estimates with labelled assumptions; nothing contracted,
no account created, 0 credits). V005 platform agent, 21 Dec 2026. Prices checked **21 Dec 2026** by web search
(provider sites themselves were not reachable from this container, so figures come from search-indexed provider docs;
each one is marked ✔ provider doc in search results, or ⚠ unverified / third-party).

## 1. What the current masters are (measured, not assumed)
Tool: `docs/e2a-learn/platform/media_probe.py` (ffprobe, read-only; split masters read through the `concat:` protocol,
nothing joined on disk). Data: `media_probe.json` (every master present) and `media_files_inventory.json` (all 60 folders).

**Coverage.** The current version (highest `V*` folder) of **25 / 60** episodes has its master MP4 in the project folder
(19 single files, 6 split into `.partNN`). For **35 / 60** the current master is **not in the project folder** (it lived
in the deleted masters repo / owner PC): 001, 002, 003, 005, 006, 007, 016, 021–027, 029–049. → **Blocker for hosting:**
those 35 masters must be re-supplied from the owner PC before any upload.

**Technical profile (all 25 measured masters)**
| Property | Value |
|---|---|
| Container | MP4 (`ftyp, uuid(C2PA), moov, free, mdat`: moov at the start = progressive/faststart OK) |
| Video | H.264 High, level 4.0, 1920×1080, 30 fps CFR, B-frames (has_b_frames=2) |
| Pixel format | **yuvj420p (full/PC range) in 21 / 25**, tagged bt470bg; yuv420p in 4 (013, 014, 015, 051) |
| Keyframes | irregular (E2AL-004: 0, 8.3, 15.0 s…) → not segment-aligned for HLS |
| Video bitrate | 3.2–13.4 Mbps (median 7.3 Mbps); total 3.4–13.6 Mbps, mean 8.3 Mbps |
| Audio | AAC-LC 48 kHz **mono ~215 kbps** (24 / 25); E2AL-051 stereo 319 kbps |
| Duration | 331.8–486.6 s, mean **395 s (6.6 min)** |
| Size | 166–691 MB, mean 402 MB; the 25 = 10.05 GB |
| Embedded subtitles | none (0 subtitle streams) |
| Sidecar captions | English `.srt` for **60 / 60** episodes, but only **52** in the current version folder; **8** only for an older cut (001, 002, 004, 018, 028, 052, 056, 058) → must be re-timed to the current master before launch |
| Thumbnails | `E2AL-NNN_thumbnail_1920x1080.jpg` for **60 / 60**, all episode-level, **none** in a current version folder → may show an older cut; refresh from current-master frames (no credits needed) |
| Chapters | a chapters/description file exists for 60 / 60; the site's chapter cards are V004 timecodes and **11 catalog durations are stale** vs the measured masters (see `CATALOG_FIELDS_REPORT.md`) |

## 2. Proposed web delivery encode (HLS, measured on real masters)
Test: 60 s excerpts (t = 120–180 s) of E2AL-004 V7 (low-motion, 5.3 Mbps master) and E2AL-057 V3 (high-bitrate,
11.4 Mbps master), x264 `medium`, capped CRF, fixed 2 s GOP, tv-range BT.709, AAC 96 kbps mono. Encodes were deleted
after measuring (not stored anywhere).

| Rendition | Settings | Measured total bitrate (004 / 057) | Planning value | GB per hour of content |
|---|---|---|---|---|
| 1080p | 1920×1080, CRF 21, maxrate 5000k, bufsize 10000k | 3.43 / 4.98 Mbps | 4.2 Mbps | 1.89 |
| 720p | 1280×720, CRF 22, maxrate 2800k | 1.42 / 1.61 Mbps | 1.5 Mbps | 0.68 |
| 480p | 854×480, CRF 23, maxrate 1200k | 0.72 / 0.76 Mbps | 0.75 Mbps | 0.34 |
| **Ladder total** | | | | **≈ 2.9 GB / hour** |

Library 60–80 lessons × 6.6 min = **6.6–8.8 h** → ladder ≈ **19–26 GB**; master archive ≈ 24–32 GB (402 MB × 60–80).

Reference command (one rendition; repeat per row, then package with `-f hls -hls_time 6 -hls_playlist_type vod`
or let the streaming service encode from the master):
```
ffmpeg -i MASTER.mp4 -map 0:v:0 -map 0:a:0 -vf "scale=1920:-2:out_range=tv,format=yuv420p" \
  -c:v libx264 -preset medium -profile:v high -crf 21 -maxrate 5000k -bufsize 10000k -g 60 -keyint_min 60 -sc_threshold 0 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 96k -ac 1 -ar 48000 -f hls -hls_time 6 -hls_playlist_type vod -hls_segment_filename 1080p_%03d.ts 1080p.m3u8
```
Why these choices: fixed 60-frame GOP so 6 s segments start on keyframes; **convert full range → tv range BT.709**
(full-range yuvj420p tagged bt470bg can look washed out or crushed on some browsers/TVs); mono 96 kbps AAC is enough
for one narrator + music bed (masters spend ~215 kbps on mono); keep the masters' −14 LUFS (no re-normalisation).

**Mobile compatibility.** H.264 High ≤ 4.1 + AAC-LC plays natively on every current iOS/Android browser; HLS is native
in Safari/iOS and needs hls.js (or the provider's player) on Chrome/Android desktop. 16:9 1080p is fine on phones in
landscape; the ladder lets 4G/weak Wi-Fi fall back to 720p/480p. Keep the MP4 faststart masters as the upload source.

**Captions.** WebVTT is the web format (HLS subtitle rendition or `<track>`). Converter:
`interactive/learn-site/tools/srt_to_vtt.py` (BOM/CRLF tolerant, ms padding, `-->`/`&`/`<` escaping, `<font>` and
`{\an8}` removal, overlap/empty-cue warnings, fails on end ≤ start). Tests: 8, including an in-memory conversion of all
**146 real `.srt` files** in the project folder (all pass). The 8 SRTs that exist only for older cuts must be re-timed first.

## 3. Hosting / streaming options that control access (nothing contracted)
| Option | Price model (21 Dec 2026) | Access control | Egress | Ease | Verdict |
|---|---|---|---|---|---|
| **Cloudflare Stream** | $5 / 1,000 min stored (prepaid blocks) + $1 / 1,000 min delivered; encoding + ingress free ✔ | signed tokens with expiry; domain allow-list ✔(feature known, not re-checked) | included in delivery price ✔ | highest: upload master, get HLS/DASH + player, VTT captions | **recommended for launch** |
| **Bunny Stream** | storage $0.01/GB (+ replication regions); CDN $0.01/GB EU/NA, **$0.03/GB Asia & Oceania**, volume tier $0.005/GB; standard encoding free; $1/month minimum ✔ | token auth / signed URLs; MediaCage; enterprise DRM $99/month + per licence ⚠ | per GB | high | **cheapest at scale**; alternative |
| **Mux** | per minute: input free (basic), storage from $0.0024/min at 720p (1080p ×1.25), delivery 100k min/month free then from $0.0008/min (1080p ×1.25) ✔ (docs tables differ ⚠) | signed playback IDs (JWT); DRM add-on ⚠ | per minute | high, developer-oriented | good; best analytics |
| **AWS S3 + CloudFront signed URLs/cookies** | S3 Standard ≈ $0.023/GB-month ⚠(third-party); CloudFront 1 TB/month free, then $0.085/GB (US/EU, first 10 TB) ✔; Oceania higher ⚠ | signed URLs / cookies (key groups) | per GB, priciest at scale | low: encode + package + sign ourselves | only if AWS is already used |
| **Cloudflare R2 + signed URLs (Worker)** | $0.015/GB-month (10 GB free), Class B reads $0.36/M (10 M free), **egress free** ✔; Workers paid plan ≈ $5/month ⚠ | our own Worker checks the entitlement and signs/validates URLs | free | lowest ease: we build packaging, player, auth, analytics | cheapest, most work; also the right **private archive for masters** |
| **Vimeo Streaming (ex-OTT)** | $1 per subscriber/month + 2.5 % + 30¢ per transaction ✔(Vimeo help) | their storefront & logins | included | a whole storefront, they own the checkout | no: we sell on our own site |
| Vimeo Pro/Advanced (embeds) | ≈ $125/month Advanced ⚠(third-party) | private + domain-restricted embeds (link-level, not per user) ⚠ | "fair use" | easy | weak access control |
| YouTube unlisted | free | **none**: anyone with the link can watch and share it; no entitlement check; recommendations/ads | — | easy | **not for paid content** |
| Google Drive | storage plan | share links leak; not a streaming service (download quotas, low-res transcodes, no HLS, no analytics) | quota-limited | — | **no** |
| **GitHub LFS** | storage + bandwidth budget | none for viewers (the repo is public) | budget already exhausted: `e2a-learn-masters` is blocked | — | **never: LFS is version storage for repos, not a distribution system for paid videos** |

## 4. Estimated monthly cost for 60–80 lessons (assumptions labelled)
Assumptions [ASSUME]: library 8.8 h (80 lessons, 528 min); each **active member watches 2 h/month**; rendition mix
50 % 1080p / 40 % 720p / 10 % 480p → 1.25 GB per viewing hour; audience split 50 % Europe/N. America, 50 % Oceania;
storage = ladder + originals ≈ 50 GB. Prices from §3 (list prices, no commitments, USD, excl. tax).

| Members (active) | Viewing | Cloudflare Stream | Bunny Stream | Mux | S3 + CloudFront | R2 + Worker |
|---|---|---|---|---|---|---|
| 100 | 200 h · 12k min · 250 GB | 5 + 12 = **≈ $17** | 1 + 5 = **≈ $6** | 2 + 0 = **≈ $2** | 1 + 0 = **≈ $1** | **≈ $5** (Worker plan) |
| 1,000 | 2,000 h · 120k min · 2.5 TB | 5 + 120 = **≈ $125** | 1 + 50 = **≈ $51** | 2 + 20 = **≈ $22** | 1 + 128 = **≈ $129** | **≈ $6** |
| 10,000 | 20,000 h · 1.2M min · 25 TB | 5 + 1,200 = **≈ $1,205** | 1 + 500 = **≈ $501** (≈ $126 on the volume tier) | 2 + 1,100 = **≈ $1,102** (before volume discounts ⚠) | 1 + ≈ 2,000 = **≈ $2,000** ⚠ | **≈ $7** + engineering time |

Per-member hosting cost is ≈ $0.12–0.17/month on Cloudflare Stream at every size, so hosting is not the pricing constraint.
R2 looks free but needs our own HLS packaging, player, signing Worker and analytics (engineering cost, and Cloudflare's
terms for serving video must be checked [ASSUME]).

## 5. Recommendation (owner decision)
1. **Launch on Cloudflare Stream** (simplest secure path: upload the masters, signed playback tokens checked against the
   site's entitlements, VTT captions, thumbnails, no egress surprises, ≈ $17–125/month up to 1,000 active members).
2. Re-evaluate at ≈ 2,000 active members or when Oceania traffic dominates: **Bunny Stream** is ≈ 2.4× cheaper at
   10,000 members; Mux if analytics/DRM matter more (Mux is cheapest below ≈ 1,000 members thanks to 100k free delivery minutes).
3. Keep **private masters** off the delivery platform: archive in R2 (or S3 Glacier) + the owner PC copy; never LFS.
4. Before any upload: re-supply the 35 missing current masters; re-time the 8 older-only SRTs and the chapter cards;
   refresh thumbnails from the current cuts; owner approval for publication of each lesson (all are UNPUBLISHED).

## Sources (web search, checked 21 Dec 2026; provider pages not directly reachable from this container)
- Cloudflare Stream pricing: https://developers.cloudflare.com/stream/pricing/ ✔
- Cloudflare R2 pricing: https://developers.cloudflare.com/r2/pricing/ and https://r2-calculator.cloudflare.com/ ✔
- Bunny Stream pricing: https://docs.bunny.net/stream/pricing and https://bunny.net/pricing/stream/ ✔ (DRM base fee scope ⚠)
- Mux pricing: https://www.mux.com/docs/pricing/video and https://mux.com/pricing ✔ (tables differ between pages ⚠)
- CloudFront free tier / pricing: https://aws.amazon.com/blogs/aws/aws-free-tier-data-transfer-expansion-100-gb-from-regions-and-1-tb-from-amazon-cloudfront-per-month ✔; per-GB tiers from the CloudFront pricing table as indexed ✔; Oceania rates ⚠ not checked
- S3 Standard storage: https://upstash.com/blog/aws-s3-pricing-explained-2026 ⚠ third-party
- Vimeo Streaming per-subscriber fee: https://help.vimeo.com/hc/en-us/articles/12425768622481 ✔; Vimeo plan prices: https://www.uscreen.tv/blog/vimeo-pricing-guide ⚠ third-party (competitor)
