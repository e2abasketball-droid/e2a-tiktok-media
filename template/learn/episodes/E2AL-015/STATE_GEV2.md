# E2AL-015 · Graphics Engine V2.1 remake · state

Owner ask 23 Dec 2026 23:38Z: remake E2A Learn 1-30 with the new graphics (Opus 5.6, latest version). This file = 015.
Rules: same lesson, same voice take (9 Dec take + 20 Dec patch, NEVER regenerate), same plays/corrections (V3), new picture.
Do not publish. Do not replace the current master: new master on branch claude/project-thread-tdwqr8 of e2a-learn-masters + PR.

## Source (V3)
- Media branch claude/project-thread-co3t5b (d10bc0c7, 9980509a) = base of this branch (claude/project-thread-tdwqr8).
- props: learn/episodes/E2AL-015/e2al015.props.json (19 plays, 58 shots, 110 learn graphics), meta: e2al015.meta.json (431.205 s).
- Chapters (s): intro 0 · ch2 25.42 · V-cut 62.56 · backdoor 92.56 · L-cut 121.52 · 45° 144.99 · baseline 171.38 ·
  relocate 197.64 · penetration 224.06 · combining 270.47 · mistakes 338.04 · takeaways 404.79 · outro card 424.30.

## Audio (done, 23 Dec 23:5xZ)
- `bash learn/episodes/E2AL-015/_audio.sh` (2.5 min, 0 credits) rebuilds public/e2al015/mix.final.wav (not committed, 48 kHz 24-bit).
- Check vs V3 master audio: corr 0.99997, residual -42.8 dB, -14.3 LUFS, peak -2.3 dBFS. Same take, no new voice.

## Bridge
- Shared bridge from the Learn 001 thread: media branch claude/project-thread-76rupw (base ea4muq 15b62b8c),
  `python3 tools/gev2/learn/bridge.py <props.json> --mix <mix.wav> --out <dir>`; doc /mnt/project-files/E2A_LEARN/BRIDGE_GEV2.md.
- Status 24 Dec 00:15Z: this branch was REBUILT on 76rupw dd456010 + 015 files from co3t5b (episode folder, 19 e2al15 plays,
  public/e2al015). Bridge run: 58/58 shots, all ov3 types mapped, 6 `pin` screen items not drawn yet (001 adds them).
  Bodies: 19/19 plays computed; judge ball errors 0-3 per play (TRAVEL of a standing holder = fixed by 002 in M2).
  Test span 171-198 s: 2.9 s/frame (incl. lock), layout identical to V3.
- Repro: `python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-015/e2al015.props.json --out /tmp/e015full --mix <mix.final.wav>`
  then `/tmp/e015full/run.sh --step 30` (sheet) / no step (film, ~10 h at 2.9 s/frame, resumable).

## Next
1. Merge bridge commit + this episode -> draft render of key shots -> compare with V3.
2. Full render in background (resumable), QC (−14 LUFS, white subtitles, no bounce, flash, one screen one focus).
3. Push master to e2a-learn-masters branch claude/project-thread-tdwqr8 (e2al-015/), PR, do not merge.

## 24 Dec 01:15Z
- Merged bridge 76rupw b96a1322 (pins, shot.again, PIVOT LOCK): ball errors 0 on 11/19 plays (rest 1-3).
- Whole-video sheet (--step 30, 432 pictures) rendered OK: all 12 chapters, pins, mistakes, takeaways, outro card.
  Sheets: /mnt/project-files/E2A_LEARN/E2AL-015_OFF_BALL_MOVEMENT/GEV21/. 1.65-2.9 s/frame -> full film 6-10 h.
- Full render waits for engine V3 freeze (~05:00Z, coordinator) so nothing is rendered twice.

## 24 Dec 10:00Z · DELIVERED (unpublished)
- Merged bridge final cadee60c (engine V3 frozen 00:30Z), re-baked 19 plays, full film 01:00-09:45Z (resumable run.sh, 4 relaunches).
- Master 431.2 s, 12,936 fr, 454,658,714 B, sha256 586e6d051a81a80fc24d6ecd067cbc38caa0d939444042a7f101f9198a6b3ad0,
  -14.4 LUFS, peak -1.8 dBFS, flash PASS, joins OK, no black/freeze.
- e2a-learn-masters branch claude/project-thread-tdwqr8, e2al-015/E2AL-015_The_Art_of_Off-Ball_Movement_V4_GEV3.mp4 (+ SRT),
  PR #22 into claude/project-thread-gjv0re; fresh-download sha verified. V3 kept (owner decides removal at merge).
