# Adopt the Design Lab top picks in the Learn pipeline (short guide)

Nothing below is a default. Adoption = an episode generator writes a `design` block into the props and the render uses the
`E2ALearnDesign` composition instead of `E2ALearn` (same props otherwise). Owner approval is needed before any master is
re-rendered with a proposal; masters are never overwritten in place (new version folder).

## 1. Render with a design block
```bash
cd template
# props.json = the episode's current props + "design": {...}   (keep props files outside git)
flock /tmp/e2a_render.lock npx remotion render src/index.ts E2ALearnDesign out.mp4 --props=props.json \
  --gl=swangle --browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell \
  --public-dir=/home/user/e2a-tiktok-media/template/public --concurrency=2 --timeout=240000
```
Preview stills first: `PUBLIC_DIR=... npx tsx src/learn/design/tools/stills_design.mts jobs.json` (per-job `comp` and `design`).

## 2. Recommended block (zero extra authoring — all data already in the props)
```json
"design": {"caption": true, "chapterRail": true, "keyCard": true, "spotlight": true}
```
- `caption` (P01) re-draws the existing `caption` items phone-first; `chapterRail` (P05) replaces `tag` + `progress`;
  `keyCard` (P06) replaces `point`; `spotlight` (P02) follows the shot's single live `ring` (strength 0.4).
- QC: check `qc-bounds`-style overlap by eye on stills at the times of long captions and 5–6 item key cards; the spotlight must
  sit on the player the narration names (ring discipline in the edit generator).

## 3. Authored per section (generator emits them from the play + narration anchors)
- **A/B comparison (P04)** for "mistake vs correct" pairs that share the same start:
  ```json
  "split": [{"shot": "03-late", "play": "hedge-good"}],
  "ab": [{"from": 139.1, "to": 146.8, "left": {"label": "LATE RECOVERY", "sub": "pass behind the hedge", "tone": "red"},
          "right": {"label": "ON-TIME RECOVERY", "sub": "the big gets back to the roller", "tone": "gold"},
          "verdict": "...", "verdictAt": 143.5}],
  "hide": ["badge", "tag", "caption"]
  ```
  Rules: both plays validated (play validator PASS) and starting from the same set; `hide` only for the A/B window (today `hide`
  is global — for a full episode, generate the A/B section's captions/badges out of the `learn` list instead); pins are stripped
  from the split shot automatically.
- **Live gap (P07)** where the narration talks about a distance: `"liveGap": [{"from", "to", "a": "X5", "b": "O5",
  "label": "HEDGER TO ROLLER", "redAbove": 4.5, "maxM": 7}]`. The number is measured from the play; the threshold and label are
  coaching content → REVIEW_REQUIRED (coach) before publication.

## 4. Promising (owner taste call first)
`freeze: true` (P03), `playback: true` (P08 — then remove hand-placed state badges), `env` (P11 — conflicts with Visual
Standard v1 `cinema`), `E2ALearnVertical` (P12 — Reel cut-downs; needs vertical versions of intro/table/diagram/summary).

## 5. Do not adopt
`kit` presets (P10, measured worse than the current IQ kits) and `cutWipe` as a general rule (P09, Learn cameras do not flip;
use only as an optional replay stinger).
