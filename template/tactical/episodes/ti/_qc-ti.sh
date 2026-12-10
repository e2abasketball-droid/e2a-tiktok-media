#!/bin/bash
# Triple Impact technical QC for one rendered master (run from template/): _qc-ti.sh a|b|c MASTER.mp4 OUTDIR
set -e
v=$1; f=$2; o=$3; mkdir -p $o
python3 tactical/episodes/_gen-ti-$v.py --out $o/props.json --req-out $o/req.json > $o/meta.json
python3 - "$o" <<'PY'
import json,sys; o=sys.argv[1]; m=json.load(open(o+'/meta.json')); c=m['cuts']; ks=list(c); d=m['duration']
shots=[[k,c[k],(c[ks[i+1]] if i+1<len(ks) else d)] for i,k in enumerate(ks)]
fro=[[a,b] for k,a,b in shots if all(s==0 for s in m['speeds'].get(k,[1]))]
json.dump({'fps':30,'frozen':fro,'shots':shots,'cuts':[c[k] for k in ks[1:]],'exclude':[]},open(o+'/spans.json','w'))
PY
echo "== tech"; ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames,codec_name,pix_fmt -of csv=p=0 $f
ffprobe -v error -show_entries format=duration -of csv=p=0 $f
echo "== loudness"; ffmpeg -nostats -i $f -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|LRA:|Peak:" | tail -3
echo "== black frames"; ffmpeg -nostats -i $f -vf blackdetect=d=0.05:pix_th=0.06 -an -f null - 2>&1 | grep -c black_start || true
echo "== framing"; python3 -c "
import sys,json; sys.path.insert(0,'scripts'); from tactical_framing import check
r=check('$o/props.json','$o/req.json'); json.dump(r,open('$o/framing.json','w'),indent=1)
" | grep -v "^OK " || true
echo "== flicker"; python3 scripts/qc-floor-flicker.py --spans $o/spans.json --out $o/flicker.json $v=$f | tail -6
