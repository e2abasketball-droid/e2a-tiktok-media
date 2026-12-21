# P0 double dribble — re-render recipes for the masters that are only on the owner's PC (V005 p0fix, 21 Dec 2026)

Status of these 5 lessons: **BLOCKED (needs the master back)**. The play data and props are fixed and validated on branch
`v005/p0fix` (`template/learn/episodes/E2AL-0NN/e2al0NN.props.p0v005.json`, `template/tactical/plays/*-v005.json`);
before/after stills: `/mnt/project-files/E2A_LEARN/V005/FIXES/P0/stills_before_after/`.
Nothing is rendered until the current master is available in the cloud (copy it as byte parts into
`/mnt/project-files/E2A_LEARN/E2AL-NNN_*/V<cur>/`, like the other masters).

| Lesson | Current master (owner PC) | Source commit (episode branch) | Play | Held (play s) | Master frame ranges to re-render (from the props) | New version |
|---|---|---|---|---|---|---|
| E2AL-038 | V2 | `0ff5110` (claude/project-thread-3wfnbj) | `c9-drag` (same data as 059) | O1 2.80–3.69 (0.89 s) | `8163-8467` (09-talk, 09-drag; 4:32.1–4:42.2) | V3 |
| E2AL-031 | V2 | `a0161ac` (claude/project-thread-pyjhn7) | `screenmm` | O1 1.60–2.52 (0.92 s) | `5690-5915` (06-smm, 06-pop; 3:09.7–3:17.2) | V3 |
| E2AL-040 | V2 | `d073309` (claude/project-thread-x5wp2q) | `bscreen` | O1 3.95–5.15 (1.20 s) | `2305-2347,4617-4747,8863-8934` (03-talk, 07-ball, 11-7b) | V3 |
| E2AL-025 | V2 | `4a13fd1` (claude/project-thread-wh260s) | `reverse` | O2 9.63–10.23 (0.60 s) | `3661-3700,4184-4258,6237-6310,6393-6481,6485-6696` (05-swap, 06-pair, 09-cross, 09-backline, 09-contain) | V3 |
| E2AL-007 | V4 | `3f12334` (claude/project-thread-41dscu) | `mid-bad`, `mid-static`, `bl-empty` | O1 2.31–2.71 / 2.54–2.94 (0.40 s) | `4407-4526,6645-6949,11697-11827,11860-11983` (04-bad, 05-empty, 09-4, 09-5) | V5 |

The ranges are every frame where a changed play time (merged dribble ± 0.25 s) is on screen; `master_splice.py` widens them
to whole GOPs. Recompute them with the real frame count of the master (last argument) to be safe (step 3).

## Recipe (example E2AL-038; replace NNN / commit / version / ranges from the table)
```bash
# 0. one master at a time; disk: ~0.7 GB master + ~2.3 GB bundle
R=/home/user/e2a-tiktok-media; T=$R/../wt/p0fix/template        # T = a checkout of branch v005/p0fix (tools + fixed props)
N=038; C=0ff5110; CUR=V2; NEW=V3; MASTER=/tmp/p0/E2AL-$N.mp4
cat /mnt/project-files/E2A_LEARN/E2AL-${N}_*/$CUR/*.mp4.part* > $MASTER     # or the owner's file as is
# 1. source of the current version (template/ without public/) + node_modules
mkdir -p /tmp/p0/src && cd $R && git archive $C $(git ls-tree --name-only $C template/ | grep -v '^template/public$') | tar -x -C /tmp/p0/src
ln -s $R/template/node_modules /tmp/p0/src/template/node_modules
# 2. public dir: the episode's template/public/e2al$N/ (voice/mix referenced by the props) must exist; the render is --muted,
#    so a 1 s silent placeholder at the referenced path is enough (the audio stream is copied from the master)
cp -al $R/template/public /tmp/p0/pub && mkdir -p /tmp/p0/pub/e2al$N   # + placeholder wav at the path in the props
cd /tmp/p0/src/template && npx remotion bundle src/index.ts --public-dir=/tmp/p0/pub --out-dir=/tmp/p0/bundle
# 3. props (already on the branch; regenerate from the version's props to check they match) and ranges
git -C $R show $C:template/learn/episodes/E2AL-$N/e2al$N.props.json > /tmp/p0/base.json
python3 $T/learn/tools/p0_live_dribble.py fix /tmp/p0/base.json /tmp/p0/fixed.json --report /tmp/p0/report.json
cmp <(python3 -c "import json;print(json.dumps(json.load(open('/tmp/p0/fixed.json')),sort_keys=True))") \
    <(python3 -c "import json;print(json.dumps(json.load(open('$T/learn/episodes/E2AL-$N/e2al$N.props.p0v005.json')),sort_keys=True))")
FR=$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 $MASTER | tr -d ,)
RANGES=$(python3 $T/learn/tools/p0_live_dribble.py ranges /tmp/p0/fixed.json /tmp/p0/report.json --frames $FR | tail -1)
# 4. reproducibility: one still of an unchanged frame from base.json vs the master frame (expect PSNR > 35 dB)
# 5. render only the changed GOPs (each chunk under flock /tmp/e2a_render.lock), splice, verify
python3 $T/learn/tools/master_splice.py render $MASTER --ranges $RANGES --props /tmp/p0/fixed.json --work /tmp/p0/work \
   --template /tmp/p0/src/template --bundle /tmp/p0/bundle --chunk 225 --conc 2
python3 $T/learn/tools/master_splice.py splice $MASTER --ranges $RANGES --work /tmp/p0/work --out /tmp/p0/E2AL-${N}_$NEW.mp4
python3 $T/learn/tools/master_splice.py verify $MASTER /tmp/p0/E2AL-${N}_$NEW.mp4 --ranges $RANGES --json /tmp/p0/verify.json  # ok: true
# 6. learn_qa V3 on fixed.json: B-DOUBLE-DRIBBLE 0; loudness unchanged (audio copied); deliver V<NEW> (parts if > 500 MB,
#    ENTREGA_V<NEW>.md with sha256, base, windows, before/after stills); delete /tmp/p0 (bundle ~2.3 GB)
```
Done this way for 056 V6, 060 V6, 050 V5, 059 V5 (see their ENTREGA files).
