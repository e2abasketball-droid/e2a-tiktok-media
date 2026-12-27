"""Clean parquet plate in court coordinates (temporal median of the tracked, rectified frames with people masked) and a per-frame
occluder mask = pixels that do not look like that parquet (people, shoes, ball) while tolerating player shadows (uniform darkening)."""
import numpy as np, cv2
X0, X1, Y0, Y1, PPM = -3.9, 2.0, 1.7, 5.9, 220            # rectified court window (m) and texture resolution (px per metre)
def S():   # court metres -> texture px
    return np.array([[PPM, 0, -X0 * PPM], [0, PPM, -Y0 * PPM], [0, 0, 1]], float)
TW, TH = int((X1 - X0) * PPM), int((Y1 - Y0) * PPM)
def rectify(img, H, interp=cv2.INTER_LINEAR):
    return cv2.warpPerspective(img, S() @ np.linalg.inv(H), (TW, TH), flags=interp, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
def build(frames, mattes, Hs, idx):
    stack = []; valid = []
    for i in idx:
        stack.append(rectify(frames[i], Hs[i]))
        v = rectify(np.ones(frames[i].shape[:2], np.float32), Hs[i], cv2.INTER_NEAREST) > 0.5
        mt = rectify(cv2.dilate(mattes[i], np.ones((9, 9), np.uint8)), Hs[i]) < 0.05
        valid.append(v & mt)
    st = np.array(stack, np.float32); va = np.array(valid)
    st[~va] = np.nan
    clean = np.nanmedian(st, axis=0)
    hole = np.isnan(clean[..., 0])
    clean = np.nan_to_num(clean); 
    if hole.any():
        clean = cv2.inpaint(clean.astype(np.uint8), hole.astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(np.float32)
    return clean, hole
def occluder(frame, H, clean, roi, blur=1.6):
    x0, y0, x1, y1 = roi
    back = cv2.warpPerspective(clean, np.linalg.inv(S() @ np.linalg.inv(H)), (frame.shape[1], frame.shape[0]), flags=cv2.INTER_LINEAR)[y0:y1, x0:x1]
    f = cv2.GaussianBlur(frame[y0:y1, x0:x1].astype(np.float32), (0, 0), blur) + 6; b = cv2.GaussianBlur(back, (0, 0), blur) + 6
    ch_f = f / f.sum(-1, keepdims=True); ch_b = b / b.sum(-1, keepdims=True)
    dc = np.abs(ch_f - ch_b).sum(-1)                       # chromaticity change (shadows keep it, shirts/skin/shoes do not)
    L = f.mean(-1) / b.mean(-1); bright = b.mean(-1) > 90  # only judge against parquet, not against the real (black) lines
    occ = np.clip((dc - 0.07) / 0.06, 0, 1)
    occ = np.maximum(occ, np.clip((L - 1.25) / 0.2, 0, 1))  # brighter than the parquet: white shirts, socks, shoes
    occ = np.maximum(occ, np.clip((0.32 - L) / 0.12, 0, 1)) # far darker than any shadow: black shorts, shoes, hair
    occ *= bright
    occ = cv2.morphologyEx(occ, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    occ = cv2.GaussianBlur(cv2.dilate(occ, np.ones((5, 5), np.uint8)), (0, 0), 1.0)
    return np.clip(occ, 0, 1), back
