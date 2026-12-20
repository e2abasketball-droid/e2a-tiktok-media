#!/usr/bin/env python3
"""E2A Lab S2 studio3 (6.4): PRODUCTION COST ESTIMATOR (internal planning tool, NOT an offer).

Estimates production time, tool costs, render time, customisation, revisions, versions, an indicative price and the margin
for a job. Every number carries a tag:
  MEASURED    read at run time from a repo document (file + line quoted), e.g. s/frame of a real Lab render
  ASSUMPTION  from the editable config tools/lab/studio/cost_assumptions.json (or --config)
  DERIVED     arithmetic on the two above (the formula is written next to it)
If a measured figure can no longer be found in its source document the estimator FAILS (exit 2) instead of guessing.

  python3 -I tools/lab/studio/cost_estimator.py job.json [--config cost_assumptions.json] [--json out.json] [--md out.md]
job.json: {"name": "...", "deliverables": [{"type": "tactical_reel", "duration_s": 35, "count": 4, "renderer": "brand3d"}, ...],
           "customisation": "none|identity|identity_plus_plays", "revisions": 2, "versions": 2, "narration": true}
renderer: brand3d (premium LabBrand3D look) | vi3d (VILab3D) | 2d (MG / cards). Default from config renderer_map.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DEFAULT_CONFIG = os.path.join(HERE, 'cost_assumptions.json')
FPS = 30
DISCLAIMER = ('INTERNAL INDICATIVE ESTIMATE · Lab prototype · not an offer, quote or price list for any real client · '
              'assumptions are editable and unvalidated')

# (key, file, regex, group -> float, unit, what). The regex must match exactly one line of the file.
MEASURE_SPECS = [
    ('spf_brand3d', 'docs/innovation-lab/factory/AUDIT.md', r'^\| P1 horns two reads \(LabBrand3D.*?\| ([\d.]+) s \((\d+) fr\) \| ([\d.]+) \|', 3,
     's/frame', 'LabBrand3D premium render under lock, P1 (180 frames, concurrency 2)'),
    ('spf_vi3d_p2', 'docs/innovation-lab/factory/AUDIT.md', r'^\| P2 low man / split \(VILab3D.*?\| ([\d.]+) s \((\d+) fr\) \| ([\d.]+) \|', 3,
     's/frame', 'VILab3D render, P2 (151 frames)'),
    ('spf_vi3d_p3', 'docs/innovation-lab/factory/AUDIT.md', r'^\| P3 one more dribble \(VILab3D.*?\| ([\d.]+) s \((\d+) fr\) \| ([\d.]+) \|', 3,
     's/frame', 'VILab3D render, P3 (139 frames)'),
    ('spf_vi3d_bench_c1', 'docs/innovation-lab/research/C-render-benchmark.md', r'^\| concurrency 1, swangle, jpeg \(default q80\) \| [\d.]+ \| ([\d.]+) \|', 1,
     's/frame', 'VILab3D benchmark, concurrency 1, wall s/frame (pass 2)'),
    ('spf_vi3d_pb2v', 'docs/innovation-lab/playbook/PB2V.md', r'render under lock \(180 frames, VILab3D, ([\d.]+) s/frame\)', 1,
     's/frame', 'pb2v candidate render (180 frames)'),
    ('mg2d_render_s', 'docs/innovation-lab/factory/AUDIT.md', r'2 x 78-frame 2D clips: ([\d.]+) s of render', 1,
     's per 156 frames', 'two 78-frame 2D MG clips'),
    ('cover_still_s', 'docs/innovation-lab/factory/AUDIT.md', r'cover still ([\d.]+) s after', 1, 's', 'one cover still'),
    ('bundle_s', 'docs/innovation-lab/research/C-render-benchmark.md', r'bundle ([\d.]+) s, outside the timings', 1, 's', 'Remotion bundle'),
    ('render_overhead_s', 'docs/innovation-lab/research/C-render-benchmark.md', r'Fixed overhead per render ~(\d+)-(\d+) s', 2,
     's', 'fixed overhead per render (upper bound)'),
    ('prep_p1_s', 'docs/innovation-lab/factory/AUDIT.md', r'^\| P1 horns two reads \(LabBrand3D, lab brand\) \| ([\d.]+) s \|', 1,
     's', 'factory gates before render, P1'),
]


def load_measured(repo=REPO, specs=MEASURE_SPECS):
    out, missing = {}, []
    for key, rel, rx, grp, unit, what in specs:
        path = os.path.join(repo, rel)
        hits = []
        if os.path.exists(path):
            for i, line in enumerate(open(path, encoding='utf-8'), 1):
                m = re.search(rx, line)
                if m:
                    hits.append((i, m))
        if len(hits) != 1:
            missing.append(f'{key}: {len(hits)} matches in {rel}')
            continue
        i, m = hits[0]
        out[key] = {'value': float(m.group(grp)), 'unit': unit, 'tag': 'MEASURED', 'source': f'{rel}:{i}', 'what': what}
    if missing:
        raise LookupError('measured figures not found (docs changed?): ' + '; '.join(missing))
    # 2D s/frame from the MG measurement
    mg = out['mg2d_render_s']
    out['spf_2d'] = {'value': round(mg['value'] / 156, 4), 'unit': 's/frame', 'tag': 'DERIVED', 'source': mg['source'],
                     'what': 'mg2d_render_s / 156 frames'}
    vi = [out[k]['value'] for k in ('spf_vi3d_p2', 'spf_vi3d_p3', 'spf_vi3d_bench_c1', 'spf_vi3d_pb2v')]
    out['spf_vi3d'] = {'value': round(max(vi), 3), 'unit': 's/frame', 'tag': 'DERIVED',
                       'source': ', '.join(out[k]['source'] for k in ('spf_vi3d_p2', 'spf_vi3d_p3', 'spf_vi3d_bench_c1', 'spf_vi3d_pb2v')),
                       'what': f'max of the 4 measured VILab3D figures {vi} (conservative)'}
    return out


def A(cfg, *path):
    v = cfg
    for p in path:
        v = v[p]
    return {'value': v, 'tag': 'ASSUMPTION', 'source': 'config:' + '.'.join(path)}


def D(value, formula, unit=''):
    return {'value': round(value, 3), 'tag': 'DERIVED', 'source': formula, 'unit': unit}


def estimate(job, cfg, measured):
    lines = []   # (section, label, item)

    def add(section, label, item):
        lines.append({'section': section, 'label': label, **item})
        return item['value']

    rev = int(job.get('revisions', 1)); ver = max(1, int(job.get('versions', 1)))
    narration = bool(job.get('narration', True))
    cust = job.get('customisation', 'none')
    if cust not in cfg['customisation_levels']:
        raise ValueError(f'unknown customisation {cust!r}')
    load = add('render', 'machine load factor (shared CPU)', A(cfg, 'machine_load_factor'))
    overhead = measured['render_overhead_s']['value'] + measured['bundle_s']['value']
    add('render', 'fixed overhead per render (bundle + browser)', D(overhead, f"render_overhead_s {measured['render_overhead_s']['source']} + bundle_s {measured['bundle_s']['source']}", 's'))
    total_render_s = 0.0
    n_reels = 0
    n_deliv = 0
    narr_min = 0.0
    hh = cfg['human_hours']
    for d in job['deliverables']:
        typ = d['type']; cnt = int(d.get('count', 1)); dur = float(d['duration_s'])
        rend = d.get('renderer') or cfg['renderer_map'].get(typ, 'vi3d')
        spf = measured[{'brand3d': 'spf_brand3d', 'vi3d': 'spf_vi3d', '2d': 'spf_2d'}[rend]]
        frames = dur * FPS
        one = frames * spf['value'] * load + overhead
        add('render', f'{typ} x{cnt}: frames per video', D(frames, f'{dur} s x {FPS} fps', 'frames'))
        add('render', f'{typ}: s/frame ({rend})', {k: spf[k] for k in ('value', 'tag', 'source')})
        add('render', f'{typ}: render per video', D(one, 'frames x s/frame x load + overhead', 's'))
        rr = add('render', f'{typ}: re-render share per revision round', A(cfg, 'rerender_fraction_per_revision'))
        tot = one * cnt * ver * (1 + rev * rr) + measured['cover_still_s']['value'] * cnt * ver
        add('render', f'{typ}: total render (versions, revisions, covers)', D(tot, f'per video x {cnt} x {ver} versions x (1 + {rev} x {rr}) + cover still {measured["cover_still_s"]["source"]}', 's'))
        total_render_s += tot
        n_deliv += cnt
        if typ in ('tactical_reel', 'education_lesson', 'tactical_animation'):
            n_reels += cnt
            if narration and typ != 'tactical_animation':
                narr_min += dur / 60 * cnt
    render_h = add('summary', 'render time total', D(total_render_s / 3600, 'sum of render totals / 3600', 'h'))
    # human time
    per_reel = sum(hh[k] for k in ('script_per_reel', 'coach_review_per_reel', 'edit_and_qc_per_reel')) + (hh['audio_mix_per_reel'] if narration else 0)
    add('labour', 'per reel: script + coach review + edit/QC (+ audio mix)', {'value': per_reel, 'tag': 'ASSUMPTION', 'source': 'config:human_hours.*_per_reel'})
    hours = per_reel * n_reels
    hours += add('labour', 'packaging per deliverable', A(cfg, 'human_hours', 'packaging_per_deliverable')) * n_deliv * ver
    lvl = cfg['customisation_levels'][cust]
    if lvl.get('identity_setup'):
        hours += add('labour', 'identity setup (once, club_identity.py + review)', A(cfg, 'human_hours', 'identity_setup_once'))
    cp = lvl.get('custom_plays', 0) + lvl.get('custom_plays_per_reel', 0) * n_reels
    if cp:
        hours += add('labour', f'custom plays from boards x{cp}', A(cfg, 'human_hours', 'custom_play_from_board')) * cp
    hours += add('labour', f'revision rounds x{rev} per deliverable', A(cfg, 'human_hours', 'revision_round_per_deliverable')) * rev * n_deliv
    if ver > 1:
        hours += add('labour', f'version adaptation x{ver - 1}', A(cfg, 'human_hours', 'version_adaptation_per_deliverable')) * (ver - 1) * n_deliv
    hours += add('labour', 'client management (once)', A(cfg, 'human_hours', 'client_management_once'))
    add('summary', 'human hours total', D(hours, 'sum of labour lines', 'h'))
    rate = add('cost', 'hourly rate', A(cfg, 'hourly_rate'))
    labour_cost = add('cost', 'labour cost', D(hours * rate, 'hours x rate', cfg['currency']))
    rhc = add('cost', 'render hour cost (compute)', A(cfg, 'render_hour_cost'))
    render_cost = add('cost', 'render cost', D(render_h * rhc, 'render h x cost/h', cfg['currency']))
    npm = add('cost', 'narration cost per minute (TTS credits)', A(cfg, 'narration_cost_per_minute'))
    # one take per video (owner rule): versions and trials reuse the take, revisions do not regenerate it
    narr_cost = add('cost', 'narration cost (one take per video, versions reuse it)', D(narr_min * npm, f'{narr_min:.2f} min x cost/min', cfg['currency']))
    music = add('cost', 'music per reel', A(cfg, 'music_cost_per_reel')) * n_reels
    tool_cost = narr_cost + render_cost + music
    total_cost = add('summary', 'total cost', D(labour_cost + tool_cost, 'labour + render + narration + music', cfg['currency']))
    m = add('price', 'margin target', A(cfg, 'margin_target'))
    if not 0 <= m < 1:
        raise ValueError('margin_target must be in [0, 1)')
    price = add('price', 'indicative price (internal)', D(total_cost / (1 - m), 'total cost / (1 - margin)', cfg['currency']))
    add('price', 'margin amount', D(price - total_cost, 'price - cost', cfg['currency']))
    wall_days = add('summary', 'calendar estimate (6 productive h/day, render in parallel)', D(max(hours / 6, render_h / 20), 'max(hours / 6, render h / 20)', 'days'))
    return {'name': job.get('name', 'job'), 'disclaimer': DISCLAIMER, 'currency': cfg['currency'],
            'totals': {'human_hours': round(hours, 2), 'render_hours': round(render_h, 3), 'tool_cost': round(tool_cost, 2),
                       'total_cost': round(total_cost, 2), 'indicative_price': round(price, 2), 'margin': m, 'calendar_days': round(wall_days, 2)},
            'lines': lines, 'measured': measured}


def to_md(E):
    L = [f"# Production estimate: {E['name']}", '', f"**{E['disclaimer']}**", '',
         '| total | value |', '|---|---|'] + [f'| {k} | {v} |' for k, v in E['totals'].items()]
    L += ['', '| section | item | value | tag | source |', '|---|---|---|---|---|']
    L += [f"| {l['section']} | {l['label']} | {l['value']} {l.get('unit', '')} | {l['tag']} | {l['source']} |" for l in E['lines']]
    return '\n'.join(L) + '\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('job'); ap.add_argument('--config', default=DEFAULT_CONFIG); ap.add_argument('--json'); ap.add_argument('--md')
    a = ap.parse_args(argv)
    try:
        E = estimate(json.load(open(a.job)), json.load(open(a.config)), load_measured())
    except (LookupError, ValueError, KeyError) as e:
        print('ERROR', e, file=sys.stderr)
        return 2
    if a.json:
        json.dump(E, open(a.json, 'w'), indent=1)
    if a.md:
        open(a.md, 'w').write(to_md(E))
    t = E['totals']
    print(f"{E['name']}: {t['human_hours']} h human, {t['render_hours']} h render, cost {t['total_cost']} {E['currency']}, "
          f"indicative {t['indicative_price']} {E['currency']} (margin {t['margin']:.0%}) · {E['disclaimer'][:40]}...")
    return 0


if __name__ == '__main__':
    sys.exit(main())
