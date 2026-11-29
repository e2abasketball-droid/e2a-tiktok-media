import json,subprocess,sys,glob,os,csv
src=sys.argv[1]; out=sys.argv[2]
rows=[]
for f in sorted(glob.glob(src+'/*.MOV')):
    d=json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',f],capture_output=True,text=True).stdout)
    v=[s for s in d['streams'] if s['codec_type']=='video'][0]
    a=[s for s in d['streams'] if s['codec_type']=='audio']
    rot=None
    for sd in v.get('side_data_list',[]):
        if 'rotation' in sd: rot=sd['rotation']
    tags=d['format'].get('tags',{})
    rows.append(dict(file=os.path.basename(f),duration=round(float(d['format']['duration']),3),width=v['width'],height=v['height'],
      fps=v.get('avg_frame_rate'),codec=v['codec_name'],transfer=v.get('color_transfer'),primaries=v.get('color_primaries'),pix_fmt=v.get('pix_fmt'),
      rotation=rot,audio=(a[0]['codec_name']+'/'+str(a[0].get('channels'))) if a else 'none',
      created=tags.get('com.apple.quicktime.creationdate',tags.get('creation_time')),model=tags.get('com.apple.quicktime.model'),
      size_mb=round(int(d['format']['size'])/1e6,1)))
with open(out,'w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
for r in rows: print(*r.values(),sep=' | ')
print('TOTAL',len(rows),round(sum(r['duration'] for r in rows),2))
