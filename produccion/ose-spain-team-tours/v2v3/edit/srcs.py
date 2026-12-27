import os
VOICE_SRC = {'A01': '01_Alfred_Hook', 'A02': '02_Adria_Basketball_Culture', 'A03': '03_Marcos_Team_Tours', 'A04': '04_Alfred_Experience',
             'A05': '05_Adria_Custom_Program', 'A06': '06_Alfred_Better_Players', 'A07': '07_Adria_Better_Team', 'A08': '08_Marcos_Bring_Your_Team'}
def path(name):
    if name in VOICE_SRC: return f'/tmp/ose/voice_src/{VOICE_SRC[name]}.mp4'
    if name.startswith('G'): return f'/tmp/ose2/foot/G_DSCF{name[1:]}.MP4'
    if name.startswith('P'): return f'/tmp/ose2/foot/P_DSCF{name[1:]}.MP4'
    if name.startswith('FM'): return f'/tmp/ose2/raw/FM_DSCF{name[2:]}.MP4'
    if name in ('V1', 'v2', 'v3', 'v4', 'v5', 'vid1', 'vid2', 'vid3'):
        return f'/tmp/ose/footage/{name}.MP4' if name != 'V1' else '/tmp/ose/footage/V1.MP4'
    raise KeyError(name)
def proxy(name):
    if name in VOICE_SRC: return path(name)
    m = {'G': 'G_DSCF', 'P': 'P_DSCF'}
    if name.startswith('FM'): return f'/tmp/ose2/proxy/FM_DSCF{name[2:]}.mp4'
    if name[0] in m and name[1:].isdigit(): return f'/tmp/ose2/proxy/{m[name[0]]}{name[1:]}.mp4'
    return f'/tmp/ose2/proxy/{name}.mp4'
