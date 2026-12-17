#!/usr/bin/env python3
"""SRT of every spoken line of THE X-OUT V2.
  python3 tactical/episodes/xout/v2/_make-xout2-srt.py OUT.srt"""
import importlib.util, os, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(H, 'v2'))
sp = importlib.util.spec_from_file_location('cin', os.path.join(H, 'v2', '_gen-xout2-cinematic.py'))
cm = importlib.util.module_from_spec(sp); sp.loader.exec_module(cm)


def ts(t):
    ms = int(round(t * 1000))
    return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'


S = cm.subs([])
open(sys.argv[1], 'w').write('\n'.join(f"{i}\n{ts(s['from'])} --> {ts(s['to'])}\n{s['text']}\n" for i, s in enumerate(S, 1)))
print(sys.argv[1], len(S))
