# Chuck Daly head cutout from the owner's photo (blue studio background): colour key + jaw ellipse, no body/neck
import numpy as np, cv2
from PIL import Image
im = np.asarray(Image.open('/tmp/bdl/v4/in/daly.jpg').convert('RGB')).astype(np.float32)
H, W = im.shape[:2]; r, g, b = im[..., 0], im[..., 1], im[..., 2]
blue = (b - np.maximum(r, g))                       # background ~ +40..+70, hair/skin < 0
fg = np.clip((22 - blue) / 18, 0, 1)                # soft key
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
# lower boundary = hand-traced jaw line (original photo coords), whole hair/ears kept above it
JAW = np.array([(150, 240), (196, 252), (205, 280), (218, 305), (235, 325), (258, 341), (285, 349), (312, 342),
                (334, 327), (352, 306), (366, 281), (378, 252), (430, 240), (430, 0), (150, 0)], np.int32)
poly = np.zeros((H, W), np.uint8); cv2.fillPoly(poly, [JAW], 1)
keep = cv2.GaussianBlur(poly.astype(np.float32), (0, 0), 1.1)
white = (np.min(im, -1) > 150) & ((np.max(im, -1) - np.min(im, -1)) < 45)
keep[white] = 0
keep[(xx < 150) | (xx > 420) | (yy < 60)] = 0
m = fg * keep
m = cv2.morphologyEx((m > 0.5).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(np.float32) * m
n, lab, st, _ = cv2.connectedComponentsWithStats((m > 0.5).astype(np.uint8))
big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); m = m * (cv2.dilate((lab == big).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)
m = cv2.GaussianBlur(m, (0, 0), 0.7)
# despill: remove blue cast at the hair edge
edge = (m > 0.02) & (m < 0.98)
out = im.copy(); out[..., 2] = np.where(edge, np.minimum(b, np.maximum(r, g) * 1.02), b)
rgba = np.dstack([out, m * 255]).clip(0, 255).astype(np.uint8)
ys, xs = np.where(m > 0.02)
crop = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
Image.fromarray(crop).save('/tmp/bdl/v4/in/daly_head.png'); print(crop.shape)
