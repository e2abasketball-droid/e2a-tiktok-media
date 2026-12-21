# E2A Learn knowledge base (v1.0.0)

Versioned memory of what E2A Learn has learned from owner corrections, so a future session (Claude, ChatGPT or a human)
does not repeat a past mistake. Every entry cites its source (owner message date/thread, file path or commit).
Nothing here is an approval: automatic PASS is never owner/coach approval.

## Files (generated — do not edit by hand)

| File | What | Source of truth |
|---|---|---|
| `errors.json` / `ERRORS.md` | 67 historic errors: description, root cause, affected videos, fix, prevention rule, regression test, detector + limits | `tools/learn_knowledge/errors_src.py` (+ `errors_added.json` for new corrections) |
| `rules.json` | FIBA Official Basketball Rules 2024 articles used in lessons + NBA differences (NBA items marked REVIEW_REQUIRED where not live-verified) | `knowledge_src.py` |
| `tactics.json` | Tactical principles the owner has corrected (help, low man, spacing, press, zone…) | `knowledge_src.py` |
| `creative.json` | Creative preferences (one screen one focus, mistake/right way, hook, tone) | `knowledge_src.py` |
| `av_norms.json` | Audiovisual norms (−14 LUFS, captions SYS-3..7, SRT, narrator, no bounce SFX) | `knowledge_src.py` |
| `systems.json` | Production systems/tools and what each one guarantees | `knowledge_src.py` |
| `approved_examples.json` | Versions the owner referenced or corrected (none is "approved for publication") | `knowledge_src.py` |
| `methods.json` | Working methods (validate basketball first, STT the master, fix propagation…) | `knowledge_src.py` |
| `feedback.json` | Empty structure for future user/learner feedback | `knowledge_src.py` |
| `index.json` | Counts, schemas, version | `build.py` |

## How a future session uses it

1. **Before a new lesson**: `python3 tools/learn_knowledge/learn_knowledge.py checklist --title "<lesson>" --topics zone,press --out CHECKLIST.md`
   (owner rules + every prevention rule relevant to the topics, grouped by production stage).
2. **Before rendering**: `python3 tools/learn_knowledge/learn_knowledge.py check <props.json|episode folder> [--srt f.srt] [--audio master.wav --music music.wav] --md CHECK.md`
   Exit 1 = a gate rule failed. Rules the run could not evaluate are `NOT_CHECKED`, never PASS.
3. **When the owner corrects something**: `learn_knowledge.py add-error --template > new.json`, fill it (evidence is
   mandatory), `learn_knowledge.py add-error --from new.json` (validates + rebuilds), then add
   `template/learn/tools/tests/test_regression_<area>.py::test_err_<...>` and set `"test"`.
4. **Prevention suite**: `python3 tools/learn_knowledge/learn_knowledge.py suite [--json out.json]` runs every regression
   test and prints the coverage table (errors with / without a test).
5. **Rebuild after editing a `*_src.py`**: `python3 tools/learn_knowledge/build.py` (`--check` validates only: unique ids,
   evidence present, referenced test exists by AST, detector tool exists).

## Status words
`VALIDATED_AUTO` (an automatic test reproduces the error and the detector catches it) · `PENDING_HUMAN_REVIEW` ·
`NO_AUTOMATIC_TEST (reason)` · `REVIEW_REQUIRED (coach)` for tactical/rule content not verified against a live source.
