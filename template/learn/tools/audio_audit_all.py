#!/usr/bin/env python3
"""Whole-library objective audio audit of E2A Learn masters (V005, 21 Dec 2026). 0 credits, nobody listens here.

Per master (a single MP4, byte parts read through ffmpeg's concat: protocol, or an audio file):
  loudness     EBU R128 integrated / LRA / true peak (ffmpeg ebur128=peak=true)        spec -14 +-1 LUFS, TP <= -1 dBTP
  clipping     sample peak of the decoded audio (all channels) and runs of >= 3 samples at |x| >= 0.999
  dropouts     A-DROPOUT (mix_dropout_audit.find_dropouts): the whole mix < -55 dBFS for >= 40 ms inside the narration
  silences     runs of the whole mix < -50 dBFS lasting >= 6 s (anywhere after 0.5 s)
  narr_gaps    stretches >= 6 s without narration (from the words; info only, music plays there)
  ending       level of the last 50 ms and of the last 1 s: 'abrupt' when the file stops while the programme still plays
               (last 50 ms > -35 dBFS), i.e. no fade / no tail
  take_edges   (optional, --take ...) take_edge_verify.verify_edges: pauses whose edge cuts through a word of the take
               (REMNANT / CLIPPED-ONSET flags with match >= 0.6 are reported as candidates for a listening check)

Verdict: P0 = clipping (sample peak >= -0.1 dBFS) or a silence >= 6 s inside the narration; P1 = dropout, loudness or
true peak out of spec, abrupt ending, take-edge REMNANT; REVIEW = only CLIPPED-ONSET candidates; else PASS_AUTO.
PASS_AUTO is an automated result, not a listening approval.

  python3 learn/tools/audio_audit_all.py resolve --root /mnt/project-files/E2A_LEARN --json manifest.json
  python3 learn/tools/audio_audit_all.py audit SRC [--words W.json|props.json] [--take T ...] --id E2AL-NNN --json out.json
  python3 learn/tools/audio_audit_all.py table results/*.json --md AUDIO_AUDIT.md --csv AUDIO_AUDIT.csv
"""
import argparse
import csv
import glob
import json
import os
import re
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mix_dropout_audit import env_db, find_dropouts, SR, WIN  # noqa: E402

SKIP_NAME = re.compile(r'preview|clip|antes|check|_trial|sample', re.I)


# ---------------------------------------------------------------- resolve current versions
def vnum(name):
    m = re.match(r'^V(\d+)(.*)$', name)
    return (int(m.group(1)), 0 if not m.group(2) else -1) if m else None


def master_files(folder):
    """The master MP4 of a version folder: one file or ordered byte parts (.partN / .partNN)."""
    if not os.path.isdir(folder):
        return []
    fs = sorted(f for f in os.listdir(folder) if os.path.isfile(os.path.join(folder, f)) and not SKIP_NAME.search(f))
    single = [f for f in fs if f.endswith('.mp4')]
    parts = [f for f in fs if re.search(r'\.mp4\.part\d+$', f)]
    if parts:
        parts.sort(key=lambda f: int(re.search(r'part(\d+)$', f).group(1)))
        return [os.path.join(folder, f) for f in parts]
    return [os.path.join(folder, single[0])] if single else []


def src_of(files):
    if not files:
        return None
    return files[0] if len(files) == 1 else 'concat:' + '|'.join(files)


def resolve(root):
    out = []
    for d in sorted(glob.glob(os.path.join(root, 'E2AL-0[0-9][0-9]_*'))):
        eid = os.path.basename(d)[:8]
        vs = [(vnum(v), v) for v in os.listdir(d) if os.path.isdir(os.path.join(d, v)) and vnum(v)]
        vs.sort()
        cur = vs[-1][1] if vs else None
        folder = os.path.join(d, cur) if cur else None
        docs = sorted(glob.glob(os.path.join(folder, 'ENTREGA*.md')) + glob.glob(os.path.join(folder, 'CHANGES*.md'))
                      + glob.glob(os.path.join(folder, 'INFORME*.md'))) if folder else []
        files = master_files(folder) if folder else []
        out.append({'id': eid, 'dir': d, 'versions': [v for _, v in vs], 'current': cur, 'folder': folder,
                    'docs': docs, 'master_files': files, 'master_src': src_of(files)})
    return out


# ---------------------------------------------------------------- measurements
def probe(src):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                                   'stream=index,codec_type,codec_name,sample_rate,channels,duration:format=duration',
                                   '-of', 'json', src], capture_output=True, text=True, check=True).stdout)
    a = [s for s in j['streams'] if s['codec_type'] == 'audio']
    return {'duration': float(j['format'].get('duration', 0) or 0), 'audio': a[0] if a else None,
            'has_video': any(s['codec_type'] == 'video' for s in j['streams'])}


def decode(src, ch=1, sr=SR):
    out = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', src, '-vn', '-ac', str(ch), '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(out, dtype=np.float32)
    return x.reshape(-1, ch) if ch > 1 else x


def loudness(src):
    err = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', src, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    tail = err[err.rfind('Summary:'):]
    g = lambda k: float(re.search(k + r':\s+(-?[\d.]+|-inf)', tail).group(1))
    return {'I_lufs': g('I'), 'LRA_lu': g('LRA'), 'TP_dbtp': g('Peak')}


def clipping(xc, thr=0.999, run=3):
    a = np.abs(xc)
    peak = float(a.max()) if a.size else 0.0
    hits = []
    for c in range(xc.shape[1]):
        h = (a[:, c] >= thr).astype(np.int8)
        d = np.diff(np.concatenate([[0], h, [0]]))
        st, en = np.where(d == 1)[0], np.where(d == -1)[0]
        hits += [(int(s), int(e - s)) for s, e in zip(st, en) if e - s >= run]
    hits.sort()
    return {'sample_peak_dbfs': round(20 * np.log10(peak + 1e-12), 2), 'clip_runs': len(hits),
            'clip_times': [round(s / SR, 3) for s, _ in hits[:20]]}


def low_runs(db, thr, min_s, start_s=0.0):
    low = db < thr
    out, i, m = [], int(start_s / WIN), len(db)
    while i < m:
        if not low[i]:
            i += 1
            continue
        j = i
        while j < m and low[j]:
            j += 1
        if (j - i) * WIN >= min_s:
            out.append({'t': round(i * WIN, 2), 'end': round(j * WIN, 2), 's': round((j - i) * WIN, 2)})
        i = j
    return out


def ending(x):
    last = x[-int(0.05 * SR):].astype(np.float64)
    last1 = x[-SR:].astype(np.float64)
    lv = lambda y: round(float(20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-12)), 1)
    db = env_db(x[-3 * SR:])
    # where the programme last played above -45 dBFS (s before the end)
    above = np.where(db > -45)[0]
    tail_quiet_s = round((len(db) - 1 - above[-1]) * WIN, 2) if len(above) else 3.0
    r = {'last50ms_db': lv(last), 'last1s_db': lv(last1), 'quiet_tail_s': tail_quiet_s}
    r['abrupt'] = bool(r['last50ms_db'] > -35.0)
    return r


def load_words(path):
    if not path:
        return []
    j = json.load(open(path))
    if isinstance(j, dict):
        ep = j.get('episode', j)
        w = ep.get('words', j.get('words', []))
    else:
        w = j
    out = []
    for e in w:
        t = e.get('text', e.get('w', ''))
        s, en = e.get('start', e.get('s')), e.get('end', e.get('e'))
        if s is None or en is None:
            continue
        out.append({'text': t, 'start': float(s), 'end': float(en)})
    return out


def speech_span(x):
    """Fallback narration span when no words: first/last 20 ms window in the speech band within 22 dB of the 97th pct."""
    y = x[::6].astype(np.float64)              # 8 kHz, crude (energy only)
    n = int(0.02 * 8000)
    m = len(y) // n
    e = 10 * np.log10((y[:m * n].reshape(m, n) ** 2).mean(1) + 1e-12)
    v = np.where(e > np.percentile(e, 97) - 22)[0]
    return (float(v[0] * 0.02), float(v[-1] * 0.02 + 0.02)) if len(v) else (0.0, len(x) / SR)


def narr_gaps(words, min_s=6.0):
    return [{'t': round(a['end'], 2), 'end': round(b['start'], 2), 's': round(b['start'] - a['end'], 2),
             'after': a['text'], 'before': b['text']}
            for a, b in zip(words, words[1:]) if b['start'] - a['end'] >= min_s]


def audit(src, words_path=None, takes=(), eid=None, extra=None):
    p = probe(src)
    if not p['audio']:
        return {'id': eid, 'src': src, 'error': 'no audio stream'}
    ch = int(p['audio'].get('channels') or 1)
    xc = decode(src, ch)
    xc = xc.reshape(-1, 1) if ch == 1 else xc
    x = xc.mean(1).astype(np.float32) if ch > 1 else xc[:, 0]
    dur = len(x) / SR
    words = load_words(words_path)
    wnote = None
    if words and (words[-1]['end'] > dur + 0.5 or words[-1]['end'] < dur - 25):
        wnote = f'words do not fit this master (last word {words[-1]["end"]:.1f} s vs {dur:.1f} s): speech detector used'
        words = []
    span = (words[0]['start'] - 0.2, words[-1]['end'] + 0.2) if words else speech_span(x)
    db = env_db(x)
    drops = find_dropouts(db, start_s=max(0.0, span[0]), end_s=span[1])
    for d in drops:
        if words:
            before = [w['text'] for w in words if w['start'] < d['t']][-3:]
            after = [w['text'] for w in words if w['start'] >= d['t']][:3]
            d['words'] = ' '.join(before) + ' | ' + ' '.join(after)
    sil = low_runs(db, -50.0, 6.0, start_s=0.5)
    for s in sil:
        s['inside_narration'] = bool(s['t'] < span[1] and s['end'] > span[0])
    rep = {'id': eid, 'src': src, 'duration_s': round(dur, 3), 'channels': ch, 'codec': p['audio'].get('codec_name'),
           'words_source': words_path if words else None, 'words_note': wnote,
           'narration_span': [round(span[0], 2), round(span[1], 2)],
           'loudness': loudness(src), 'clipping': clipping(xc), 'dropouts': drops, 'silences_6s': sil,
           'narration_gaps_6s': narr_gaps(words) if words else None, 'ending': ending(x)}
    if takes:
        import take_edge_verify as TV
        ed = TV.verify_edges(src, list(takes))
        strong = [o for o in ed if o['flag'] in ('REMNANT', 'CLIPPED-ONSET') and o['match'] >= 0.6]
        rep['take_edges'] = {'takes': [os.path.basename(t) for t in takes], 'edges': len(ed),
                             'flags': {f: sum(o['flag'] == f for o in ed) for f in ('REMNANT', 'END-CUT', 'CLIPPED-ONSET', 'nomatch')},
                             'candidates': strong}
    if extra:
        rep.update(extra)
    rep.update(verdict(rep))
    return rep


def verdict(r):
    issues = []
    L, C = r['loudness'], r['clipping']
    if C['sample_peak_dbfs'] >= -0.1 or C['clip_runs']:
        issues.append(('P0', 'CLIP', f"sample peak {C['sample_peak_dbfs']} dBFS, {C['clip_runs']} clipped runs {C['clip_times'][:5]}"))
    for s in r['silences_6s']:
        if s['inside_narration']:
            issues.append(('P0', 'SILENCE', f"mix < -50 dBFS {s['t']}-{s['end']} s ({s['s']} s)"))
        else:
            issues.append(('P2', 'SILENCE-EDGE', f"mix < -50 dBFS {s['t']}-{s['end']} s ({s['s']} s), outside narration"))
    if r['dropouts']:
        issues.append(('P1', 'A-DROPOUT', '; '.join(f"{fmt(d['t'])} {d['ms']} ms {d['mean_db']} dBFS" for d in r['dropouts'])))
    if not (-15.0 <= L['I_lufs'] <= -13.0):
        issues.append(('P1', 'LOUDNESS', f"{L['I_lufs']} LUFS"))
    if L['TP_dbtp'] > -1.0:
        issues.append(('P1', 'TRUE-PEAK', f"{L['TP_dbtp']} dBTP"))
    if r['ending']['abrupt']:
        issues.append(('P1', 'ABRUPT-END', f"last 50 ms {r['ending']['last50ms_db']} dBFS"))
    te = r.get('take_edges')
    if te:
        rem = [o for o in te['candidates'] if o['flag'] == 'REMNANT']
        ons = [o for o in te['candidates'] if o['flag'] == 'CLIPPED-ONSET']
        if rem:
            issues.append(('P1', 'REMNANT?', '; '.join(fmt(o['t']) for o in rem)))
        if ons:
            issues.append(('REVIEW', 'CLIPPED-ONSET?', '; '.join(fmt(o['t']) for o in ons)))
    order = {'P0': 0, 'P1': 1, 'P2': 2, 'REVIEW': 3}
    sev = min((order[i[0]] for i in issues), default=None)
    v = 'PASS_AUTO' if sev is None or sev == 2 else ['P0', 'P1', 'P2', 'REVIEW'][sev]
    return {'verdict': v, 'issues': [{'sev': a, 'code': b, 'evidence': c} for a, b, c in issues]}


def fmt(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


# ---------------------------------------------------------------- table
def table(paths, md, csvp, title='E2A Learn V005 audio audit'):
    rows = [json.load(open(p)) for p in sorted(paths)]
    with open(csvp, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['id', 'version', 'audio_source', 'verdict', 'I_lufs', 'TP_dbtp', 'LRA', 'sample_peak_dbfs', 'dropouts',
                    'silences_6s', 'narration_gaps_6s', 'last50ms_db', 'take_edge_flags', 'issues'])
        for r in rows:
            if 'error' in r:
                w.writerow([r['id'], r.get('version'), r.get('source_kind'), 'BLOCKED', '', '', '', '', '', '', '', '', '', r['error']])
                continue
            L = r['loudness']
            te = r.get('take_edges')
            w.writerow([r['id'], r.get('version'), r.get('source_kind'), r['verdict'], L['I_lufs'], L['TP_dbtp'], L['LRA_lu'],
                        r['clipping']['sample_peak_dbfs'], len(r['dropouts']), len(r['silences_6s']),
                        '' if r['narration_gaps_6s'] is None else len(r['narration_gaps_6s']), r['ending']['last50ms_db'],
                        '' if not te else json.dumps(te['flags']),
                        ' | '.join(f"{i['sev']} {i['code']}: {i['evidence']}" for i in r['issues'])])
    with open(md, 'w') as f:
        f.write(f'# {title}\n\n')
        f.write('| Video | Version | Audio source | Verdict | LUFS / TP | Dropouts | Silence ≥6 s | Ending (last 50 ms) | Evidence |\n')
        f.write('|---|---|---|---|---|---|---|---|---|\n')
        for r in rows:
            if 'error' in r:
                f.write(f"| {r['id']} | {r.get('version', '')} | {r.get('source_kind', '')} | BLOCKED | | | | | {r['error']} |\n")
                continue
            L = r['loudness']
            ev = '<br>'.join(f"{i['sev']} {i['code']}: {i['evidence']}" for i in r['issues']) or '-'
            f.write(f"| {r['id']} | {r.get('version', '')} | {r.get('source_kind', '')} | {r['verdict']} | {L['I_lufs']} / {L['TP_dbtp']} | "
                    f"{len(r['dropouts'])} | {len(r['silences_6s'])} | {r['ending']['last50ms_db']} dBFS | {ev} |\n")
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    r = sp.add_parser('resolve')
    r.add_argument('--root', default='/mnt/project-files/E2A_LEARN')
    r.add_argument('--json', required=True)
    a_ = sp.add_parser('audit')
    a_.add_argument('src')
    a_.add_argument('--words')
    a_.add_argument('--take', action='append', default=[])
    a_.add_argument('--id')
    a_.add_argument('--extra', help='JSON object merged into the report (version, source_kind, notes)')
    a_.add_argument('--json', required=True)
    t = sp.add_parser('table')
    t.add_argument('reports', nargs='+')
    t.add_argument('--md', required=True)
    t.add_argument('--csv', required=True)
    a = ap.parse_args()
    if a.cmd == 'resolve':
        m = resolve(a.root)
        json.dump(m, open(a.json, 'w'), indent=1)
        for e in m:
            print(e['id'], e['current'], 'master' if e['master_src'] else 'NO-MASTER', len(e['master_files']))
    elif a.cmd == 'audit':
        rep = audit(a.src, a.words, a.take, a.id, json.loads(a.extra) if a.extra else None)
        json.dump(rep, open(a.json, 'w'), indent=1)
        print(rep['id'], rep.get('verdict'), json.dumps(rep.get('issues'))[:600])
    else:
        table(a.reports, a.md, a.csv)


if __name__ == '__main__':
    main()
