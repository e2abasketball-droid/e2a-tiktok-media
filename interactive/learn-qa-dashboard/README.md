# E2A Learn · QA dashboard (offline, single HTML)

Interactive view of the automatic QC (`template/learn/tools/learn_qa.py` V3) of the 60 E2A Learn masters: filters by
video / category / severity / class / detector / text, counts per video (stacked by class), per-video timeline on the
master timecode, findings table, empty states. Automatic QC is **not owner approval**.

```
cd template && python3 learn/tools/learn_qa_batch.py --props-dir /tmp/learnreg/props_cur --episodes learn/episodes \
    --out ../docs/e2a-learn/qa --full-json /tmp/learn_qa_v3_full.json --registry ../docs/e2a-learn/E2A_LEARN_REGISTRY.json
cd .. && python3 -I interactive/learn-qa-dashboard/build.py                    # -> dist/e2a-learn-qa-dashboard.html (warn+ rows)
python3 -I interactive/learn-qa-dashboard/build.py --full /tmp/learn_qa_v3_full.json --out <private folder>/full.html  # + info rows
python3 -m unittest interactive/learn-qa-dashboard/test_build.py
NODE_PATH=$(npm root -g) node interactive/learn-qa-dashboard/smoke_test.js [html] [screenshot_dir]   # desktop + mobile, 0 console errors
```
The public dist embeds only `docs/e2a-learn/qa/_ALL_FINDINGS.json` (no frames, no audio, no personal data).
