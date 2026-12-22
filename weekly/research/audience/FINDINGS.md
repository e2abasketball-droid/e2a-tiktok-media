# E2A Weekly — Audience Intelligence findings (Team B)

Date: 2026-12-21. Sources: `studies.json` (40 entries: 32 research/industry `AUD-S..`, 8 platform `AUD-P..`).
Rules: `../../data/production_rules.json` (PR-001…PR-026). Metrics: `METRICS_SPEC.md`.

**Verification caveat.** Web fetch was blocked for every host tried in this session (developers.facebook.com,
about.instagram.com, tiktok.com, support.google.com), so **every source was checked from search abstracts or snippets
only** and is marked "not live-verified" in `studies.json`. Effect sizes quoted from secondary summaries are flagged.
No study measured *E2A-type* outcomes (follows per 1k views of a sports recap Reel). So everything below is either
transferred evidence (lab learning, TV news, advertising) or a hypothesis that needs testing.

Labels: **E** = evidence (cited) · **H** = hypothesis (our inference) · **O** = opinion/brand preference.
Confidence: high / medium / low.

## Experiments referenced
| ID | Test (one variable, ≥4 episodes per arm, compare to trailing median) | Primary metric |
|---|---|---|
| EXP-001 | Open: single spectacular story vs 3-headline tease | 3-s skip rate, avg % watched |
| EXP-002 | 5 stories / ~50 s vs 8 stories / ~77 s | avg % watched, sends+saves+follows /1k |
| EXP-003 | Story counter "3/5" on vs off | retention at boundaries |
| EXP-004 | Narration ~170 wpm vs ~195 wpm | avg % watched, comprehension comments |
| EXP-005 | One gold-highlighted key stat per story vs multi-stat cards | saves /1k, retention |
| EXP-006 | One light humour line vs none | sends /1k, negative-comment share |
| EXP-007 | No presenter vs stylised E2A host (open/close ≤3 s) | avg % watched, follows /1k, "AI" comments |
| EXP-008 | CTA "send to a teammate who…" vs "follow for next week" | sends /1k vs follows /1k |
| EXP-009 | Fixed recurring skeleton held for 6 episodes (no arm; trend) | follows /1k trend |
| EXP-010 | Add a 1-line "why it matters / tactical takeaway" per story vs pure news | saves /1k, follows /1k |

Statistical note: with one episode a week, an arm needs ~4–6 episodes before anything is readable. Treat early results as
directional, and never change two variables in the same week.

---

### Q1. What keeps someone watching a news video?
- **E:** Short news video is mainstream. Two-thirds of the DNR 2024 sample watch weekly, and people cite authenticity, convenience and fit with their interests (AUD-S22). Arousal improves memory and capacity allocation, and high-arousal content is shared more (AUD-S10). Curiosity gaps engage reward circuitry and improve memory for answers (AUD-S08). Instagram names watch time as a top Reels signal (AUD-P01), and the API now exposes a 3-s skip rate (AUD-P03).
- **H:** Retention comes from a fast payoff, a specific open question, and no dead time.
- **Rule:** PR-001, PR-003, PR-013 (no silence > ~2.9 s). **Confidence: medium.**

### Q2. Right duration for a sports recap?
- **E:** Shorter videos were more engaging in 6.9M MOOC sessions (AUD-S06), but that was long-form and educational. Design matters more in system-paced media (AUD-S01). No study gives an optimal length for a Reel recap.
- **H:** 77 s with 8 stories is probably past the retention sweet spot for non-followers. 45–60 s is a safer default.
- **Rule:** PR-004, tested in EXP-002. **Confidence: low.** Do not treat any number here as established.

### Q3. How many stories before saturation?
- **E:** Serial-position effects in broadcast news mean middle items are recalled least (AUD-S12). Segmenting lowers load (AUD-S03). Working-memory limits underpin the coherence and segmenting principles (AUD-S01).
- **H:** About 5 stories with clear boundaries. Stories 6–8 add length but probably little recall or sharing.
- **Rule:** PR-004, PR-005, PR-007. EXP-002. **Confidence: low.**

### Q4. Open with the spectacular story, or tease several?
- **E:** Curiosity needs a specific gap plus some prior knowledge (AUD-S07, AUD-S08). Clickbait-style teasing did not reliably raise curiosity (AUD-S09). TikTok guidance says to state the proposition in the first 3 s (AUD-P04).
- **H:** For non-followers, the strongest single story likely wins the first 3 s. For followers, a tease may work. The two audiences differ.
- **Rule:** PR-001, PR-002. EXP-001. **Confidence: low.**

### Q5. Which headline types create interest?
- **E:** Concrete, specific gaps work. Vague forward-referencing headlines are not reliably better and cost credibility (AUD-S09, AUD-S07). Surprise, awe and practical usefulness predict sharing (AUD-S10).
- **H:** "Name + number + surprise" headlines ("17-year-old drops 30 in EuroLeague") beat "You won't believe…".
- **Rule:** PR-003, PR-019. **Confidence: medium.**

### Q6. When to show a presenter?
- **E:** Instructor-presence meta-analyses find no learning gain, but higher motivation (AUD-S28). Another finds a small retention gain, and that the presenter pulls gaze away from the relevant visuals (AUD-S29). The informal talking head was more engaging in MOOCs (AUD-S06). Parasocial bonds drive involvement (AUD-S16).
- **H:** A presenter helps identity and motivation at the open and close, and hurts during stats.
- **Rule:** PR-016. EXP-007. **Confidence: medium** for "off-screen during data". **Low** for net growth effect.

### Q7. How often should visuals change?
- **E:** No study gives an optimal cut rate for social news. TikTok guidance says to use transitions and graphics to hold attention, with text at 5–10 words per second (AUD-P04). Signalling, coherence and contiguity favour one idea at a time (AUD-S01, AUD-S02, AUD-S05). Lang's pacing work exists, but its findings were not verified here.
- **H:** Change the visual every ~2–4 s, but never before the viewer can read a stat.
- **Rule:** PR-012 (owner standard: one visual idea at a time). **Confidence: low.**

### Q8. Voice speed?
- **E:** Radio guidance is 160–180 wpm, and perception shifts with rate (AUD-S13). Older work cited in secondary sources suggests faster speech raises perceived competence and slower speech lowers it (not verified).
- **H:** ~170 wpm is a comprehension-safe default for a non-native-heavy international audience. Faster rates may feel more energetic.
- **Rule:** PR-013. EXP-004. **Confidence: medium** for the baseline, **low** for the optimum.

### Q9. How much humour before credibility suffers?
- **E:** Humour raises attention and liking but lowers source credibility (meta-analysis, AUD-S14). Harsh satire lowers credibility while gentle satire showed no effect, and satire raises distrust of its target (AUD-S15).
- **H:** One light, self-aware line per episode, kept away from facts, injuries and people.
- **Rule:** PR-015. EXP-006. **Confidence: medium.**

### Q10. News counter, yes or no?
- **E:** Segment signalling helps (AUD-S03, AUD-S02). No direct evidence on counters in feeds.
- **H:** A counter reduces uncertainty ("how long is this?"), but showing "8" early may trigger exits.
- **Rule:** PR-006. EXP-003. **Confidence: low.**

### Q11. Reveal the story upfront, or hold it back?
- **E:** Curiosity improves memory for the answer when the question is specific (AUD-S08). TikTok says to state value early (AUD-P04). An unpaid tease damages credibility (AUD-S09).
- **H:** Reveal *what* the story is upfront. Hold back *the outcome or number* for 2–5 s, never longer.
- **Rule:** PR-001, PR-003. **Confidence: medium.**

### Q12. Effect of familiarity with a recurring format?
- **E:** Mere exposure increases liking, r ≈ .26 per a secondary review, and the effect is stronger with variety and delay (AUD-S30). PSRs build with repeated exposure to a consistent persona (AUD-S16).
- **H:** A fixed skeleton (sting, number, voice, weekday) with fresh content should build habit. Identical content would wear out.
- **Rule:** PR-022, PR-014. EXP-009. **Confidence: medium.**

### Q13. What turns casual viewers into followers?
- **E:** No peer-reviewed study of follow conversion on Reels was found. Instagram treats sends as more important for unconnected (non-follower) reach (AUD-P01). Originality is required for recommendability (AUD-P02). PSR and identification predict involvement (AUD-S16).
- **H:** A promise of recurring value ("every Monday"), a recognisable persona, and a niche no one else covers (European hoops explained) together drive follows. E2A's tactical-explainer history supports "explain, don't just report" (owner-reported aggregate, not re-verified).
- **Rule:** PR-018, PR-021, PR-022, PR-024. EXP-008, EXP-010. **Confidence: low.**

### Q14. Identification with players and teams?
- **E:** PSRs correlate strongly with homophily and identification (AUD-S16). Wishful identification mediates PSRs with virtual influencers too (AUD-S17). Team-identification research exists but was not verified here.
- **H:** Stories about players the audience aspires to (young Europeans, Australians abroad) draw more saves and follows than generic NBA results.
- **Rule:** PR-024 (brand preference). **Confidence: low.**

### Q15. Which news triggers conversation?
- **E:** High-arousal emotion, including anger and anxiety, increases transmission (AUD-S10).
- **H:** Debatable takes (MVP races, controversial calls, rule changes) drive comments. Outrage can also drive comments while hurting brand trust.
- **Rule:** PR-019. Prefer debate prompts over outrage. **Confidence: medium** (sharing), **low** (comments).

### Q16. What gets shared among teammates?
- **E:** Practical usefulness and surprise predict sharing (AUD-S10). Instagram tracks DM sends per reach (AUD-P01).
- **H:** Rule explanations, "you can use this" plays and wild stats get sent to teammates. A specific recipient CTA may raise sends.
- **Rule:** PR-018, PR-021. EXP-008, EXP-010. **Confidence: low/medium.**

### Q17. Educational value?
- **E:** Multimedia principles improve comprehension, more so in system-paced media (AUD-S01). Narrative transportation drives engagement and persuasion (AUD-S31).
- **H:** A one-line tactical takeaway per story fits E2A's identity and may raise saves (reference value).
- **Rule:** PR-018, PR-020. EXP-010. **Confidence: low/medium.**

### Q18. Can a virtual presenter build a recognisable identity?
- **E:** Virtual influencers can form PSRs through trustworthiness and wishful identification (AUD-S17, one survey). Humans are generally more trusted (narrative review, low quality). Repeated exposure builds liking (AUD-S30).
- **H:** Yes, if it is consistent, stylised and clearly an E2A character rather than a fake human. The voice (Nathaniel) already provides continuity.
- **Rule:** PR-014, PR-016. EXP-007. **Confidence: low.**

### Q19. When does an avatar reduce trust?
- **E:** The uncanny effect is large, especially for distorted or near-real faces (g = 1.01 overall, AUD-S18). One study found AI anchors rated less credible than human anchors, with labels not closing the gap (AUD-S19). Another found parity (AUD-S20), so results are inconsistent. AI disclosure lowers trust even though readers want it (AUD-S21). Only 19–21% of people are comfortable with news made mostly by AI (AUD-S23, AUD-S25).
- **H:** Trust drops when the avatar is near-photoreal, delivers hard facts, or seems to hide that it is AI.
- **Rule:** PR-016, PR-017. Platform labelling may be required for photorealistic synthetic media (AUD-P07, owner rule 9 "unless required"). **Confidence: medium.**

### Q20. Best voice + image + stats combination for comprehension?
- **E:** Temporal and spatial contiguity have large effects (AUD-S05, AUD-S01). Signalling helps (AUD-S02). Audio-visual redundancy (pictures that show what is said) aids story understanding (AUD-S11). Keyword text beats verbatim text (AUD-S04).
- **H:** Narrator says the number → the same number appears in gold beside the player photo at that instant → one stat per beat.
- **Rule:** PR-008, PR-009, PR-010, PR-011. **Confidence: high** (as learning evidence transferred to feeds).

---

## Strongest findings (transferable with reasonable confidence)
1. Sync graphics to narration and show one highlighted stat at a time (contiguity + signalling meta-analyses).
2. Visuals should literally show what is said, with keyword text only (audio-visual redundancy, verbal redundancy).
3. Humour lowers source credibility. Keep it light and away from facts (Eisend meta-analysis).
4. High-arousal, surprising and useful stories get shared (Berger & Milkman).
5. A near-photoreal AI human presenter is the riskiest option (uncanny-valley meta-analysis, AI-news comfort surveys).

## Weakest areas (low evidence; must be decided by E2A's own experiments)
- Optimal length and story count for a sports recap Reel (Q2, Q3).
- Follow conversion drivers on Reels (Q13). No peer-reviewed data was found.
- Story counter, cut frequency and tease vs reveal (Q7, Q10, Q4).
- Virtual-presenter identity over time (Q18). The studies are single surveys or experiments with contradictory results.
- Platform ranking claims (e.g. the "sends = 3–5× likes" multiplier) are unconfirmed second-hand reports.

## Memory / context notes
- Owner rules used (from repo CLAUDE.md): Nathaniel voice, minimal white subtitles, no AI labels unless required, no silence > ~2.9 s, and one visual idea at a time.
- Historic performance figures (Double Pin vs 2-3 zone ~1.96M reach; Spain PnR ~1M; NBA–Europe documentary and A/B/C quiz reels <6k) are **owner-reported aggregate, not re-verified**. They were not pulled from Metricool (by design).
