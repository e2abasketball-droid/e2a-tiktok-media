#!/usr/bin/env python3
"""SRT of every spoken line of MIAMI ACTION (master, or --trial).
  python3 tactical/episodes/miami/_make-miami-srt.py OUT.srt [--trial]"""
import importlib.util, json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
sp = importlib.util.spec_from_file_location('cin', os.path.join(H, '_gen-miami-cinematic.py'))
cm = importlib.util.module_from_spec(sp); sp.loader.exec_module(cm)


def ts(t):
    ms = int(round(t * 1000))
    return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'


S = cm.subs()
if '--trial' in sys.argv:
    S = cm.alt_subs() + [dict(s, **{'from': s['from'] + cm.TRIAL_SHIFT, 'to': s['to'] + cm.TRIAL_SHIFT}) for s in S]
out = [a for a in sys.argv[1:] if not a.startswith('--')][0]
open(out, 'w').write('\n'.join(f"{i}\n{ts(s['from'])} --> {ts(s['to'])}\n{s['text']}\n" for i, s in enumerate(S, 1)))
print(out, len(S))
