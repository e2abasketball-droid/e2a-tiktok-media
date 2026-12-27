#!/bin/bash
# Assemble the V008 picture = the V007 shot list (pic7.sh order and files) with ONLY s6a taken from /tmp/ose8/pic/s6a.mp4.
# Privacy: s6b still comes from the blurred whiteboard file (asserted).
set -e
mkdir -p /tmp/ose8/pic8 && cd /tmp/ose8/pic8
sed "s#^file '.*/s6a.mp4'#file '/tmp/ose8/pic/s6a.mp4'#" /tmp/ose7/pic7/list.txt > list.txt
grep -q "/tmp/ose8/pic/s6a.mp4" list.txt; grep "s6b" list.txt | grep -q -E "fx_s6b|board_s6b"
diff <(grep -v s6a /tmp/ose7/pic7/list.txt) <(grep -v s6a list.txt) && echo "only s6a differs from the V007 list"
ffmpeg -v error -y -f concat -safe 0 -i list.txt -vf "setparams=range=tv:color_primaries=smpte170m:color_trc=smpte170m:colorspace=smpte170m" \
  -c:v libx264 -crf 12 -preset medium -pix_fmt yuv420p -color_range tv -colorspace smpte170m -color_primaries smpte170m -color_trc smpte170m pic_V8.mp4
mkdir -p /tmp/ose2/rm/public/v8 && ln -f pic_V8.mp4 /tmp/ose2/rm/public/v8/pic_V8.mp4
ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 pic_V8.mp4
