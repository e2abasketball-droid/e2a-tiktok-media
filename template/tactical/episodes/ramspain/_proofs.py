#!/usr/bin/env python3
"""Isolated animation proofs (AnimLabSq, no graphics, HUD with play clock + marks). Writes props to /tmp/rs/props-*.json.
  python3 tactical/episodes/ramspain/_proofs.py && bash tactical/episodes/ramspain/_render-proofs.sh"""
import json, os
T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
P = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in ('rs-a-help', 'rs-b-stay')}
orb = lambda tg, d, p, y: {'type': 'orbit', 'target': tg, 'dist': d, 'pitch': p, 'yaw': y, 'fov': 44}
JOBS = {
    'RAM_Proof': ('rs-a-help', 0.8, 2.7, 0.5, orb([3.3, 3.9, 0.9], 8.5, 42, -90), 'RAM: O2 screens X5, O5 cuts to the top'),
    'BackScreen_Proof': ('rs-a-help', 3.0, 5.0, 0.5, orb([0.2, 7.4, 0.9], 9.0, 42, -110), 'SPAIN: O3 back-screens X5, O5 rolls'),
    'SkipThree_Proof': ('rs-a-help', 4.7, 8.6, 1.0, orb([5.6, 2.4, 1.1], 8.5, 32, -100), 'SKIP: pass, catch, shot, landing'),
    'RollFinish_Proof': ('rs-b-stay', 4.6, 7.4, 0.6, orb([0.4, 3.2, 1.0], 8.0, 32, -90), 'ROLL: pass, catch, gather, layup'),
    'HelpVsStay_A': ('rs-a-help', 4.1, 5.9, 0.6, orb([2.6, 3.6, 0.6], 13.0, 56, -90), 'READ 1: X2 HELPS'),
    'HelpVsStay_B': ('rs-b-stay', 4.1, 5.9, 0.6, orb([2.6, 3.6, 0.6], 13.0, 56, -90), 'READ 2: X2 STAYS'),
}
for name, (pid, t0, t1, rate, cam, label) in JOBS.items():
    json.dump({'play': P[pid], 'renderer': 'v33', 'env': 'cinema', 't0': t0, 't1': t1, 'rate': rate, 'hud': True, 'label': label,
               'cams': [{'at': 0, 'rig': cam}]}, open(f'/tmp/rs/props-{name}.json', 'w'))
print(' '.join(JOBS))
