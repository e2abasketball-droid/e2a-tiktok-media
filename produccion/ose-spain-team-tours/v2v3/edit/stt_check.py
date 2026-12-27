"""Real STT (Whisper small.en, local) of a rendered master: each take window + the last 10 s. Prints transcript vs script."""
import sys, glob, json, subprocess, numpy as np, sherpa_onnx, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tl2
d = '/tmp/ose/asr/sherpa-onnx-whisper-small.en/'
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=sorted(glob.glob(d + '*encoder*.onnx'))[0], decoder=sorted(glob.glob(d + '*decoder*.onnx'))[0],
                                                 tokens=glob.glob(d + '*tokens.txt')[0], language='en', task='transcribe', num_threads=4)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.float32)
def stt(a, b):
    y = x[int(a * 16000):int(b * 16000)].copy(); y = y / (np.abs(y).max() + 1e-9) * 0.5
    s = rec.create_stream(); s.accept_waveform(16000, y); rec.decode_stream(s); return s.result.text.strip()
SCRIPT = {'A01': "What if your team's next basketball experience was thousands of kilometers away from home?",
 'A02': 'The best way for a team to grow is to leave home, face new opponents, and experience a new basketball culture.',
 'A03': "That's the reason why we created the E2A Spain Team Tours.", 'A04': 'Training camps, games against the Spanish teams, and an international competition.',
 'A05': 'Every team is different, so we design each program around your players.', 'A06': "Because the best basketball experiences aren't just about becoming better players.",
 'A07': "They're about becoming a better team.", 'A08': 'Bring your team to Spain.'}
DUR = {'A01': 5.03, 'A02': 5.80, 'A03': 4.48, 'A04': 4.14, 'A05': 3.52, 'A06': 3.90, 'A07': 2.11, 'A08': 1.39}
out = {}
for k, f in tl2.VOICE.items():
    a = f / tl2.FPS; out[k] = stt(max(0, a - 0.05), a + DUR[k] + 0.05); print(k, '|', out[k], '\n    script:', SCRIPT[k])
out['last10'] = stt(len(x) / 16000 - 10, len(x) / 16000); print('LAST 10 s |', out['last10'])
json.dump(out, open(sys.argv[2], 'w'), indent=1) if len(sys.argv) > 2 else None
