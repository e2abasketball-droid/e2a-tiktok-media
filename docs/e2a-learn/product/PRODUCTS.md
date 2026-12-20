# E2A Learn: product & monetization lab (V004 WS12)

Status: **[PROPOSAL]**, 20 Dec 2026. Internal document. No prices, no sales, no billing provider, no domains, nothing
published. No customers, revenue, testimonials or usage metrics exist and none are claimed here. Every "exists today" item
cites a path in the media repo (`e2a-tiktok-media`, branch of V004 integration); the machine-readable version is
`interactive/learn-product/products.json` (its build fails if a cited path does not exist).

Related: `ARCHITECTURE.md` (subscriptions, permissions, licences, white-label tenancy, billing mapping) ·
prototypes `interactive/learn-product/` (chooser, onboarding, plans mock) and `interactive/learn-coaches/` (coach tools).

## 0. What actually exists (shared foundation)

| Asset | State | Path |
|---|---|---|
| 60 masterclasses E2AL-001…060 (English, 16:9, 6.26 h) | Rendered, **unpublished, none owner-approved**; private masters repo | `docs/e2a-learn/E2A_LEARN_REGISTRY.json`, `docs/e2a-learn/E2A_LEARN_DEVELOPMENT_STATUS.md` |
| Chapter cards for all 60 | Built | `docs/e2a-learn/pilot-resources/chapters.json` |
| Lesson packs (learning sheet, 3 drills + SVG diagrams, 5 questions, coach guide) | **11 of 60**, REVIEW_REQUIRED (coach) | `docs/e2a-learn/pilot-resources/out/lessons.json`, `build.py`, `test_build.py` |
| Automatic QC of the masters | QC V2.1, 60 reports (not owner approval) | `template/learn/tools/learn_qa.py`, `docs/e2a-learn/qa/` |
| Basketball IQ trainer (15 questions validated against the plays) | Prototype, coach review pending | `interactive/learn-iq/` |
| Learner platform prototype (catalog, lesson view, paths, progress in browser) | Prototype V01 | `interactive/learn-platform/` |
| Coach & team tools (dashboard, assign, assess, recommend, session/season plan, white-label) | Prototype V004 with DEMO data | `interactive/learn-coaches/` |
| Onboarding → personal path, product chooser, plans mock | Prototype V004 | `interactive/learn-product/` |
| Production engine (Remotion + three.js, 1,534 tactical plays, Learn composition) | In use for the masters | `template/src/learn/E2ALearn.tsx`, `template/tactical/plays/` |
| 3D white-label brand configs (lab) | Lab, other branch | `template/src/lab/brandkit.ts` on `claude/project-thread-r27ykq` |
| Concepts / glossary / assessments / paths content | Being produced by the V004 content workstream; prototypes show empty states until then | `docs/e2a-learn/content/` (contract) |

**Not existing:** accounts, backend, video hosting with access control, payments, privacy policy, terms, mobile apps,
any approved lesson, any real user. Everything below is built on that honest baseline.

## 1. E2A Learn Players
- **Target user:** players ~13+ (and parents for minors) in clubs/schools who want to understand the game.
- **Problem:** player content is mostly highlights or drills without the why; little structured, level-appropriate teaching
  of reads and team concepts.
- **Value proposition:** short, structured European-style masterclasses with chapters, a learning sheet, self-check questions
  and a personal path by level, position and goals.
- **Essential features → repo:** catalog + chapters + search (`interactive/learn-platform/`); lesson pack view
  (`lessons.json`, 11 lessons); personal starting path from onboarding (`interactive/learn-product/`); progress (browser-only
  in the prototypes).
- **Potential premium:** full library vs free sample; full IQ trainer; printable drill sheets; path certificates (only once
  assessments are coach-approved).
- **Dependencies:** owner approval of masters; coach review of packs; protected video hosting; accounts + entitlements;
  parental consent flow.
- **Estimated technical cost:** **6–9 developer-weeks** (1 full-stack dev; reuse prototype UI; managed auth + managed video
  hosting; content already produced; excludes content review time and legal work).
- **MVP requirements:** accounts (minor/guardian consent), catalog + lesson view with protected streaming, ≥ 11 reviewed
  lesson packs, synced progress, free-sample vs full-access entitlement.
- **Pending before launch:** owner approval of the 60 masters (0 approved; several audio checks blocked in the status doc),
  coach review of 11 lessons, packs for the other 49, privacy policy, hosting decision, pricing (TBD).

## 2. E2A Learn Coaches
- **Target user:** youth/amateur coaches with one or two teams.
- **Problem:** no time to turn video into practice; no simple way to see which players have understood a concept.
- **Value proposition:** assign lessons, run short assessments, see mastered vs pending concepts per player, get rule-based
  recommendations and export a session plan made of real drills.
- **Essential features → repo (all in `interactive/learn-coaches/`, DEMO data):** coach dashboard with mastery by concept;
  assignment to team/group; assessment builder from the lesson item bank; rule-based recommendations; session planner with
  time budget and print/HTML/Markdown export; season plan week by week; white-label theme.
- **Potential premium:** unlimited teams/players, custom assessments and season templates, recommendations, drill editor /
  playbook export (playbook format `e2a.playbook/v1` owned by the V004 playbook workstream).
- **Dependencies:** Players product (players need accounts); concepts/assessments content; coach review of drills and of the
  recommendation thresholds (75 % / 50 % / 80 % are proposals).
- **Estimated technical cost:** **8–12 developer-weeks** on top of the Players MVP (same backend; data model in
  `ARCHITECTURE.md`; web only).
- **MVP requirements:** coach account + 1 team + player invites, assign lesson + completion, quiz results per player,
  session plan export.
- **Pending before launch:** reviewed assessments with pass marks, invitation flow with minors' consent, validated
  recommendation rules, privacy rules for coach visibility.

## 3. E2A Basketball IQ
- **Target user:** players and coaches wanting decision practice; possible low-friction entry product.
- **Problem:** players learn plays, not reads; few tools test the decision at the exact moment on a real play.
- **Value proposition:** questions frozen at the decision moment of real E2A plays, each validated against the play data,
  with levels and explanations, linked to the masterclass.
- **Essential features → repo:** trainer (`interactive/learn-iq/index.html`, 15 questions, 3 levels); validation of every
  question against the play (`interactive/learn-iq/build_scenarios.py --selftest`); links to lessons
  (`interactive/learn-platform/build.py`).
- **Potential premium:** larger bank, streaks, team leaderboards in the coach view, position packs.
- **Dependencies:** more validated scenarios (switch, X-out and full transition defence have no clean clip yet per the status
  doc), accounts for progress.
- **Estimated technical cost:** **3–5 developer-weeks** (reuse renderer; backend shared with Players).
- **MVP requirements:** ≥ 30 reviewed questions, levels/progress per account, private results page (no social posting).
- **Pending before launch:** coach review of the 15 questions, more plays, free vs paid split.

## 4. E2A Learn Teams (clubs & academies)
- **Target user:** club/academy directors and technical coordinators with several teams and coaches.
- **Problem:** no shared curriculum or playing language across age groups and no cross-team visibility.
- **Value proposition:** club seats, common season curriculum, cross-team progress and a white-label app in the club's colours.
- **Essential features → repo:** white-label themes from one brand file with WCAG checks
  (`interactive/learn-coaches/clubs/*.json`, `build.py`; 3 fictional demo clubs); teams/groups/roles
  (`interactive/learn-coaches/`); seats and licences (`ARCHITECTURE.md`, design only).
- **Potential premium:** custom domain/branded app (later), club curriculum builder, director reports, 3D white-label intros
  (lab composition on `claude/project-thread-r27ykq`, not integrated).
- **Dependencies:** Coaches product; multi-tenant backend; **written authorisation for any real club name/logo**; contracts and
  data-processing terms.
- **Estimated technical cost:** **10–16 developer-weeks** after the Coaches MVP (tenancy, admin console, seat management;
  billing integration excluded).
- **MVP requirements:** club admin console (teams, coaches, seats), club theme (colours + authorised logo), shared season
  plan, director report.
- **Pending before launch:** owner decision on a B2B offer, legal (DPA, minors), no real club shown without authorisation.

## 5. Cost summary and recommended order (proposal)

| Step | Product | Dev-weeks | Cumulative | Gate before starting |
|---|---|---|---|---|
| 1 | Players + IQ (one web app, shared account) | 9–14 | 9–14 | Owner approves a first set of masters + hosting choice |
| 2 | Coaches | 8–12 | 17–26 | Reviewed assessments, consent flow |
| 3 | Teams | 10–16 | 27–42 | Owner decides B2B offer; legal |

Assumptions for every estimate: one experienced full-stack developer, managed services (auth, database, video hosting),
web only, content already produced, excludes content review, legal, design polish and any billing integration. They are
order-of-magnitude estimates, not quotes.

## 6. Pricing mock rules
`interactive/learn-product/` shows four tiers (Players Free, Players Plus, Coaches, Teams & Clubs) with price **TBD** and
disabled buttons labelled "Not available: prototype", under the banner "PROTOTYPE – NO REAL PRICES – NOT FOR SALE". The
build rejects any amount or currency and any payment/checkout code.

## 7. Open questions for the owner
1. Which product first (recommended: Players + IQ together)? 2. Free sample size? 3. Hosting/video provider? 4. Target
markets for launch (Australia / Spain / both) and data region? 5. B2B appetite for clubs (Teams)? 6. Who reviews lesson
packs (coach) and with what sign-off record?
