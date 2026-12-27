"""Render graded 1080x1920/30p shots and concat into pic_<V>.mp4. Usage: build.py A|B [stills]"""
import sys, os, subprocess, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tl
V = sys.argv[1] if __name__ == "__main__" else "B"; STILLS = len(sys.argv) > 2 and __name__ == "__main__"
OUT = f'/tmp/ose6/pic/{V}'; os.makedirs(OUT, exist_ok=True)
FPS = tl.FPS
# global look: deep blacks, natural whites, warm parquet, gentle S-curve, no oversaturation
LOOK = ("curves=master='0/0 0.06/0.035 0.25/0.225 0.5/0.5 0.78/0.81 1/0.98',"
        "colorbalance=rs=-0.01:bs=0.015:rm=0.005:bm=-0.005:rh=0.01:bh=-0.01,"
        "eq=saturation=0.94,vignette=angle=PI/7:mode=forward")
ADJ = json.load(open('/tmp/ose6/edit/exposure.json')) if os.path.exists('/tmp/ose6/edit/exposure.json') else {}
def vf(s):
    sid, a, b, src, si, sp, z, c, note = s
    f = [f'setpts=PTS/{sp}' if sp != 1 else None, f'fps={FPS}',
         'scale=1080:1920:in_range=full:out_range=tv:flags=lanczos', 'format=yuv444p']
    g = ADJ.get(src, 1.0)
    if abs(g - 1) > 0.01: f.append(f'eq=gamma={g:.3f}')
    f.append(LOOK)
    if z != 1.0:
        cx, cy = c; W, H = round(1080*z/2)*2, round(1920*z/2)*2
        x = int(min(max(cx*z-540, 0), W-1080)); y = int(min(max(cy*z-960, 0), H-1920))
        f.append(f'scale={W}:{H}:flags=lanczos,crop=1080:1920:{x}:{y}')
    if sid in ('a20', 'b18'): f.append('eq=brightness=-0.10:contrast=0.85,gblur=sigma=6')
    f.append('format=yuv420p')
    return ','.join(x for x in f if x)
parts = []
for s in (tl.VERS[V] if __name__ == '__main__' else []):
    sid, a, b, src, si, sp, z, c, note = s
    n = round(b*FPS) - round(a*FPS)
    if STILLS:
        mid = si + (b-a)*sp/2
        subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{mid:.3f}','-i',tl.path(src),'-vf',vf(s).replace(f'setpts=PTS/{sp},',''),
                        '-frames:v','1',f'{OUT}/still_{sid}.jpg'],check=True); continue
    out = f'{OUT}/{sid}.mp4'; parts.append(out)
    if os.path.exists(out) and os.environ.get('FORCE') != '1': continue
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{si:.4f}','-t',f'{(b-a)*sp+0.5:.3f}','-i',tl.path(src),'-vf',vf(s),
                    '-frames:v',str(n),'-an','-c:v','libx264','-crf','14','-preset','medium','-r',str(FPS),
                    '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],check=True)
    print(sid, n, flush=True)
if not STILLS and __name__ == '__main__':
    open(f'{OUT}/list.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{OUT}/list.txt','-c','copy',f'/tmp/ose6/pic/pic_{V}.mp4'],check=True)
    print('pic done')
