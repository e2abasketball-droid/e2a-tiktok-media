# 13 — Keeping future sessions small (without losing knowledge)

No exact token savings are promised: nothing here was measured. These are the practices that removed the biggest
sources of context growth seen in past threads (attachment caps of 24/96 reached, multi-hour threads mixing reels,
engine research and publishing).

1. **One thread per video or per engine phase.** Do not mix rendering, publishing troubleshooting, website work and
   research. When a thread changes goal, ask the coordinator for a new thread. Long-running lines keep their own threads
   (comedy, football, Film Room, YouTube library).
2. **Bootstrap small, load on demand.** `CLAUDE.md` (< 150 lines) + `CURRENT_PRODUCTION_STATE.md` first; then only the
   numbered doc for the task; then the specific source files (`grep -n`, `sed -n a,bp`), never whole directories.
3. **State on disk, not in chat.** Each delivery writes `ENTREGA.md` in its folder and one memory note `[[e2a-<slug>]]`;
   update `CURRENT_PRODUCTION_STATE.md` at the end. The next session reads those instead of history.
4. **Small tool outputs.** Redirect render/build logs to files and `tail -20`; use `--quiet`/`-v error` for ffmpeg; list
   assets with `ls | head`; never cat JSON props or play dumps whole (use python one-liners for keys).
5. **Structured handoffs.** Briefs from the owner are saved as files in the delivery folder and referenced by path,
   not re-pasted. Decisions go to memory with date/time and the owner's words.
6. **Reuse durable techniques.** New reusable features go to `template/TACTICAL3D.md` (changelog) and the topic file
   here, not only to a thread's chat. Consider skills for repeated procedures (e.g. "trial variant + Metricool schedule",
   "new tactical reel pipeline") — propose to the owner; don't create silently.
7. **Model use (suggestion only, nothing changed):** routine work (Metricool read-backs, scheduling from a ready package,
   contact sheets, doc updates) suits a cheaper/faster model; deep reasoning is worth it for tactics validation,
   engine/animation changes and debugging renders.
8. **Background long runs** (renders > 10 min) with tracked commands; don't poll in-turn.
9. **Memory hygiene:** project memory notes must stay < 4 KB each; when one grows (several videos had 5+ updates),
   summarise and point to the delivery folder's ENTREGA.md.
10. **Compaction in this project chat**: `/compact` doesn't apply to claude.ai project threads; the equivalent is to
   **close the thread and start a new one** that reads `CLAUDE.md`, `CURRENT_PRODUCTION_STATE.md` and the memory notes.
   In a Claude Code CLI session on this repo, `/compact` (optionally with a focus instruction) can be used after the
   checkpoint is pushed.
