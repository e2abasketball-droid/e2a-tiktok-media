"""E2A Graphics Engine / QC: the sound of a finished film. Loudness and true peak (house rule: -14 LUFS +-1, -1 dBTP), a hole in the sound, sound that is longer
or shorter than the picture, format. It cannot tell a ball bounce or a wrong word: a person listens to the film before it is published."""
import json
import re
import subprocess

from piece import find

LUFS, WIDE, PEAK = -14.0, 1.0, -1.0
HOLE_DB, HOLE = -60, 0.35                # so quiet for so many seconds is a hole, not a pause of the voice (the music goes on under it)
TAIL = 0.12                              # seconds that sound and picture may differ at the end


def streams(path):
    r = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,codec_name,duration,sample_rate,channels', '-of', 'json', path], capture_output=True, text=True, check=True).stdout)
    return {s['codec_type']: s for s in r['streams']}


def measure(path):
    """{lufs, lra, peak, holes: [(a, b)]} of the sound of a file"""
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-vn', '-af', f'silencedetect=noise={HOLE_DB}dB:d={HOLE},ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, check=True).stderr
    end = e[e.rindex('Summary:'):]
    num = lambda k: float(re.search(rf'{k}:\s+(-?[\d.]+|-inf)', end).group(1))        # noqa: E731
    a, b = ([float(x) for x in re.findall(rf'silence_{k}: (-?[\d.]+)', e)] for k in ('start', 'end'))
    return {'lufs': num('I'), 'lra': num('LRA'), 'peak': num('Peak'), 'holes': list(zip(a, b + [None] * (len(a) - len(b))))}


def judge(piece, video):
    s, F = streams(video), []
    wanted = bool(piece.raw.get('audio')) if piece else True
    if 'audio' not in s:
        return ([find('sound', 'FAIL', 'no sound', 'the edit has sound, the film has none')] if wanted else [find('sound', 'INFO', 'silent film', 'neither the edit nor the film has sound')]), {}
    m, a, v = measure(video), s['audio'], s['video']
    end = float(v['duration'])
    if abs(m['lufs'] - LUFS) > WIDE:
        F.append(find('sound', 'FAIL', 'loudness', f"{m['lufs']:.1f} LUFS, the house rule is {LUFS:.0f} +-{WIDE:.0f}", value=m['lufs']))
    if m['peak'] > PEAK:
        F.append(find('sound', 'FAIL', 'true peak', f"{m['peak']:.1f} dBTP, at most {PEAK:.0f}", value=m['peak']))
    for x, y in m['holes']:
        y = end if y is None else y
        last = y > end - 0.05
        F.append(find('sound', 'WARN' if last else 'FAIL', 'hole in the sound', f'{y - x:.2f} s without any sound' + (' at the end' if last else ''), t=x, t1=y, value=y - x))
    d = float(a['duration']) - end
    if abs(d) > TAIL:
        F.append(find('sound', 'FAIL', 'length', f"the sound is {abs(d):.2f} s {'longer' if d > 0 else 'shorter'} than the picture", t=min(end, float(a['duration'])), value=d))
    if a['sample_rate'] != '48000':
        F.append(find('sound', 'WARN', 'format', f"{a['sample_rate']} Hz instead of 48000"))
    return F, {**m, 'codec': a['codec_name'], 'seconds': float(a['duration']), 'picture': end}
