"""V007 (same as V006) STT QC of the delivered master: decode its AAC track, transcribe each narrator phrase (Parakeet TDT 0.6B v2 + Whisper
small), the last 10 s and the whole program; WER against the approved script. Writes qc/stt_master.json."""
import sys, json, subprocess, numpy as np
sys.path.insert(0, '/tmp/ose7/v7'); import audit_lib as A
f = sys.argv[1]
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
y = np.frombuffer(raw, np.float32).copy(); st = json.load(open('/tmp/ose7/voice/voice_edl7.json'))['starts']
ks = sorted(st, key=st.get); R = {}
for i, k in enumerate(ks):
    a = st[k] - 0.12; b = (st[ks[i + 1]] - 0.03) if i + 1 < len(ks) else 32.4
    seg = y[int(a * 16000):int(b * 16000)]; ref = A.SCRIPT[k[1:]]
    p, w = A.stt(A.pk, seg), A.stt(A.wh, seg)
    R[k] = dict(window=[round(a, 2), round(b, 2)], parakeet=p, whisper=w, wer_pk=round(A.wer(ref, p), 3), wer_wh=round(A.wer(ref, w), 3))
    print(f"{k} {a:6.2f}-{b:6.2f} WER pk {R[k]['wer_pk']:.2f} wh {R[k]['wer_wh']:.2f} | PK: {p} | WH: {w}")
R['last10'] = dict(parakeet=A.stt(A.pk, y[25 * 16000:]), whisper=A.stt(A.wh, y[25 * 16000:]))
print('LAST 10 s PK:', R['last10']['parakeet']); print('LAST 10 s WH:', R['last10']['whisper'])
json.dump(R, open(sys.argv[2] if len(sys.argv) > 2 else '/tmp/ose7/qc/stt_master.json', 'w'), indent=1)
