#!/usr/bin/env python3
"""SRT of every spoken line (also the lines shown as titles on screen) for the master (preview) or the 3D-only (public) edit.
  python3 tactical/episodes/twirl/_make-twirl-srt.py preview|public OUT.srt"""
import importlib.util, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location('cin', os.path.join(H, '_gen-twirl-cinematic.py'))
cm = importlib.util.module_from_spec(sp); sp.loader.exec_module(cm)


def ts(t):
    ms = int(round(t * 1000))
    return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'


mode, out = sys.argv[1], sys.argv[2]
S = cm.subs([], 'master' if mode == 'preview' else 'public')
open(out, 'w').write('\n'.join(f"{i}\n{ts(s['from'])} --> {ts(s['to'])}\n{s['text']}\n" for i, s in enumerate(S, 1)))
print(out, len(S))
