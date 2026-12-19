import sys, re
src = open('/tmp/bdl/tools/edit_v001.py').read().split('SUBS = sub_groups()')[0]
sys.argv = ['edit_v001.py', '/dev/null']
g = {}; exec(src, g)
subs = g['sub_groups']()
def ts(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'
with open(sys.argv[0] if False else '/tmp/bdl/out/E2A_Badalona_Dream_Team_V001.srt', 'w') as f:
    for i, (a, b, t) in enumerate(subs, 1):
        f.write(f'{i}\n{ts(max(a,0))} --> {ts(b)}\n{t}\n\n')
print(len(subs))
