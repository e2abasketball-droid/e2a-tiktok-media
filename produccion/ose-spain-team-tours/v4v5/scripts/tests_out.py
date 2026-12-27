"""Test clips for the SPAIN / TEAM TOURS moment (reel 12.9-18.6 s, same voice and mix) + comparison sheets."""
import sys, subprocess, numpy as np, cv2
sys.path.insert(0, '/tmp/ose2/v3'); import v3fx as V
D = '/tmp/ose4/tests'; F0, F1 = 387, 558
def window(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'select=between(n\\,{F0}\\,{F1 - 1})', '-vsync', '0',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return list(np.frombuffer(raw, np.uint8).reshape(-1, 1920, 1080, 3).copy())
def label(frs, txt):
    out = []
    for f in frs:
        f = f.copy(); cv2.rectangle(f, (24, 24), (24 + 22 * len(txt) + 20, 76), (0, 0, 0), -1)
        cv2.putText(f, txt, (34, 62), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2, cv2.LINE_AA); out.append(f)
    return out
def enc(frs, mix, out):
    tmp = out + '.v.mp4'; V.save(frs, tmp)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-ss', f'{F0 / 30:.4f}', '-t', f'{(F1 - F0) / 30:.4f}', '-i', mix, '-map', '0:v', '-map', '1:a',
                    '-vf', 'scale=in_range=full:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-crf', '18',
                    '-preset', 'medium', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000',
                    '-af', 'afade=t=in:d=0.08,afade=t=out:st=5.6:d=0.1', '-movflags', '+faststart', out], check=True)
    subprocess.run(['rm', tmp])
A = window('/tmp/ose4/out/v4_final_pic.mp4'); B = window('/tmp/ose4/out/v5_final_pic.mp4')
C = [f.copy() for f in B]; tc = V.load(f'{D}/C/fx_testC.mp4'); assert len(tc) == 41
for i, f in enumerate(tc): C[479 - F0 + i] = f
enc(label(A, 'TEST A  2D title (V004)'), '/tmp/ose4/mix/v4/mix_master.wav', f'{D}/TEST_A_SPAIN_title_2D_V004.mp4')
enc(label(B, 'TEST B  behind Marcos (V005)'), '/tmp/ose4/mix/v5/mix_master.wav', f'{D}/TEST_B_SPAIN_behind_Marcos_V005.mp4')
enc(label(C, 'TEST C  painted on the court'), '/tmp/ose4/mix/v5/mix_master.wav', f'{D}/TEST_C_SPAIN_painted_on_court.mp4')
# sheet: rows A/B/C, columns at reel frames
cols = [465, 482, 492, 500, 508, 516]
rows = [np.hstack([cv2.resize(S[c - F0], (270, 480)) for c in cols]) for S in (A, B, C)]
sh = np.vstack(rows)
for r, t in enumerate(['A  2D title', 'B  behind Marcos', 'C  on the court']):
    cv2.putText(sh, t, (8, r * 480 + 470), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2, cv2.LINE_AA)
cv2.imwrite(f'{D}/TESTS_SPAIN_ABC.jpg', cv2.cvtColor(sh, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
