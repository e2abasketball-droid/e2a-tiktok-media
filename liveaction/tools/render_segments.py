"""Render each EDL segment from the ORIGINAL source: accurate trim, upright, 1080x1920, per-clip exposure/WB normalisation,
restrained E2A look, speed ramps (setpts per piece, 60 fps sources give real slow motion), 30 fps CFR. Originals are only read."""
import json,subprocess,sys,os
SRC='/home/user/ib-src'; edl=json.load(open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
only=set(sys.argv[3:])
def stats(f,a,b):
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-to',str(b),'-i',f,'-vf','scale=270:480,signalstats,metadata=print:file=-','-f','null','-'],capture_output=True,text=True).stdout
    Y=[float(l.split('=')[1]) for l in r.splitlines() if 'YAVG' in l]; U=[float(l.split('=')[1]) for l in r.splitlines() if 'UAVG' in l]; V=[float(l.split('=')[1]) for l in r.splitlines() if 'VAVG' in l]
    return sum(Y)/len(Y),sum(U)/len(U),sum(V)/len(V)
LOOK=("curves=master='0/0.02 0.25/0.225 0.5/0.5 0.75/0.785 1/0.975',"
      "eq=saturation=1.06:contrast=1.03,"
      "colorbalance=rs=-0.01:bs=0.025:rh=0.02:bh=-0.015,"
      "vignette=angle=0.32")
report=[]
for s in edl['segments']:
    if only and s['id'] not in only: continue
    f=f"{SRC}/{s['src']}"; a0=min(p[0] for p in s['pieces']); b0=max(p[1] for p in s['pieces'])
    Y,U,V=stats(f,a0,b0)
    tY=118 if s['src'].startswith('PRES') else 122
    off=max(-0.08,min(0.08,(tY-Y)/255*0.9))
    du=(U-126)/128*0.35; dv=(V-131)/128*0.35
    corr=f"eq=brightness={off:.3f},colorbalance=rm={-dv:.3f}:bm={-du:.3f}"
    parts=[]
    for i,(a,b,sp) in enumerate(s['pieces']):
        pf=f"{out}/{s['id']}_p{i}.mp4"
        vf=f"scale=1080:1920:flags=lanczos,setsar=1,{corr},{LOOK},setpts=(PTS-STARTPTS)/{sp},fps=30"
        subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{a:.3f}','-t',f'{b-a:.3f}','-i',f,'-vf',vf,'-an','-c:v','libx264','-preset','medium','-crf','13','-pix_fmt','yuv420p',pf],check=True)
        parts.append(pf)
    lst=f"{out}/{s['id']}.txt"; open(lst,'w').write(''.join(f"file '{p}'\n" for p in parts))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',lst,'-c','copy',f"{out}/{s['id']}.mp4"],check=True)
    for p in parts: os.remove(p)
    os.remove(lst)
    n=int(subprocess.run(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=nb_read_frames','-of','csv=p=0',f"{out}/{s['id']}.mp4"],capture_output=True,text=True).stdout.strip())
    report.append((s['id'],s['src'],round(Y),round(U),round(V),f'{off:+.3f}',n))
    print(*report[-1],flush=True)
json.dump(report,open(f'{out}/grade_report.json','w'))
