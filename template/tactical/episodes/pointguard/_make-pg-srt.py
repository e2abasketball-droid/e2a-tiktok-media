#!/usr/bin/env python3
"""SRT from the subtitle groups of a cinematic props file (the same phrase groups the video shows).
  python3 tactical/episodes/pointguard/_make-pg-srt.py PROPS.json OUT.srt"""
import json, sys


def ts(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'


S = json.load(open(sys.argv[1]))['subsV4']
with open(sys.argv[2], 'w') as f:
    for i, s in enumerate(S, 1):
        f.write(f"{i}\n{ts(s['from'])} --> {ts(s['to'])}\n{s['text']}\n\n")
print(sys.argv[2], len(S))
