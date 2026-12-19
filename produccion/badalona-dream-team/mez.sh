cd /tmp/bdl/src
one(){ f=$1; b=${f%.MOV}
 [ -s /tmp/bdl/mez/$b.mp4 ] || ffmpeg -v error -y -i $f -map 0:v:0 -vf "zscale=w=1080:h=1920:f=spline36,zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30" -c:v libx264 -preset medium -crf 14 -colorspace bt709 -color_primaries bt709 -color_trc bt709 /tmp/bdl/mez/$b.mp4
 ffmpeg -v error -y -i $f -map 0:a:0 -ac 1 -ar 48000 -c:a pcm_s24le /tmp/bdl/wav/$b.wav
 echo "$(date +%T) $b"; }
export -f one
ls IMG_*.MOV | xargs -P 2 -I{} bash -c 'one {}'
echo DONE
