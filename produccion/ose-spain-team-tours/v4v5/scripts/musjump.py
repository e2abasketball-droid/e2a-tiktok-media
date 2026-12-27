import numpy as np, json
L = np.load('/tmp/ose4/analysis/music_L.npy'); fps = 100.0
bj = json.load(open('/tmp/ose4/analysis/music_beats.json')); beats = np.array(bj['beats']); P = bj['period']
# beat-synchronous features: mean log-band energy over each beat + onset pattern in 4 sub-beat slots
F = []
for b in beats[:-1]:
    a = int(b*fps); e = int((b+P)*fps)
    seg = L[a:e]
    sub = [L[int((b+k*P/4)*fps):int((b+(k+1)*P/4)*fps)].mean(0) for k in range(4)]
    F.append(np.concatenate(sub))
F = np.array(F); F = (F - F.mean(0))/(F.std(0)+1e-6)
def sim(i, j, n=8):
    A = F[i:i+n].ravel(); B = F[j:j+n].ravel()
    return float(np.corrcoef(A, B)[0, 1])
bi = lambda t: int(np.argmin(np.abs(beats-t)))
print('beat period', P)
# periodicity of section B (beats around 15-36 s)
for lag in (2, 4, 6, 8, 12, 16):
    vals = [sim(i, i+lag, 4) for i in range(bi(15), bi(33))]
    print('lag %2d beats: mean %.3f max %.3f' % (lag, np.mean(vals), np.max(vals)))
# candidate 12-beat forward jumps: out at beat i (play up to beat i), continue from beat i+12. measure similarity of the 8 beats after i vs after i+12 AND the 4 beats before
res = []
for i in range(bi(15), bi(33.5)):
    j = i + 12
    s_after = sim(i, j, 6); s_before = sim(i-4, j-4, 4)
    res.append((s_after + s_before, s_after, s_before, i, beats[i], beats[j]))
res.sort(reverse=True)
for r in res[:12]: print('score %.3f (after %.3f before %.3f) out beat %d t=%.3f -> in t=%.3f' % r)
