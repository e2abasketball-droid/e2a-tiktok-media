"""E2A Graphics Engine V2 / QC: ball (tools/gev2/ball/validate.py) and tactics (lint, screens, spacing, states and events of
tools/gev2/tactics). Nothing is judged twice here: this file only puts the findings of those judges on the clock of the piece."""
from piece import find                # first: it puts the folders of the other judges on the path

import intel as IN
import scenario as SC
from gev2.ball import validate as BV

BALL = {'ERROR': 'FAIL', 'WARN': 'WARN'}


def ball(piece):
    out, info = [], {}
    for s in piece.plays():
        A = piece.anim(s)
        if A is None:
            out.append(find('ball', 'WARN', 'not judged', f'{s.id}: no baked bodies found', shot=s.i + 1))
            continue
        r = BV.validate(A, s.play)
        g = r['metrics'].get('gravity') or {}
        info[s.id] = {'verdict': r['verdict'], 'errors': r['errors'], 'warnings': r['warnings'], 'gravity_error_max': g.get('max_abs_err'), 'palm_gap_max_cm': (r['metrics'].get('palm_gap_controlled') or {}).get('max_cm')}
        for f in r['findings']:
            if f['level'] in BALL:
                out.append(piece.on_screen(find('ball', BALL[f['level']], f['code'].lower().replace('_', ' '), f"{(f.get('who') or '') + ': ' if f.get('who') else ''}{f['info']}", play_t=f['t'], value=f.get('value')), s.id, f.get('t1')))
    return out, info


def tactics_of(play, intel=None):
    """findings of one play file, play seconds"""
    out, r = [], SC.validate(play)
    for f in r['lint']['findings']:
        out.append(find('tactics', 'FAIL' if f['cls'] == 'ERROR' else 'WARN', 'movement', f"{f['player']}: {f['what']}", play_t=f['t0'], value=f['value'] if isinstance(f['value'], (int, float)) else None))
    for x in r['screens']:
        for w in x['problems']:
            out.append(find('tactics', 'FAIL', 'illegal screen', f"{x['who']} on {x['on']}: {w}", play_t=x['contact'] if x['contact'] is not None else x['set']))
        for w in x['warnings']:
            out.append(find('tactics', 'WARN', 'screen', f"{x['who']} on {x['on']}: {w}", play_t=x['set']))
    for w in r['spacing']['warnings']:
        out.append(find('tactics', 'WARN', w['code'].lower().replace('_', ' '), w['text'], play_t=w['t0'], value=w['value']))
    if r['min_gap'][0] < 0.5:
        out.append(find('tactics', 'FAIL', 'too close', f"{r['min_gap'][1]} and {r['min_gap'][2]} stand on the same spot ({r['min_gap'][0]:.2f} m)", play_t=r['min_gap'][3], value=r['min_gap'][0]))
    if intel:
        for b in IN.verify(play, intel):
            out.append(find('tactics', 'FAIL', 'event not true', f"{b['type']}: {b['why']}", play_t=b['t']))
    return out, r


def tactics(piece):
    out, info = [], {}
    for s in piece.plays():
        if not s.play or 'tracks' not in s.play:
            out.append(find('tactics', 'WARN', 'not judged', f'{s.id}: no play file found', shot=s.i + 1))
            continue
        f, r = tactics_of(s.play, s.intel)
        info[s.id] = {'speed_max': r['vmax'], 'acceleration_max': r['amax'], 'closest_players_m': r['min_gap'][0], 'screens': [f"{x['who']} on {x['on']} {x['verdict']}" for x in r['screens']]}
        out += [piece.on_screen(x, s.id) for x in f]
    return out, info
