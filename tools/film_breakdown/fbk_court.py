#!/usr/bin/env python3
"""E2A Hybrid Film Breakdown - court geometry (metres) for the CourtPerspectiveMapper.
Court frame: X along the baseline (+ = broadcast camera / near side), Y from the baseline toward half court, Z up.
(= the coach frame of learn/lib/playkit.py with sx = X; the Tactical3D engine frame is (-X, Y)).
rules 'nba' (3-pt 7.24 m, lane 4.88 m, rim 1.60 m from the baseline) or 'fiba' (6.75 m, lane 4.90 m, rim 1.575 m)."""
import numpy as np

FT = 0.3048
GEOM = {
    'nba': dict(LANE_W=16 * FT, FT_Y=19 * FT, RIM_Y=5.25 * FT, R3=23.75 * FT, CORNER_X=22 * FT, HALF_Y=47 * FT, SIDE_X=25 * FT, FT_R=6 * FT),
    'fiba': dict(LANE_W=4.9, FT_Y=5.8, RIM_Y=1.575, R3=6.75, CORNER_X=6.6, HALF_Y=14.0, SIDE_X=7.5, FT_R=1.8),
}


def g(rules='nba'):
    return GEOM[rules]


def lines(rules='nba', named=False):
    """half-court lines as polylines [(X, Y), ...] (ordered for a progressive 'court geometry reveal': paint first)"""
    G = GEOM[rules]
    out = []
    lw, fy = G['LANE_W'] / 2, G['FT_Y']
    out.append(('lane', [(-lw, 0), (-lw, fy), (lw, fy), (lw, 0)]))
    a = np.linspace(0, np.pi, 60)
    out.append(('ft_circle', list(zip(G['FT_R'] * np.cos(a), fy + G['FT_R'] * np.sin(a)))))
    yc = G['RIM_Y'] + np.sqrt(G['R3'] ** 2 - G['CORNER_X'] ** 2)
    th0 = np.arccos(G['CORNER_X'] / G['R3'])
    a = np.linspace(th0, np.pi - th0, 90)
    arc = list(zip(G['R3'] * np.cos(a), G['RIM_Y'] + G['R3'] * np.sin(a)))
    out.append(('three', [(G['CORNER_X'], 0)] + arc + [(-G['CORNER_X'], 0)]))
    out.append(('baseline', [(-G['SIDE_X'], 0), (G['SIDE_X'], 0)]))
    out.append(('sideline_near', [(G['SIDE_X'], 0), (G['SIDE_X'], G['HALF_Y'])]))
    out.append(('sideline_far', [(-G['SIDE_X'], 0), (-G['SIDE_X'], G['HALF_Y'])]))
    out.append(('half', [(-G['SIDE_X'], G['HALF_Y']), (G['SIDE_X'], G['HALF_Y'])]))
    a = np.linspace(np.pi, 2 * np.pi, 40)
    out.append(('centre', list(zip(G['FT_R'] * np.cos(a), G['HALF_Y'] + G['FT_R'] * np.sin(a)))))
    return out if named else [p for _, p in out]


def rim(rules='nba'):
    return (0.0, GEOM[rules]['RIM_Y'])
