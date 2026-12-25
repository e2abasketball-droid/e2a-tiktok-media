# E2AL-060 gev2 remake (25 Dec 2026)

Source = V6 (latest: V4 lesson + V5 music-dropout fill + V6 live-dribble fix). Props = /mnt/project-files/.../V6/e2al060.props.V6.json
+ fix.py (F1 corner players off the 3-pt line, +0.35 m to the sideline). Audio = V6 master audio decoded (bit-identical to V5), never regenerated.

    python3 fix.py e2al060.props.V6.json props.json
    python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-060-gev2/props.json --out /tmp/e060 --mix mix.wav --jobs 4
    /tmp/e060/run.sh

Bridge fix in this branch: shot.screen 'screen' contact marks (9) now drawn by learnOv3 (3f500601).
Bake: 32 plays, final ball errors 0, overlapping-body frames 1-6 in dig/g2/illegal/overreact/stay/trans (brief, checked on sheet).
Sheet (1 frame/s, 454 frames) reviewed: titles, chapters, pins, FREEZE/SLOW tags, summary and outro card all drawn.
Known/not changed: drives in prerev/rot/stay keep off-ball attackers still (contained drives, plays approved in V4); outro audio = V6.
