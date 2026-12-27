import sys, subprocess, numpy as np, cv2
sys.path.insert(0, '/tmp/ose8/edit'); import e2afx as fx
from PIL import Image, ImageDraw
sid, tag = sys.argv[1], sys.argv[2]; q = np.array([float(v) for v in sys.argv[3].split(',')], np.float32).reshape(4, 2)
Hs = np.load(f'/tmp/ose8/pic/A/{sid}_H_{tag}.npy'); N = len(Hs); idx = [0, N // 4, N // 2, 3 * N // 4, N - 1]
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'/tmp/ose8/pic/A/{sid}.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 1920, 1080, 3); tiles = []
for i in idx:
    im = Image.fromarray(fr[i]); d = ImageDraw.Draw(im); p = fx.proj(q, Hs[i])
    d.polygon([tuple(x) for x in p], outline=(255, 0, 255), width=6)
    for u in np.linspace(0, 1, 5):
        a = q[0] + (q[1] - q[0]) * u; b = q[3] + (q[2] - q[3]) * u; pa, pb = fx.proj([a, b], Hs[i]); d.line([tuple(pa), tuple(pb)], fill=(0, 255, 255), width=3)
    tiles.append(im.resize((270, 480)))
c = Image.new('RGB', (270 * len(tiles), 480)); [c.paste(t, (k * 270, 0)) for k, t in enumerate(tiles)]; c.save(f'/tmp/ose8/prev/trk_{sid}_{tag}.jpg', quality=85)
