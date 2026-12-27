"""V007 narration = V006 EDL + the real end of Adria's "culture" (A02 tail recovered, Marcos 4 frames later).
V006 narration (from the V004/V005 EDL): edit decision list on the restored founder takes (no TTS, no speed change, no pitch change).
Each take: keep-segments in take time; splices only inside measured silences; equal-power crossfades.
Inter-narrator gaps are measured speech-off -> speech-on (VAD, pausemap_rest.json)."""
import json, numpy as np, soundfile as sf
SR = 48000
NAMES = {'A01':'01_Alfred_Hook','A02':'02_Adria_Basketball_Culture','A03':'03_Marcos_Team_Tours','A04':'04_Alfred_Experience',
         'A05':'05_Adria_Custom_Program','A06':'06_Alfred_Better_Players','A07':'07_Adria_Better_Team','A08':'08_Marcos_Bring_Your_Team'}
# keep segments (take time, s). Removed spans are inside silences (see pausemap): comments give the gap before/after.
EDL = {
 'A01': [(0.000, 2.770), (2.850, 4.880)],                 # was->thousands 210 ms -> 130 ms (suspense kept)
 'A02': [(0.000, 3.385), (3.635, 5.840)],                 # opponents->and 405 ms (incl. 160 ms digital silence) -> 150 ms
                                                         # V007: end 5.750 -> 5.840. V006 faded 5.705-5.750, i.e. the whole final vowel of
                                                         # 'cul-TURE' (5.70-5.82); now the vowel is complete and the 40 ms fade sits on its
                                                         # natural decay (5.80-5.84). After 5.84 the recording only holds hall noise.
 'A03': [(0.000, 1.110), (1.280, 1.975), (2.015, 2.800), (3.130, 4.360)], # why->we 280->110 ms; created->the 90->50 ms;
                                                         # V006: E2A->Spain 455 ms (inhale 2.87-3.12) -> ~125 ms: cut 2.800-3.130 in the two quietest
                                                         # zones (A vowel ends 2.76, /s/ of Spain starts 3.215); no syllable touched
 'A04': [(0.110, 4.139)],                                 # lead trim only; camps->games 130 ms kept (list comma)
 'A05': [(0.105, 3.440)],
 'A06': [(0.100, 3.850)],
 'A07': [(0.030, 2.060)],                                 # becoming->a 100 ms kept (emotional build)
 'A08': [(0.025, 1.387)],
}
SPEECH = {}  # take-time speech on/off (VAD, p95-32 dB)
P = json.load(open('/tmp/ose4/analysis/pausemap_rest.json'))
for k, o in P.items(): SPEECH[k] = (o['speech_on'], o['speech_off'])
SPEECH['A01'] = (0.01, 4.785)   # 'home?' offset (4.955-5.015 is a breath onset, cut)
SPEECH['A02'] = (0.01, 5.685 + 4 / 30)   # V007: real voicing end ~5.82 -> next narrator exactly 4 frames later
SPEECH['A03'] = (0.015, 4.275)
GAP_AFTER = {'A01': 0.20, 'A02': 0.20, 'A03': 0.20, 'A04': 0.18, 'A05': 0.15, 'A06': 0.22, 'A07': 0.25}
FIRST_ON = 2.575   # reel time of Alfred's first syllable (right after the music break)
GAIN_DB = {'A01': 0, 'A02': 0, 'A03': 0, 'A04': 0, 'A05': 0, 'A06': 0, 'A07': 0, 'A08': +1.0}  # CTA a touch forward
# per-take restoration source (see analysis/voice_sources.json + pk_compare): V002 chain where reverb was strongest
# (Alfred hook, Marcos 03, Marcos 08), gentler de-reverb 'L' elsewhere; 'L' restores the consonants of "design each" in A05.
SRC_DIR = {k: '/tmp/ose6/voice/v6s' for k in NAMES}
SRC_DIR.update({'A02': '/tmp/ose7/audio/v7e2', 'A05': '/tmp/ose6/voice/v6e2', 'A07': '/tmp/ose6/voice/v6e2'})
# V007 A02 = V006 samples (identical to 5.743 s), the same processed samples without the chain's own 60 ms end fade to 5.778, then
# an equal-power 15 ms crossfade into the same recording isolated in full (it carries the last 40 ms of the vowel and its decay).
# V006: Alfred + Marcos = owner's isolated takes through the gentler v6s chain; Adria = ElevenLabs isolation of the raw takes (same
# performance, verified word-by-word) through the light v6e2 chain (less late reverb; 'design' recognised by Parakeet and Whisper in A05).
NARR = {'A01': 'N1_Alfred', 'A04': 'N1_Alfred', 'A06': 'N1_Alfred', 'A02': 'N2_Adria', 'A05': 'N2_Adria', 'A07': 'N2_Adria', 'A03': 'N3_Marcos', 'A08': 'N3_Marcos'}
XF = 0.012; FADE_IN = 0.008; FADE_OUT = 0.045
FADE_OUT_TK = {'A02': 0.040}

def removed_before(tk, t):
    """seconds removed from take start up to take time t (only interior removals)."""
    segs = EDL[tk]; rem = 0.0
    for (a0, b0), (a1, b1) in zip(segs[:-1], segs[1:]):
        if t >= a1: rem += a1 - b0
    return rem
def take_to_edited(tk, t):  # take time -> time inside the edited take (0 = first kept sample)
    return t - EDL[tk][0][0] - removed_before(tk, t)

def layout():
    """reel start (edited-take time 0) for each take."""
    starts = {}; prev = None
    for tk in NAMES:
        on_e = take_to_edited(tk, SPEECH[tk][0])
        if prev is None: starts[tk] = FIRST_ON - on_e
        else:
            ptk = prev; off_reel = starts[ptk] + take_to_edited(ptk, SPEECH[ptk][1])
            starts[tk] = off_reel + GAP_AFTER[ptk] - on_e
        prev = tk
    return starts

def reel_segments():
    """list of dicts: take, segment idx, take-time a,b, reel time ra,rb (continuous source -> lip-sync-safe shot windows)."""
    st = layout(); out = []
    for tk, segs in EDL.items():
        for i, (a, b) in enumerate(segs):
            ra = st[tk] + take_to_edited(tk, a); out.append(dict(take=tk, seg=i, a=a, b=b, ra=round(ra, 4), rb=round(ra + b - a, 4)))
    return out

def reel_to_take(t):
    for s in reel_segments():
        if s['ra'] - 1e-6 <= t <= s['rb'] + 1e-6: return s['take'], s['a'] + (t - s['ra']), s['seg']
    return None

def build(out_wav='/tmp/ose7/voice/voice_edit7.wav', total=36.0):
    y = np.zeros(int(total * SR)); st = layout()
    stems = {}
    for tk, segs in EDL.items():
        x, sr = sf.read(f'{SRC_DIR[tk]}/{NAMES[tk]}.wav'); assert sr == SR
        g = 10 ** (GAIN_DB[tk] / 20)
        pieces = []
        for i, (a, b) in enumerate(segs):
            n = int(XF * SR); h = n // 2
            a_s = int(round(a * SR)) - (h if i > 0 else 0); b_s = int(round(b * SR)) + (n - h if i < len(segs) - 1 else 0)
            p = x[a_s:b_s].copy()
            if i > 0: p[:n] *= np.sin(np.linspace(0, np.pi / 2, n))
            else: p[:int(FADE_IN * SR)] *= np.linspace(0, 1, int(FADE_IN * SR))
            if i < len(segs) - 1: p[-n:] *= np.cos(np.linspace(0, np.pi / 2, n))
            else:
                m = int(FADE_OUT_TK.get(tk, FADE_OUT) * SR); p[-m:] *= np.cos(np.linspace(0, np.pi / 2, m)) ** 2
            pieces.append(p)
        # overlap-add crossfades
        e = pieces[0]
        for p in pieces[1:]:
            n = int(XF * SR); e = np.concatenate([e[:-n], e[-n:] + p[:n], p[n:]])
        s0 = int(round(st[tk] * SR)); y[s0:s0 + len(e)] += e * g
        stem = np.zeros_like(y); stem[s0:s0 + len(e)] = e * g; stems[tk] = stem
    sf.write(out_wav, y.astype(np.float32), SR, subtype='FLOAT')
    for nm in sorted(set(NARR.values())):
        sf.write(out_wav.replace('.wav', f'_{nm}.wav'), sum(stems[k] for k in stems if NARR[k] == nm).astype(np.float32), SR, subtype='FLOAT')
    return y, st

def words_reel():
    W = json.load(open('/tmp/ose/edit/words.json'))
    V1 = dict(A01=0, A02=5.00, A03=11.05, A04=16.00, A05=20.07, A06=23.59, A07=27.59, A08=30.25)
    st = layout(); out = []
    for w in W:
        tk = w['take']; ts, te = w['start'] - V1[tk], w['end'] - V1[tk]
        out.append(dict(text=w['text'], take=tk, s=round(st[tk] + take_to_edited(tk, ts), 3), e=round(st[tk] + take_to_edited(tk, te), 3)))
    return out

if __name__ == '__main__':
    y, st = build()
    for tk in NAMES:
        on = st[tk] + take_to_edited(tk, SPEECH[tk][0]); off = st[tk] + take_to_edited(tk, SPEECH[tk][1])
        print(tk, 'start %.3f  speech %.3f-%.3f (%.2f s)' % (st[tk], on, off, off - on))
    for s in reel_segments(): print('  seg', s)
    print('removed intra-take (s):', {tk: round(sum(a1 - b0 for (a0, b0), (a1, b1) in zip(s[:-1], s[1:])), 3) for tk, s in EDL.items()})
    json.dump(dict(starts=st, segments=reel_segments(), words=words_reel(), edl=EDL, gaps=GAP_AFTER, first_on=FIRST_ON), open('/tmp/ose7/voice/voice_edl7.json', 'w'), indent=1)
    json.dump(words_reel(), open('/tmp/ose7/voice/words7.json', 'w'), indent=1)
