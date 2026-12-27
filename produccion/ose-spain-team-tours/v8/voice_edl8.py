"""V008 narration = V007 narration with ONLY Adria's A05 line replaced by his new recording (Adria2_2, processed by
scripts/voice8.py variant K). The V007 stems are reused sample for sample; in the Adria stem the old A05 region is cleared and
the new phrase is placed so that its onset sits 30 ms before the V007 onset (21.27 vs 21.30 s) and the final /z/ of "players"
has died away before Alfred's "Because" (segment end 24.650 s with a 75 ms fade; "Because" starts 24.67 s, in its own stem). No time-stretch, no pitch change,
no inner edits: one continuous piece of the take, fades only in silence. Loudness of the phrase = loudness of the V007 A05."""
import json, numpy as np, soundfile as sf, pyloudnorm as pyln
SR = 48000; V7 = '/tmp/ose7/voice'; OUT = '/tmp/ose8/voice'
TAKE = f'{OUT}/05_Adria_Custom_Program_V8.wav'                    # processed full take, take time = file time
OFFSET = 19.775                                                    # reel = take + OFFSET (audio and picture: lip sync)
SEG = (1.440, 4.875)                                               # take s: breath-onset of "Every" .. 75 ms after the /z/ of "players" (fade-out over the room tail, ends 20 ms before "Because")
FIN, FOUT = 0.008, 0.075
CLEAR = (21.140, 24.620)                                           # old A05 region in the V007 Adria stem (A04 ends 21.13, A06 starts 24.62)
OLD_A05 = (21.250, 24.590)
# new A05 word starts (take s), from the waveform/spectrogram landmarks of the processed take, cross-checked with Parakeet tokens
WORDS = [('Every', 1.48), ('team', 1.74), ('is', 1.88), ('different,', 2.20), ('so', 2.41), ('we', 2.59), ('design', 2.71),
         ('each', 3.24), ('program', 3.50), ('around', 3.91), ('your', 4.14), ('players.', 4.31)]
WORD_END = 4.80
def reel_segments():
    E = json.load(open(f'{V7}/voice_edl7.json'))
    import sys; sys.path.insert(0, '/tmp/ose7/v7'); import voice_edl7 as V
    segs = [s for s in V.reel_segments() if s['take'] != 'A05']
    segs.append(dict(take='A05', seg=0, a=SEG[0], b=SEG[1], ra=round(SEG[0] + OFFSET, 4), rb=round(SEG[1] + OFFSET, 4)))
    return sorted(segs, key=lambda s: s['ra'])
def build():
    st = {k: sf.read(f'{V7}/voice_edit7_{k}.wav')[0] for k in ('N1_Alfred', 'N2_Adria', 'N3_Marcos')}
    n2 = st['N2_Adria'].copy(); meter = pyln.Meter(SR)
    old_l = meter.integrated_loudness(n2[int(OLD_A05[0] * SR):int(OLD_A05[1] * SR)])
    x, sr = sf.read(TAKE); assert sr == SR
    seg = x[int(round(SEG[0] * SR)):int(round(SEG[1] * SR))].copy()
    new_l = meter.integrated_loudness(seg); seg *= 10 ** ((old_l - new_l) / 20)
    seg[:int(FIN * SR)] *= np.linspace(0, 1, int(FIN * SR)); seg[-int(FOUT * SR):] *= np.cos(np.linspace(0, np.pi / 2, int(FOUT * SR))) ** 2
    assert np.abs(n2[int(CLEAR[0] * SR):int(CLEAR[1] * SR)]).max() > 0
    n2[int(CLEAR[0] * SR):int(CLEAR[1] * SR)] = 0
    i0 = int(round((SEG[0] + OFFSET) * SR)); n2[i0:i0 + len(seg)] += seg
    for k, y in (('N1_Alfred', st['N1_Alfred']), ('N2_Adria', n2), ('N3_Marcos', st['N3_Marcos'])):
        sf.write(f'{OUT}/voice_edit8_{k}.wav', y.astype(np.float32), SR, subtype='FLOAT')
    mix = st['N1_Alfred'] + n2 + st['N3_Marcos']; sf.write(f'{OUT}/voice_edit8.wav', mix.astype(np.float32), SR, subtype='FLOAT')
    W = json.load(open(f'{V7}/words7.json')); k = [i for i, w in enumerate(W) if w['take'] == 'A05']   # keep the V007 order
    assert len(k) == len(WORDS) and k == list(range(k[0], k[0] + len(k)))
    for j, (i, (tx, t)) in enumerate(zip(k, WORDS)):
        e = WORDS[j + 1][1] if j + 1 < len(WORDS) else WORD_END
        assert W[i]['text'].strip(',.').lower() == tx.strip(',.').lower(), (W[i], tx)
        W[i] = dict(text=W[i]['text'], take='A05', s=round(t + OFFSET, 3), e=round(e + OFFSET, 3))
    json.dump(W, open(f'{OUT}/words8.json', 'w'), indent=0)
    E = json.load(open(f'{V7}/voice_edl7.json')); E['A05_V8'] = dict(source='Adria2_2 (owner upload, lav = left channel)', processed=TAKE,
        offset=OFFSET, seg=SEG, reel=(round(SEG[0] + OFFSET, 4), round(SEG[1] + OFFSET, 4)), fades=(FIN, FOUT), gain_db=round(old_l - new_l, 2),
        loudness_matched_to_V007_A05=round(old_l, 2))
    json.dump(E, open(f'{OUT}/voice_edl8.json', 'w'), indent=1)
    print(f'A05 V007 region {old_l:.2f} LUFS; new phrase {new_l:.2f} -> gain {old_l - new_l:+.2f} dB; placed reel {SEG[0] + OFFSET:.3f}-{SEG[1] + OFFSET:.3f}')
if __name__ == '__main__':
    build()
