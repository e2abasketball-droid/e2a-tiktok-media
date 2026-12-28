#!/bin/bash
# Trial Reel = the SAME master (same take, same edit) through scripts/trial-variant.sh (3 % zoom, grade, voice EQ).
set -euo pipefail
cd "$(dirname "$0")/../../.."
B=tactical/episodes/hornsdr/build
bash scripts/trial-variant.sh $B/e2a-horns-defensive-reads-v1-social.mp4 $B/e2a-horns-defensive-reads-v1-trial.mp4
