#!/usr/bin/env bash
# MDS Demo C + D — recreate the LOCAL media copies (never committed: see template/public/mds/demos/.gitignore).
# Sources are read-only owner deliverables on the project mount; nothing there is modified.
#   C: E2A Weekly EP001 V004 stems (voice = existing Nathaniel take, music = E2A engine music) -> one re-edited mix
#   D: E2A x OSE V004 master MP4 (picture + its existing mix) -> plain copy
# Usage: tools/mds/demo_cd_media.sh
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
WK=/mnt/project-files/E2A_WEEKLY/EP001/V004/stems
OSE=/mnt/project-files/E2A_X_OSE_SPAIN_TEAM_TOURS/V004/E2A_X_OSE_Spain_Team_Tours_V004_Premium_Documentary.mp4
SFX=$ROOT/template/public/sfx/e2a
C=$ROOT/template/public/mds/demos/C; D=$ROOT/template/public/mds/demos/D
mkdir -p "$C" "$D"

# ---- D: picture source (OffthreadVideo) + its own audio, unchanged
cp -f "$OSE" "$D/ose_v004.mp4"

# ---- C: voice 0-26.30 s (cut in the measured silence after "Milwaukee.", 26.27-26.50 s), 40 ms fade
#         music 0-27.50 s with a 1.1 s fade out; the stems are the V004 voice-first mix stems (already automated).
#         SFX (E2A library only, 5 events tied to visible moves, ~ -26 dB): layer-slides 7.02 / 8.80 / 16.20,
#         ranking swap 21.36, "31" lands 24.52. No ball-bounce sounds.
VO=26.30; END=27.50
ffmpeg -v error -y \
  -i "$WK/voice.flac" -i "$WK/music.flac" \
  -i "$SFX/03_quick_whooshes/whoosh_quick_air.flac" -i "$SFX/03_quick_whooshes/whoosh_quick_a.flac" \
  -i "$SFX/03_quick_whooshes/whoosh_quick_b.flac" -i "$SFX/02_clicks/click_tag_on.flac" -i "$SFX/01_impacts/impact_soft_screen.flac" \
  -filter_complex "\
[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:$VO,afade=t=out:st=$(echo "$VO-0.04"|bc):d=0.04,apad=whole_dur=$END[v];\
[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:$END,afade=t=out:st=26.40:d=1.10[m];\
[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=-26dB,adelay=6900|6900[s1];\
[3:a]aresample=48000,aformat=channel_layouts=stereo,volume=-26dB,adelay=8680|8680[s2];\
[4:a]aresample=48000,aformat=channel_layouts=stereo,volume=-26dB,adelay=16080|16080[s3];\
[5:a]aresample=48000,aformat=channel_layouts=stereo,volume=-24dB,adelay=21360|21360[s4];\
[6:a]aresample=48000,aformat=channel_layouts=stereo,volume=-27dB,adelay=24520|24520[s5];\
[s1][s2][s3][s4][s5]amix=inputs=5:normalize=0:duration=longest,atrim=0:$END[sfx];\
[v][m][sfx]amix=inputs=3:normalize=0:duration=first,atrim=0:$END[mix]" \
  -map "[mix]" -c:a pcm_f32le "$C/mix_raw.wav"
# fixed gain to -14 LUFS (measured), then a 4x oversampled true-peak limiter; no compression
I=$(ffmpeg -hide_banner -nostats -i "$C/mix_raw.wav" -af ebur128=peak=true -f null - 2>&1 | awk '/I:/{v=$2} END{print v}')
G=$(python3 -c "print(round(-14.0-($I),2))")
ffmpeg -v error -y -i "$C/mix_raw.wav" -af "volume=${G}dB,aresample=192000,alimiter=limit=0.84:attack=1:release=60:level=disabled,aresample=48000" -c:a pcm_s16le "$C/weekly_c_mix.wav"
rm -f "$C/mix_raw.wav"
echo "C mix: input I=$I LUFS, gain ${G} dB -> $C/weekly_c_mix.wav"
ffmpeg -hide_banner -nostats -i "$C/weekly_c_mix.wav" -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
