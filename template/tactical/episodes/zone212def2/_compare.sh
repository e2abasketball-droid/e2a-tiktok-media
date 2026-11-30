#!/bin/bash
# V1 vs V2 comparison: the SAME camera on both possessions (compare-v1 / compare-v2, 1080x960 each), stacked
# vertically into e2a-defend-212-v1-v2-comparison.mp4 (1080x1920), V1 on top, labels burnt in.
cd "$(dirname "$0")/diag"
F=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
ffmpeg -loglevel error -y -i compare-v1.mp4 -i compare-v2.mp4 -filter_complex \
 "[0:v]drawtext=fontfile=$F:text='V1':fontcolor=0xC9A24D:fontsize=54:x=40:y=40[a];[1:v]drawtext=fontfile=$F:text='V2  E2A_ATHLETIC_LOCOMOTION':fontcolor=0xC9A24D:fontsize=54:x=40:y=40[b];[a][b]vstack=2" \
 -c:v libx264 -crf 21 -pix_fmt yuv420p -an e2a-defend-212-v1-v2-comparison.mp4
