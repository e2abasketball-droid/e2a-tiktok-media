# E2A Learn — full lesson pipeline (V005)

From a concept to a lesson ready for human review. For every stage: which tool implements it today, what it checks, and
what stays **manual**. Status words: `AUTO` = a tool does it and gates it · `ASSISTED` = a tool produces a draft a person
must review · `MANUAL` = no tool, a person decides. Nothing in this pipeline publishes, schedules or spends credits
without an explicit owner order (CLAUDE.md §4, rule 8).

| # | Stage | Tool(s) in the repo | Kind | Manual part |
|---|---|---|---|---|
| 0 | **Prevention checklist** | `tools/learn_knowledge/learn_knowledge.py checklist --title … --topics …` (67 historic errors + owner rules, grouped by stage) | AUTO | Tick each box with evidence |
| 1 | **Concept** | `docs/e2a-learn/academy/academy.json` (level, module, prerequisites, gaps — academy agent), `docs/e2a-learn/content/concepts.json`; PLAYBOOK tab (no repeats, CLAUDE.md §5.1) | ASSISTED | Owner chooses the concept and its place in the path |
| 2 | **Research** | `docs/e2a-learn/knowledge/rules.json` (FIBA OBR 2024 articles + NBA differences), `tactics.json` (owner-corrected principles) | ASSISTED | Coach verifies tactics; many coaching sites are DNS-blocked → sources marked "not live-verified" |
| 3 | **Tactical validation** (basketball first, rule 7) | Play generators `template/tactical/specs/_gen-*.py` / Lab `tools/lab/pipeline/run.py` stages `play`+`gates`; validators `tools/*_validate.py`, `tools/iq_play_validate.py`; `template/learn/tools/learn_qa.py` + `learn_qa_v3.py` (ball rules, 3 s, travel, carry, pass apex/body, overlap); `tools/learn_knowledge/detectors.py` (stance shuffle, corner empty, help commit, low man, short corner, 3v2 spacing, goal side…); `lane3s_audit.py`, `spacing_audit.py`, `ballhandling_audit.py`, `matchup_audit.py` | AUTO (+ coach) | Coach confirms the reads are the ones the lesson teaches (detectors flag, they do not judge style) |
| 4 | **Script** | `tools/pcd.py` (PCD sheet), Lab `script` stage (`narration_styles` / `direct_script`), `tools/learn_knowledge/text_lint.py` (SYS-10 US spelling, SYS-11 titles not numbers, absolutes, AI labels) | ASSISTED | Owner approves the script (English, short phrases, tags) |
| 5 | **Storyboard / edit plan** | Episode generator `template/tactical/episodes/_gen-<id>.py` (shots anchored to unique phrases), Lab `edit` stage; `learn_qa.py` E-codes (remap, repeated play for mistake/correct) | ASSISTED | Owner/editor approves the story (one screen one focus, MISTAKE #N → THE RIGHT WAY) |
| 6 | **Animation** | Remotion + three.js engine (`template/`), v33 athletes, `leg_audit33.mts`, `motion_audit33.mts`, `ball_contact_audit.mts`, `pass_apex_audit.mts`, `apex_v33_audit.mts`; check `K-LEGS-FLAG` (v33legs on every play) | AUTO (+ visual) | Stills at phone size looked at by a person |
| 7 | **Narration** | `tools/narrator.py params|check|process` (Nathaniel, eleven_v4, one continuous take), `tools/e2a_narration_validator.py`, **`tools/e2a_script_integrity.py` with real STT** | ASSISTED · **paid** | Owner approves credits before any TTS/STT; a person listens |
| 8 | **Edit / mix** | `voice-dynamics.py --preserve --mix-lufs -14`, `tools/audio/e2a_sound_events.py` (SFX library only), `template/learn/tools/mix_dropout_audit.py`, `splice_edge_audit.py`, `tools/learn_knowledge/audio_detectors.py` (beeps, music under voice, −14 LUFS) | AUTO (+ listening) | Human listening (never claimed by a tool) |
| 9 | **Pre-render gate** | `tools/learn_knowledge/learn_knowledge.py check <props|folder> [--srt] [--audio --music]` → exit 1 on a gate rule; rules it cannot evaluate are `NOT_CHECKED`, never PASS | AUTO | Decide on REVIEW items |
| 10 | **Render** | `npx remotion render … --gl=swangle` (one at a time, lock `/tmp/e2a_render.lock`), Lab `render` stage | AUTO | — |
| 11 | **QC** | `scripts/qc-video.py`, `qc-floor-flicker.py`, `frame-fit.mts`, `learn_qa.py check_file` (A/V length, loudness, true peak), STT of the last 10 s, SRT (`srt.py`, `sys7_captions.py`, `text_lint.lint_srt`) | AUTO (+ watch) | Owner watches the master; automatic QC PASS ≠ approval |
| 12 | **Resources** | **`tools/learn_unit/build_unit.py`** → `unit.json` + `UNIT.md` + SVG diagrams (summary, key concepts, glossary, examples, common mistakes, conclusions); pilot lesson packs `docs/e2a-learn/pilot-resources/build.py` (drills, coach guide) | ASSISTED | Coach reviews diagrams/texts (status `PENDING_HUMAN_REVIEW`); drills still written by hand |
| 13 | **Questions** | `build_unit.py` FACT questions (answers computed from play data → `AUTO_VALIDATED`) + MISTAKE questions (video captions → `COACH_REVIEW`); question bank `docs/e2a-learn/assessments/bank.json` (assess agent) | ASSISTED | Coach approves wording and teaching value |
| 14 | **Catalog** | `build_unit.py` `catalog_item` (contract 2 shape, `publication_status: UNPUBLISHED`); `docs/e2a-learn/academy/catalog.json` (academy agent) | AUTO | Owner decides access (FREE_DEMO/MEMBERS) and publication |
| 15 | **Human review** | `ENTREGA*.md`, `CHECKLIST_HUMANO.md` (Lab package stage), `UNIT.md` | MANUAL | **Owner and coach approval — the only approval** |
| ↺ | **Learning loop** | Owner correction → `learn_knowledge.py add-error` (evidence required) → regression test `template/learn/tools/tests/test_regression_*.py` → detector → `learn_knowledge.py suite` coverage table → next checklist includes it | AUTO (+ writing the test) | Writing the test/detector for a new kind of error |

## Commands (one lesson, end to end, after the master exists)

```bash
python3 tools/learn_knowledge/learn_knowledge.py checklist --title "E2AL-0NN <title>" --topics zone --out CHECKLIST.md
python3 tools/learn_knowledge/learn_knowledge.py check <props.json> --srt <master.srt> --audio <mix.wav> --music <music.wav> --md CHECK.md
python3 tools/learn_unit/build_unit.py --props <props.json> --id E2AL-0NN --video <master.mp4> [--academy-dir docs/e2a-learn/academy]
python3 tools/learn_knowledge/learn_knowledge.py suite --json SUITE.json
```

## Known gaps (not automated today)
- Tactical **meaning** (is this the best read?) — coach only. Detectors find patterns that were wrong before.
- Drills and coach guide of a lesson pack — hand-written (pilot-resources); `build_unit.py` does not invent drills.
- 3D-only checks (`leg_audit33.mts`, `frame-fit.mts`, floor flicker) need the Remotion environment and are not in the
  Python prevention suite; `caption_cover.py` and `help_audit.py` (X-out) live only on episode branches.
- Listening / watching: never claimed by any tool.
