#!/usr/bin/env python3
"""E2A Learn QA V3 batch: scan every episode props, write per-video reports + aggregate CSV/JSON with severity,
confidence, verdict, class, evidence and master timestamps. DETECTS, NEVER EDITS.

  cd template
  python3 learn/tools/learn_qa_batch.py --props-dir /tmp/learnreg/props_cur --episodes learn/episodes \
      --out ../docs/e2a-learn/qa --full-json /tmp/learn_qa_v3_full.json

Per video:  <out>/E2AL-NNN.md         (warn+ table with class, info counts by code)
Aggregate:  <out>/_ALL_FINDINGS.csv   (warn+error of all videos, V3, with class)
            <out>/_ALL_FINDINGS.json  (same rows + per-video meta and info counts)
Full:       --full-json               (every finding incl. info: input of the dashboard)
Script:     <episodes>/E2AL-NNN/script.json when present (S-PHRASE-DUP: written repetition vs restarted take)
"""
import argparse, csv, glob, json, os, sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import learn_qa as Q  # noqa: E402
from learn_qa_classify import CLASSES, auto_class  # noqa: E402

FIELDS = ['episode', 't0', 't1', 'tc', 'cat', 'code', 'severity', 'confidence', 'judge', 'verdict', 'class', 'who', 'shot',
          'play', 'evidence']


def evidence(f):
    return f['msg']


def scan_one(props_path, ep, episodes):
    props = json.load(open(props_path))
    sp = os.path.join(episodes, ep, 'script.json') if episodes else None
    script = Q.script_text(sp) if sp and os.path.exists(sp) else None
    meta, fs = Q.scan(props, ep, script)
    meta['script'] = bool(script)
    for f in fs:
        f['class'] = auto_class(f)
        f['episode'] = ep
        f['tc'] = Q.mmss(f['t0'])
    return meta, fs, props


def report_md(meta, fs, title=''):
    warn = [f for f in fs if f['severity'] != 'info']
    info = Counter(f['code'] for f in fs if f['severity'] == 'info')
    cc = Counter(f['class'] for f in warn)
    L = [f"# QA automático E2A Learn V3: {meta['episode']}", '',
         f"{title + ' · ' if title else ''}Duración {Q.mmss(meta['duration'])} · {meta['shots']} planos · {meta['plays']} jugadas · "
         f"guion {'comparado' if meta.get('script') else 'no disponible'} · scanner `learn_qa.py` V3 (`QA_SCANNER.md`).", '',
         f"**{len(warn)} avisos warn+error** (apariciones en pantalla; una repetición vuelve a mostrar el mismo problema) · "
         f"{sum(info.values())} notas info (contexto, no se cuentan como fallos) · {meta['hidden_play_findings']} avisos en partes de jugada que no se ven.", '',
         '| Clase | Avisos |', '|---|---|']
    L += [f'| {c} | {cc.get(c, 0)} |' for c in CLASSES]
    L += ['', 'Clases: ver `learn_qa_classify.py`. La QA automática no es la aprobación del propietario; "requires coach review" y '
          '"requires human audio review" no son fallos confirmados.', '']
    if warn:
        L += ['| Tiempo máster | Cat | Código | Sev | Conf | Juez | Clase | Quién | Plano | Evidencia |', '|---|---|---|---|---|---|---|---|---|---|']
        for f in warn:
            L.append(f"| {Q.mmss(f['t0'])}–{Q.mmss(f['t1'])} | {f['cat']} | {f['code']} | {f['severity']} | {f['confidence']} | {f['judge']} | "
                     f"**{f['class']}** | {f['who']} | {f['shot']} | {f['msg'].replace('|', '/')} |")
    else:
        L.append('_Sin avisos warn+error._')
    if info:
        L += ['', '### Notas info por código', '', ', '.join(f'`{k}` {v}' for k, v in sorted(info.items()))]
    L += ['', 'No cubierto aquí: piernas/pies 3D (`leg_audit33.mts`), sujeción del balón (`ballgrip_audit.mts`), contacto 3D '
          '(`ball_contact_audit.mts`), audio real (escucha + STT).']
    return '\n'.join(L) + '\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--props-dir', required=True)
    ap.add_argument('--episodes', default='')
    ap.add_argument('--out', required=True)
    ap.add_argument('--full-json')
    ap.add_argument('--registry', help='E2A_LEARN_REGISTRY.json (titles/versions in the reports)')
    a = ap.parse_args()
    reg = {}
    if a.registry and os.path.exists(a.registry):
        r = json.load(open(a.registry))
        for e in (r.get('episodes', r) if isinstance(r, dict) else r):
            if isinstance(e, dict) and e.get('id'):
                reg[e['id']] = e
    rows, full, metas = [], [], {}
    for path in sorted(glob.glob(os.path.join(a.props_dir, '*.json'))):
        n = os.path.basename(path)[:-5]
        if not n.isdigit():
            continue
        ep = f'E2AL-{int(n):03d}'
        meta, fs, props = scan_one(path, ep, a.episodes)
        e = reg.get(ep, {})
        title = ' · '.join(x for x in (e.get('title', ''), e.get('version', '')) if x)
        open(os.path.join(a.out, f'{ep}.md'), 'w').write(report_md(meta, fs, title))
        info = Counter(f['code'] for f in fs if f['severity'] == 'info')
        metas[ep] = dict(meta, title=e.get('title', ''), version=e.get('version', ''), info_counts=dict(info))
        for f in fs:
            row = {k: f.get(k, '') for k in FIELDS}
            row['evidence'] = evidence(f)
            row['taught'] = bool(f.get('taught'))
            full.append(row)
            if f['severity'] != 'info':
                rows.append(row)
    with open(os.path.join(a.out, '_ALL_FINDINGS.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)
    agg = dict(scanner='learn_qa V3', classes=CLASSES, n_videos=len(metas), n_warn=len(rows),
               by_class=dict(Counter(r['class'] for r in rows)), by_code=dict(Counter(r['code'] for r in rows)),
               videos=metas, findings=rows)
    json.dump(agg, open(os.path.join(a.out, '_ALL_FINDINGS.json'), 'w'), indent=1, ensure_ascii=False)
    if a.full_json:
        json.dump(dict(agg, findings=full), open(a.full_json, 'w'), ensure_ascii=False)
    print(f'[learn_qa_batch] {len(metas)} videos · {len(rows)} warn+ · {len(full)} total')
    print(' by class:', dict(Counter(r['class'] for r in rows)))
    print(' by code :', dict(Counter(r['code'] for r in rows)))


if __name__ == '__main__':
    main()
