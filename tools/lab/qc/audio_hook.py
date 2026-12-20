#!/usr/bin/env python3
"""E2A audio QC hook (Innovation Lab S2, team H qa3): ONE entry point that runs every audio detector that exists now and
any detector team D (lab/audio2) adds later, and maps them onto the qc2 classes (ERROR / HEURISTIC / HUMAN).

Wired today (all existing code, nothing re-implemented):
  stems    tools/lab/audio/audio_qc2.py analyze  (voice-over-music margin, ducking pump, cuts, silences, tails, loudness)
  program  tools/lab/qc/video_checks.py loudness + audio_end on a delivered MP4 or mix (owner rule 10, clipped end)
  voice    tools/lab/qc/video_checks.py voice (tail / silences > 2.9 s / hard cuts) on the voice stem

The hook for new detectors (no edit here needed):
  - audio_qc2.DETECTORS = {'ID': fn(ctx) -> [ {'severity': 'ERROR'|'WARN'|'HUMAN'|'PASS'|'INFO', 'id': str, 'msg': str}, ...]}
    or any module listed in env E2A_AUDIO_DETECTORS (comma separated paths) exposing the same DETECTORS dict.
  - ctx = {'voice', 'music', 'sfx', 'mix', 'mp4', 'words', 'script'}: file paths (None when absent).
  Severity map: ERROR -> ERROR, WARN -> HEURISTIC, HUMAN -> HUMAN; PASS / INFO are kept as measures, not findings.

  python3 -I tools/lab/qc/audio_hook.py --mp4 MASTER.mp4 [--voice v.wav --music m.wav --sfx s.wav --mix mix.wav --words w.json]
"""
import argparse
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(LAB, 'audio')]
import video_checks as VC  # noqa: E402

SEV = {'ERROR': 'ERROR', 'WARN': 'HEURISTIC', 'HUMAN': 'HUMAN'}


def F(cls, check, note, source):
    return {'cls': cls, 'check': check, 'player': None, 't0': 0, 't1': 0, 'value': None, 'limit': None, 'note': note[:300], 'source': source}


def _modules():
    mods = []
    try:
        import audio_qc2
        mods.append(audio_qc2)
    except Exception as e:  # pragma: no cover
        mods.append(e)
    for p in filter(None, os.environ.get('E2A_AUDIO_DETECTORS', '').split(',')):
        spec = importlib.util.spec_from_file_location(os.path.splitext(os.path.basename(p))[0], p)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        mods.append(m)
    return mods


def run(ctx):
    """ctx: dict of paths. Returns (findings, measures)."""
    ctx = {k: ctx.get(k) for k in ('voice', 'music', 'sfx', 'mix', 'mp4', 'words', 'script')}
    out, meas = [], {'ran': [], 'passed': []}
    mods = _modules()
    AQ = mods[0] if not isinstance(mods[0], Exception) else None
    if AQ and ctx['voice'] and ctx['music']:
        rep = AQ.analyze(AQ.load(ctx['voice']), AQ.load(ctx['music']), AQ.load(ctx['sfx']) if ctx['sfx'] else None, ctx['mix'],
                         AQ.load_words(ctx['words']) if ctx['words'] else None)
        for c in rep['checks']:
            if c['severity'] in SEV:
                out.append(F(SEV[c['severity']], 'AUDIO_' + c['id'], c['msg'], 'audio_qc2.py'))
            else:
                meas['passed'].append(c['id'])
        meas['audio_qc2_overall'] = rep['overall']
        meas['ran'].append('audio_qc2.analyze')
    prog = ctx['mp4'] or ctx['mix']
    if prog:
        has_audio = VC.probe(prog)['audio'] if prog.endswith('.mp4') else True
        if has_audio:
            r, lo = VC.loudness(prog)
            out += r
            meas['loudness'] = lo
            out += VC.audio_end(prog)
            meas['ran'].append('video_checks.loudness+audio_end')
    if ctx['voice']:
        dur = VC.probe(ctx['mp4'])['duration'] if ctx['mp4'] else None
        out += VC.voice(ctx['voice'], dur)
        meas['ran'].append('video_checks.voice')
    for m in mods:
        if isinstance(m, Exception):
            out.append(F('HUMAN', 'AUDIO_HOOK_IMPORT', f'audio detector module failed to import: {m}', 'audio_hook.py'))
            continue
        for did, fn in (getattr(m, 'DETECTORS', None) or {}).items():
            try:
                rows = fn(ctx) or []
            except Exception as e:
                out.append(F('HUMAN', 'AUDIO_DETECTOR_FAILED', f'{did}: {e}', m.__name__))
                continue
            for c in rows:
                if c.get('severity') in SEV:
                    out.append(F(SEV[c['severity']], 'AUDIO_' + c.get('id', did), c.get('msg', ''), f'{m.__name__}.{did}'))
            meas['ran'].append(f'{m.__name__}.{did}')
    if not meas['ran']:
        out.append(F('HUMAN', 'AUDIO_NOT_CHECKED', 'no audio input (stems, mix or MP4 with audio): nothing measured', 'audio_hook.py'))
    out.append(F('HUMAN', 'LISTEN', 'listen to the master (headphones + phone): no ball-bounce sound (rule 2), voice clear over music', 'audio_hook.py'))
    return out, meas


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in ('voice', 'music', 'sfx', 'mix', 'mp4', 'words', 'script'):
        ap.add_argument('--' + k)
    ap.add_argument('--out')
    a = ap.parse_args()
    F_, m = run(vars(a))
    if a.out:
        json.dump({'findings': F_, 'measures': m}, open(a.out, 'w'), indent=1, default=float)
    for f in F_:
        print(f"{f['cls']:9s} {f['check']:24s} {f['note'][:140]}")
    print(json.dumps({k: v for k, v in m.items() if k != 'passed'}, default=str)[:600])


if __name__ == '__main__':
    main()
