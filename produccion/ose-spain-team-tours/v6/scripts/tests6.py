"""V006 SPAIN TEAM TOURS tests: same narration + premix, reel 13.10-17.60 s; only the reveal shot changes (A/B/C/D)."""
import subprocess, os, cv2, numpy as np, sys
sys.path.insert(0, '/tmp/ose6/scripts'); import v6fx as V
P = '/tmp/ose6/pic'; FX = '/tmp/ose6/pic6'; O = '/tmp/ose6/tests/out'; MIX = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ose6/mix/pre/mix_master.wav'
NAMES = {'A': 'A_monumental_detras_de_Marcos', 'B': 'B_arquitectonica_pared_del_pabellon', 'C': 'C_entrenamiento_dentro_de_SPAIN', 'D': 'D_editorial_foto_real'}
for k, nm in NAMES.items():
    lst = f'{O}/list_{k}.txt'
    open(lst, 'w').write('\n'.join(f"file '{p}'" for p in [f'{P}/s4a.mp4', f'{FX}/fx_s4b.mp4', f'{FX}/fx_s4c_{k}.mp4', f'{P}/s5a.mp4']) + '\n')
    out = f'{O}/TEST_{nm}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-ss', '13.10', '-t', '4.50', '-i', MIX,
                    '-t', '4.50', '-map', '0:v', '-map', '1:a', '-vf', 'scale=in_range=full:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709,format=yuv420p',
                    '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                    '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], check=True)
# comparison board: 3 moments per option (anticipation end, SPAIN landed, TEAM TOURS complete)
rows = []
for k in NAMES:
    fr = V.load(f'{FX}/fx_s4c_{k}.mp4'); fb = V.load(f'{FX}/fx_s4b.mp4')
    tiles = [fb[-6], fr[6], fr[22]]
    row = np.hstack([cv2.resize(x, (270, 480)) for x in tiles]); cv2.putText(row, k, (12, 50), cv2.FONT_HERSHEY_DUPLEX, 1.6, (255, 255, 255), 3, cv2.LINE_AA); rows.append(row)
cv2.imwrite(f'{O}/COMPARATIVA_SPAIN_ABCD.jpg', cv2.cvtColor(np.hstack(rows), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
print(os.listdir(O))
