# Contact sheets: one row per clip, N evenly spaced frames, labelled with timestamps.
import subprocess,sys,os,glob,json
from PIL import Image,ImageDraw,ImageFont
prox=sys.argv[1]; out=sys.argv[2]; N=10; W,H=108,192; PER=4
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else ImageFont.load_default()
files=sorted(glob.glob(prox+'/*.mp4'))
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
os.makedirs(out,exist_ok=True)
for gi in range(0,len(files),PER):
    grp=files[gi:gi+PER]; sheet=Image.new('RGB',(W*N,(H+18)*len(grp)),'black'); d=ImageDraw.Draw(sheet)
    for ri,f in enumerate(grp):
        D=dur(f); name=os.path.basename(f)[:-4]
        for k in range(N):
            t=(k+0.5)*D/N
            p=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i',f,'-frames:v','1','-vf',f'scale={W}:{H}','-f','image2pipe','-vcodec','png','-'],capture_output=True).stdout
            from io import BytesIO
            try: im=Image.open(BytesIO(p))
            except Exception: continue
            sheet.paste(im,(k*W,ri*(H+18)+18))
            d.text((k*W+2,ri*(H+18)+18+H-15),f'{t:.1f}',fill='yellow',font=font)
        d.text((2,ri*(H+18)+1),f'{name}  {D:.1f}s',fill='white',font=font)
    sheet.save(f'{out}/sheet_{gi//PER+1:02d}.jpg',quality=85)
    print(f'sheet_{gi//PER+1:02d}', [os.path.basename(x) for x in grp])
