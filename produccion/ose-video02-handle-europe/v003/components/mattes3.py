"""V003 person+ball mattes (YOLO11x-seg, guided-filter refined) + per-frame boxes. usage: mattes3.py sid...
writes /tmp/ose8/pic/A/{sid}_matte.npz: m = people+ball (uint8 540x960), b = ball only, and {sid}_boxes.json"""
import sys, json, subprocess, numpy as np, cv2
from ultralytics import YOLO
import os; m = YOLO(os.environ.get('YMODEL', '/tmp/yolo/yolo11x-seg.pt')); IMGSZ = int(os.environ.get('YSZ', '800'))
def guided(I, p, r=6, eps=1e-3):
    mean = lambda x: cv2.boxFilter(x, -1, (2*r+1, 2*r+1))
    mI, mp = mean(I), mean(p); a = (mean(I*p) - mI*mp) / (mean(I*I) - mI*mI + eps); b = mp - a*mI
    return np.clip(mean(a)*I + mean(b), 0, 1)
for sid in sys.argv[1:]:
    raw = subprocess.run(['ffmpeg','-v','error','-i',f'/tmp/ose8/pic/A/{sid}.mp4','-vf','scale=540:960:in_range=tv:out_range=full','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 960, 540, 3); out, outb, boxes = [], [], []
    for f in fr:
        r = m.predict(f[..., ::-1], imgsz=IMGSZ, conf=0.25, classes=[0, 32], retina_masks=True, verbose=False)[0]
        mk = np.zeros((960, 540), np.float32); mb = np.zeros((960, 540), np.float32); bx = []
        if r.masks is not None:
            for mm, c, cf, xy in zip(r.masks.data.cpu().numpy(), r.boxes.cls.cpu().numpy(), r.boxes.conf.cpu().numpy(), r.boxes.xyxy.cpu().numpy()):
                mm = cv2.resize(mm.astype(np.float32), (540, 960)); mk = np.maximum(mk, mm)
                if int(c) == 32: mb = np.maximum(mb, mm)
                bx.append([int(c), round(float(cf), 3)] + [round(float(v) * 2, 1) for v in xy])
        g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
        mk = guided(g, cv2.GaussianBlur(cv2.dilate(mk, np.ones((3,3))), (5,5), 0))
        out.append((mk * 255).astype(np.uint8)); outb.append((np.clip(mb, 0, 1) * 255).astype(np.uint8)); boxes.append(bx)
    np.savez_compressed(f'/tmp/ose8/pic/A/{sid}_matte.npz', m=np.stack(out), b=np.stack(outb))
    json.dump(boxes, open(f'/tmp/ose8/pic/A/{sid}_boxes.json', 'w')); print(sid, len(out), flush=True)
