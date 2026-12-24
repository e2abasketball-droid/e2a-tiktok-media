#!/usr/bin/env python3
"""E2AL-016 on the Graphics Engine: the props for the bridge with the teaching stance opt-in on play `stance` (ch2 close-up).
play.gev2Stance = {X1: hip -0.08 (share of standing), lean +8 deg, base 0.34 m half width} -> needs gev2-016-stance-and-ov3.patch
(guard.Habit override + compile.teach_base = SC.wide_base legs while he stands). Usage: stance_optin.py <props in> <props out>"""
import json, sys
d = json.load(open(sys.argv[1]))
d['episode']['plays']['stance']['gev2Stance'] = {'X1': {'hip': -0.08, 'lean': 8, 'base': 0.34}}
json.dump(d, open(sys.argv[2], 'w'))
