"""Lip-sync check: mouth opening (MediaPipe face landmarks, inner lips 13/14 normalised by face height) per video frame vs the
voice RMS envelope; reports the audio lag (ms) that maximises the correlation. Positive lag = audio later than the lips."""
import sys, subprocess, numpy as np, cv2, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
def mouth_series(video, t0, t1, fps):
    lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(
        model_asset_path='/tmp/ose2/models/face_landmarker.task'), running_mode=vision.RunningMode.IMAGE, num_faces=1))
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0}', '-t', f'{t1 - t0}', '-i', video, '-vf', f'fps={fps},scale=540:960',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 960, 540, 3); out = []
    for f in fr:
        r = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(f)))
        if not r.face_landmarks: out.append(np.nan); continue
        L = r.face_landmarks[0]; out.append(abs(L[14].y - L[13].y) / max(abs(L[152].y - L[10].y), 1e-3))
    return np.array(out)
def env(wav, t0, t1, fps):
    a = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0}', '-t', f'{t1 - t0}', '-i', wav, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                       capture_output=True).stdout
    x = np.frombuffer(a, np.float32); hop = 16000 / fps / 4
    e = np.array([np.sqrt(np.mean(x[int(i * hop):int(i * hop + 400)] ** 2) + 1e-9) for i in range(int(len(x) / hop) - 4)])
    return 20 * np.log10(e)
def lag(video, wav, t0, t1, fps=59.94):
    m = mouth_series(video, t0, t1, fps); e = env(wav, t0, t1, fps)            # e at 4x the video rate
    mi = np.interp(np.arange(len(m) * 4) / 4, np.arange(len(m))[~np.isnan(m)], m[~np.isnan(m)])
    n = min(len(mi), len(e)); mi, e = mi[:n], np.clip(e[:n], -45, 0)
    best = None
    for k in range(-48, 49):                                                    # +-200 ms at 4x60 fps
        a, b = (mi[:n - k], e[k:]) if k >= 0 else (mi[-k:], e[:n + k])
        c = np.corrcoef(a, b)[0, 1]
        if best is None or c > best[1]: best = (k, c)
    return best[0] / (fps * 4) * 1000, best[1], np.isnan(m).mean()
if __name__ == '__main__':
    v, w, t0, t1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
    ms, c, miss = lag(v, w, t0, t1); print(f'{v.split("/")[-1]}: audio lag {ms:+.0f} ms (corr {c:.2f}, face missing {miss:.0%})')
