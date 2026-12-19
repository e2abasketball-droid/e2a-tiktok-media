#!/usr/bin/env python3
"""E2A Lab E1: manifest of the E2A Learn masters from repo metadata only (LFS pointers, SRT, QC files). No video download.
Hash/size come from the LFS pointer (sha256 of the real file). Duration = last SRT cue end (approximate, NOT probed)."""
import glob, json, os, re, subprocess, sys
R = sys.argv[1]; OUT = sys.argv[2]
MAP = {  # web lesson -> candidate masters, by topic (PROPOSAL, needs E2A review; no 1:1 assumed)
 'L04': (['017', '007'], 'decision-based teaching: read-and-react and spacing reads'),
 'L10': (['007', '015'], 'spacing around the ball / off-ball movement'),
 'L11': (['015', '041'], 'cutting and filling: off-ball movement, Iverson cut'),
 'L12': (['020', '016'], 'attack the closeout / closeouts and footwork'),
 'L14': (['004'], 'pick-and-roll coverages: drop, switch, hedge'),
 'L15': (['003', '034', '044'], 'Spain pick-and-roll, short roll'),
 'L17': (['027', '022'], 'curl/straight/flare reads off screens'),
 'L18': (['030', '037'], 'chained screens: stagger, elevator'),
 'L19': (['016'], 'contain and close out'),
 'L20': (['009'], 'help defence and rotations'),
 'L21': (['038'], 'transition defence'),
}
def srt_end(p):
    t = re.findall(r'--> (\d+):(\d+):(\d+)[,.](\d+)', open(p, encoding='utf-8', errors='ignore').read())
    if not t: return None
    h, m, s, ms = map(int, t[-1]); return round(h*3600 + m*60 + s + ms/1000, 1)
rows = []
for d in sorted(glob.glob(os.path.join(R, 'e2al-*'))):
    nid = os.path.basename(d)[5:]
    mp4 = sorted(glob.glob(os.path.join(d, '*.mp4')))
    srt = sorted(glob.glob(os.path.join(d, '*.srt')))
    rec = {'id': f'E2AL-{nid}', 'folder': os.path.basename(d), 'n_mp4': len(mp4)}
    if mp4:
        f = os.path.basename(mp4[0]); rec['file'] = f
        m = re.match(r'E2AL-\d+_(.+?)_16x9_1080p_master(?:_(V\d+))?\.mp4', f)
        rec['title'] = m.group(1).replace('-', ' ') if m else f
        rec['version'] = (m.group(2) if m and m.group(2) else 'V1 or in-place')
        ptr = open(mp4[0], 'rb').read(400).decode('utf-8', 'ignore')
        oid = re.search(r'oid sha256:([0-9a-f]{64})', ptr); sz = re.search(r'size (\d+)', ptr)
        rec['sha256'] = oid.group(1) if oid else 'pending (not an LFS pointer)'
        rec['size_mb'] = round(int(sz.group(1)) / 1e6, 1) if sz else None
    rec['srt'] = bool(srt); rec['duration_s_from_srt'] = srt_end(srt[0]) if srt else None
    rec['qc_file'] = os.path.exists(os.path.join(d, 'QC.md')); rec['sha_file'] = os.path.exists(os.path.join(d, 'SHA256SUMS.txt'))
    rec['last_commit'] = subprocess.run(['git', 'log', '-1', '--format=%h %cs', '--', os.path.basename(d)], cwd=R, capture_output=True, text=True).stdout.strip()
    rec['web_lessons'] = [l for l, (ids, _) in MAP.items() if nid in ids]
    rec['published'] = 'no (memory: nothing published)'
    rec['owner_final_signoff'] = 'not recorded'
    rows.append(rec)
doc = {'schema': 'e2a.lab.learn_manifest/v1', 'repo': 'e2abasketball-droid/e2a-learn-masters',
       'repo_head': subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=R, capture_output=True, text=True).stdout.strip(),
       'masters': rows, 'web_mapping_proposal': {k: {'masters': [f'E2AL-{i}' for i in v[0]], 'why': v[1]} for k, v in MAP.items()}}
json.dump(doc, open(OUT + '.json', 'w'), indent=1)
md = ['# E2A Learn: manifiesto de másteres (Lab E1)', '', f"Repo {doc['repo']} @ {doc['repo_head']}. Hash y tamaño del puntero LFS (sha256 del archivo real). "
      'Duración = fin del último subtítulo (aproximada, no medida con ffprobe). Nada publicado; firma final del propietario no registrada.', '',
      '| ID | título | versión | MB | dur. SRT (s) | SRT | QC | sha256 | lecciones web (propuesta) |', '|---|---|---|---|---|---|---|---|---|']
for r in rows:
    md.append(f"| {r['id']} | {r.get('title','-')} | {r.get('version','-')} | {r.get('size_mb','-')} | {r['duration_s_from_srt'] or '-'} | {'sí' if r['srt'] else 'no'} | {'sí' if r['qc_file'] else '-'} | {r.get('sha256','-')[:12]} | {', '.join(r['web_lessons']) or '-'} |")
md += ['', '## Correspondencia propuesta curso web (L01-L24) ↔ másteres', '', 'Por tema, sin suponer 1:1. Requiere revisión de E2A.', '',
       '| lección | másteres candidatos | motivo |', '|---|---|---|']
md += [f"| {k} | {', '.join(v['masters'])} | {v['why']} |" for k, v in doc['web_mapping_proposal'].items()]
open(OUT + '.md', 'w').write('\n'.join(md) + '\n')
print(len(rows), 'masters;', sum(r['n_mp4'] == 1 for r in rows), 'with exactly 1 mp4;', sum(r['srt'] for r in rows), 'with SRT')
