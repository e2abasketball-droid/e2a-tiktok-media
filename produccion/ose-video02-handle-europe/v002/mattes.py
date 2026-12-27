"""Person (+ball) mattes for depth typography: YOLO11x-seg on the graded shot, refined with a guided filter. usage: mattes.py V sid..."""
import sys, subprocess, numpy as np, cv2
from ultralytics import YOLO
V = sys.argv[1]; m = YOLO('/tmp/yolo/yolo11x-seg.pt')
def guided(I, p, r=6, eps=1e-3):
    mean = lambda x: cv2.boxFilter(x, -1, (2*r+1, 2*r+1))
    mI, mp = mean(I), mean(p); a = (mean(I*p) - mI*mp) / (mean(I*I) - mI*mI + eps); b = mp - a*mI
    return np.clip(mean(a)*I + mean(b), 0, 1)
for sid in sys.argv[2:]:
    raw = subprocess.run(['ffmpeg','-v','error','-i',f'/tmp/ose7/pic/{V}/{sid}.mp4','-vf','scale=540:960:in_range=tv:out_range=full','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 960, 540, 3); out = []
    for f in fr:
        r = m.predict(f[..., ::-1], imgsz=960, conf=0.25, classes=[0, 32], retina_masks=True, verbose=False)[0]
        mk = np.zeros((960, 540), np.float32)
        if r.masks is not None:
            for mm in r.masks.data.cpu().numpy(): mk = np.maximum(mk, cv2.resize(mm.astype(np.float32), (540, 960)))
        g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
        mk = guided(g, cv2.GaussianBlur(cv2.dilate(mk, np.ones((3,3))), (5,5), 0))
        out.append((mk * 255).astype(np.uint8))
    np.savez_compressed(f'/tmp/ose7/pic/{V}/{sid}_matte.npz', m=np.stack(out)); print(sid, len(out), flush=True)
