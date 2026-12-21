#!/usr/bin/env python3
"""Turn ONE E2A Learn lesson (props JSON with words + chapters) into a complete educational unit (V005, PROJECT 11).

  python3 tools/learn_unit/build_unit.py --props /tmp/learnreg/props_latest/012.json --id E2AL-012 \
      --video /mnt/project-files/.../master_V4.mp4 --out docs/e2a-learn/automation/units

Writes <out>/<ID>/unit.json (schema e2a.learn.unit/v1), UNIT.md and diagrams/*.svg:
  summary            per chapter, extractive: the narration sentences of that chapter + its on-screen points/captions
  key_concepts       concept ids (docs/e2a-learn/content/concepts.json [+ academy concepts]) that list this episode
  glossary           glossary terms said in the narration or linked to the episode
  examples           one per chapter: the play shown, master time, what happens (from play data)
  diagrams           static SVG per example, computed from the play (court_svg look, E2A brand)
  questions          contract-3 shape; FACT questions (who passes / shoots / rotates in the clip) are generated from play
                     data = AUTO_VALIDATED against the animation; MISTAKE questions use the video's own captions and are
                     COACH_REVIEW (tactical interpretation)
  common_mistakes    the video's MISTAKE #N verdicts with the caption shown with them
  conclusions        the summary card items / final chapter narration
  related_lessons    academy.json / catalog.json when available, else concept overlap
  catalog_item       contract-2 item (publication_status UNPUBLISHED)
Nothing is invented: every text is copied from the props (narration, captions, cards) or computed from the play data.
Tactical correctness is NOT judged here: status of every unit = PENDING_HUMAN_REVIEW.
"""
import argparse, datetime, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import diagram as D  # noqa: E402

CONTENT = os.path.join(ROOT, 'docs', 'e2a-learn', 'content')
ACADEMY_DIRS = [os.path.join(ROOT, 'docs', 'e2a-learn', 'academy')]


def mmss(t):
    return f'{int(t // 60)}:{int(t % 60):02d}'


def jload(p, default=None):
    try:
        return json.load(open(p))
    except (OSError, ValueError):
        return default


def academy(academy_dir=None):
    for d in ([academy_dir] if academy_dir else []) + ACADEMY_DIRS:
        a = jload(os.path.join(d, 'academy.json'))
        if a:
            return a, jload(os.path.join(d, 'catalog.json'), {'items': []}), jload(os.path.join(d, 'academy_concepts.json'), {'concepts': []}), d
    return None, {'items': []}, {'concepts': []}, None


# ------------------------------------------------------------------------------------------------ text
def sentences(words, t0, t1):
    ws = [w for w in words if t0 <= w['start'] < t1 and not re.fullmatch(r'\[.*\]', w['text'].strip())]
    text = re.sub(r'\s+', ' ', ' '.join(w['text'].strip() for w in ws)).strip()
    text = re.sub(r'\[[^\]]*\]\s*', '', text)
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if len(s.strip()) > 2]


SMALL = {'a', 'an', 'and', 'the', 'of', 'to', 'in', 'on', 'vs', 'vs.', 'or', 'for', 'into', 'behind', 'with'}


def nice(t):
    if not t.isupper():
        return t
    ws = t.lower().split()
    return ' '.join(w if (i and w in SMALL) else (w[:1].upper() + w[1:]) for i, w in enumerate(ws))


def chapters(props):
    L = props.get('learn', [])
    ch = sorted([x for x in L if x.get('type') == 'chapter'], key=lambda x: x['from'])
    words = props['episode'].get('words', [])
    end = max([w['end'] for w in words] + [x.get('to', 0) for x in L] + [0])
    out = []
    for i, c in enumerate(ch):
        t1 = ch[i + 1]['from'] if i + 1 < len(ch) else end
        out.append(dict(n=c.get('n', i + 1), title=nice(c['title']),
                        title_raw=c['title'], t0=round(c['from'], 2), t1=round(t1, 2)))
    if ch and ch[0]['from'] > 3:
        out.insert(0, dict(n=0, title='Introduction', title_raw='INTRO', t0=0.0, t1=round(ch[0]['from'], 2)))
    return out


def on_screen(props, t0, t1):
    out = []
    for x in props.get('learn', []):
        if not (t0 <= x.get('from', -1) < t1):
            continue
        if x.get('type') == 'caption' and x.get('text'):
            out.append(x['text'] + (f' ({x["sub"]})' if x.get('sub') else ''))
        elif x.get('type') == 'point':
            out.append((x.get('heading', '') + ': ' + ', '.join(i['text'] for i in x.get('items', []))).strip(': '))
    return out


# ------------------------------------------------------------------------------------------------ plays
def shots_in(props, t0, t1):
    out = []
    for s in props['episode'].get('shots', []):
        rm = s.get('remap') or []
        if not rm or not (t0 <= s['at'] < t1):
            continue
        pts = [p for _, p in rm]
        out.append(dict(shot=s['id'], play=s.get('play'), at=s['at'], pt0=min(pts), pt1=max(pts), span=max(pts) - min(pts)))
    return out


def label(pid):
    return pid[1:] if pid.startswith('O') else pid


def describe(facts):
    bits = []
    for a, b, _ in facts['passes'][:3]:
        bits.append(f'{label(a)} passes to {label(b)}')
    for p, _, d in facts['dribbles'][:2]:
        bits.append(f'{label(p)} dribbles {d} m')
    for p, d in sorted(facts['cuts'], key=lambda c: -c[1])[:2]:
        bits.append(f'{label(p)} moves {d} m without the ball')
    for p, tgt, _ in facts['screens'][:2]:
        bits.append(f'{label(p)} screens' + (f' for {label(tgt)}' if tgt else ''))
    for p, d in sorted(facts['rotations'], key=lambda c: -c[1])[:2]:
        bits.append(f'{p} rotates {d} m')
    for p, _, k in facts['shots'][:1]:
        bits.append(f'{label(p)} finishes ({k})')
    return '; '.join(bits) or 'set-up / positions only'


def examples_and_diagrams(props, chs, eid, outdir, video_name):
    plays = props['episode'].get('plays', {})
    ex, seen = [], set()
    verdicts = [x for x in props.get('learn', []) if x.get('type') == 'verdict']
    for c in chs:
        cand = [s for s in shots_in(props, c['t0'], c['t1']) if s['play'] in plays and s['span'] >= 0.5]
        fresh = [s for s in cand if s['play'] not in seen]      # one diagram per play; a reused play only if the chapter has nothing else
        cand = fresh or [s for s in cand if (s['play'], round(s['pt0'])) not in seen]
        if not cand:
            continue
        s = max(cand, key=lambda s: (s['span'], -s['at']))
        seen.add(s['play'])
        seen.add((s['play'], round(s['pt0'])))
        pl = plays[s['play']]
        verdict = next((v for v in verdicts if v['from'] - 0.5 <= s['at'] <= v['to'] + 0.5), None)
        spec, facts = D.spec_from_play(pl, f'{eid} · {c["title"]}', t_end=s['pt1'], t0=s['pt0'])
        fn = f'{eid}_ex{len(ex) + 1:02d}_{re.sub(r"[^a-z0-9]+", "-", s["play"].lower())}.svg'
        foot = f'Play "{s["play"]}" {s["pt0"]:.1f}-{s["pt1"]:.1f} s · shown at {mmss(s["at"])} of the {eid} master · computed from play data · REVIEW_REQUIRED (coach)'
        open(os.path.join(outdir, 'diagrams', fn), 'w').write(D.render(spec, foot))
        ex.append(dict(id=f'{eid}-EX{len(ex) + 1:02d}', chapter=c['title'], master_time=mmss(s['at']), master_t=round(s['at'], 2),
                       play=s['play'], play_window=[round(s['pt0'], 2), round(s['pt1'], 2)], full_court=spec['full'],
                       verdict=verdict['label'] if verdict else None, what_happens=describe(facts),
                       diagram=f'diagrams/{fn}', facts={k: v for k, v in facts.items() if v}))
    return ex


# ------------------------------------------------------------------------------------------------ questions
def options(correct, pool, n=3):
    others = [p for p in dict.fromkeys(pool) if p != correct][:n - 1]
    if len(others) < n - 1:
        return None
    opts = sorted([correct] + others)
    return [dict(id=chr(97 + i), text=o, correct=(o == correct), why='Shown in the animation at this moment.' if o == correct else
                 'Not what the play data shows for this clip.') for i, o in enumerate(opts)]


def fact_questions(eid, ex, level, concepts):
    qs = []
    for e in ex:
        f = e['facts']
        attackers = sorted({label(p) for p in [x[0] for x in f.get('passes', [])] + [x[1] for x in f.get('passes', [])] + [x[0] for x in f.get('cuts', [])] + [x[0] for x in f.get('shots', [])]})
        attackers = attackers + [str(i) for i in range(1, 6) if str(i) not in attackers]
        stem, correct, pool = None, None, attackers
        if f.get('shots'):
            stem, correct = 'In this clip, which attacker finishes the play?', label(f['shots'][0][0])
        elif f.get('passes'):
            rcv = f['passes'][0][1]
            stem, correct = 'In this clip, who receives the first pass?', label(rcv)
            if rcv.startswith('X'):
                pool = [f'X{i}' for i in range(1, 6)]
        elif f.get('rotations'):
            r = max(f['rotations'], key=lambda r: r[1])
            stem, correct = 'In this clip, which defender covers the most ground to rotate?', r[0]
            pool = [x[0] for x in sorted(f['rotations'], key=lambda r: -r[1])] + [f'X{i}' for i in range(1, 6)]
        if not stem:
            continue
        opts = options(correct, pool)
        if not opts:
            continue
        qs.append(dict(id=f'Q-UNIT-{eid}-{e["id"][-4:]}', level=level, concepts=concepts[:2], competency=None, difficulty=2,
                       lessons=[eid], type='diagram', stem=stem, context=f'{e["chapter"]} · {eid} at {e["master_time"]}',
                       media=dict(kind='svg', ref=e['diagram']), options=opts,
                       explanation=f'Play data for this clip: {e["what_happens"]}.',
                       source=f'{eid} master {e["master_time"]} (play "{e["play"]}" {e["play_window"][0]}-{e["play_window"][1]} s)',
                       review='AUTO_VALIDATED', review_note='Answer computed from the play data shown in the video; the teaching value of the question still needs a coach look.'))
    return qs


def mistake_questions(eid, mistakes, level, concepts):
    qs, texts = [], [m['shown_text'] for m in mistakes if m.get('shown_text')]
    for m in mistakes:
        if not m.get('shown_text'):
            continue
        i = texts.index(m['shown_text'])
        opts = options(m['shown_text'], texts[i + 1:] + texts[:i])
        if not opts:
            continue
        for o in opts:
            o['why'] = 'Caption shown with this mistake in the video.' if o['correct'] else 'This caption belongs to another mistake of the lesson.'
        qs.append(dict(id=f'Q-UNIT-{eid}-M{m["n"]:02d}', level=level, concepts=concepts[:2], competency=None, difficulty=3,
                       lessons=[eid], type='error_spot', stem=f'{m["label"]} ({m["master_time"]}): what goes wrong?',
                       context=m.get('chapter') or '', media=dict(kind='none', ref=None), options=opts,
                       explanation=m.get('fix_text') or 'See THE RIGHT WAY right after it in the video.',
                       source=f'{eid} master {m["master_time"]}', review='COACH_REVIEW',
                       review_note='Options are the video\'s own captions; a coach must confirm the wording teaches the mistake clearly.'))
    return qs


def common_mistakes(props, chs):
    L = props.get('learn', [])
    caps = [x for x in L if x.get('type') == 'caption']
    ver = sorted([x for x in L if x.get('type') == 'verdict'], key=lambda x: x['from'])
    out, n = [], 0
    for i, v in enumerate(ver):
        if v.get('kind') != 'mistake':
            continue
        n += 1
        nxt = ver[i + 1] if i + 1 < len(ver) else None
        win_end = nxt['from'] if nxt else v['to'] + 6
        near = [c for c in caps if v['from'] - 0.3 <= c['from'] < win_end]
        shown = min(near, key=lambda c: abs(c['from'] - v['from']))['text'] if near else None
        fix = None
        if nxt and nxt.get('kind') == 'correct':
            nn = ver[i + 2]['from'] if i + 2 < len(ver) else nxt['to'] + 6
            near = [c for c in caps if nxt['from'] - 0.3 <= c['from'] < nn]
            fix = min(near, key=lambda c: abs(c['from'] - nxt['from']))['text'] if near else None
        ch = next((c['title'] for c in chs if c['t0'] <= v['from'] < c['t1']), None)
        out.append(dict(n=n, label=v.get('label', f'MISTAKE #{n}'), master_time=mmss(v['from']), chapter=ch, shown_text=shown,
                        right_way=bool(nxt and nxt.get('kind') == 'correct'), fix_text=fix))
    return out


# ------------------------------------------------------------------------------------------------ build
def build(props, eid, outdir, video=None, academy_dir=None, srt=None):
    os.makedirs(os.path.join(outdir, 'diagrams'), exist_ok=True)
    ep = props['episode']
    words = ep.get('words', [])
    chs = chapters(props)
    acad, cat, acon, adir = academy(academy_dir)
    reg = {r['id']: r for r in jload(os.path.join(ROOT, 'docs', 'e2a-learn', 'E2A_LEARN_REGISTRY.json'), [])}
    title = next((i['title'] for i in cat.get('items', []) if i['id'] == eid), None) or reg.get(eid, {}).get('title') or ep.get('title') or eid
    a_lesson = next((l for l in (acad or {}).get('lessons', []) if l['id'] == eid), None)
    a_item = next((i for i in cat.get('items', []) if i['id'] == eid), None)
    cons = jload(os.path.join(CONTENT, 'concepts.json'), {'concepts': []})['concepts'] + acon.get('concepts', [])
    key = [c for c in cons if eid in c.get('episodes', []) + c.get('lessons', [])]
    ids = list(dict.fromkeys((a_lesson or {}).get('concepts', []) + [c['id'] for c in key]))
    cmap = {c['id']: c for c in cons}
    level = (a_lesson or {}).get('level')
    full_text = ' '.join(w['text'] for w in words).lower()
    gl = jload(os.path.join(CONTENT, 'glossary.json'), {'terms': []})['terms']
    glossary = [dict(id=g['id'], term=g['term'], definition=g['definition'], status=g.get('status'),
                     evidence='said in narration' if re.search(r'\b' + re.escape(g['term'].lower()) + r's?\b', full_text) else 'linked to episode')
                for g in gl if eid in g.get('episodes', []) or re.search(r'\b' + re.escape(g['term'].lower()) + r's?\b', full_text)]
    summary = []
    for c in chs:
        s = sentences(words, c['t0'], c['t1'])
        summary.append(dict(chapter=c['title'], t=mmss(c['t0']), key_sentences=s[:3], on_screen=on_screen(props, c['t0'], c['t1'])[:6]))
    vname = os.path.basename(video) if video else f'{eid} master'
    ex = examples_and_diagrams(props, chs, eid, outdir, vname)
    mist = common_mistakes(props, chs)
    sm = next((x for x in props.get('learn', []) if x.get('type') == 'summary'), None)
    conclusions = [i['text'] if isinstance(i, dict) else str(i) for i in (sm or {}).get('items', [])] or (summary[-1]['key_sentences'] if summary else [])
    qs = fact_questions(eid, ex, level, ids) + mistake_questions(eid, mist, level, ids)
    related = (a_item or {}).get('related') or sorted({e for c in key for e in c.get('lessons', []) + c.get('episodes', []) if e != eid})[:8]
    dur = max([w['end'] for w in words] + [0])
    item = dict(id=eid, title=title,
                description=(a_item or {}).get('description') or f'{title}: ' + ', '.join(c['title'] for c in chs if c['n'] > 0)[:220] + '.',
                category=(a_lesson or {}).get('category'), level=level, duration_s=round(dur, 1), language='en',
                thumbnail=(a_item or {}).get('thumbnail'),
                objectives=(a_lesson or {}).get('objectives') or [f'Recognise and apply: {c["title"]}' for c in chs if c['n'] > 0][:4],
                order=(a_item or {}).get('order'), related=related,
                resources=dict(unit=f'docs/e2a-learn/automation/units/{eid}/unit.json', diagrams=[e['diagram'] for e in ex]),
                questions=[q['id'] for q in qs], video_location=video or 'NOT_RENDERED', publication_status='UNPUBLISHED',
                access=(a_item or {}).get('access') or 'MEMBERS')
    unit = dict(schema='e2a.learn.unit/v1', id=eid, title=title, generated=datetime.date.today().isoformat(),
                status='PENDING_HUMAN_REVIEW', status_note='Built automatically from the props; texts are copied from the video, '
                'facts computed from play data. Tactical content REVIEW_REQUIRED (coach). Not approved for publication.',
                sources=dict(props=os.path.basename(props.get('_path', '')) or None, video=video, academy=('docs/e2a-learn/academy/academy.json' + ('' if adir and adir.startswith(ROOT) else ' (read from the V005 academy agent branch)')) if adir else None),
                chapters=[dict(n=c['n'], title=c['title'], t=mmss(c['t0'])) for c in chs],
                summary=summary, key_concepts=[dict(id=i, name=cmap.get(i, {}).get('name'), key_points=cmap.get(i, {}).get('key_points', [])[:4]) for i in ids],
                glossary=glossary, examples=ex, common_mistakes=mist, conclusions=conclusions, questions=qs,
                related_lessons=related, catalog_item=item)
    json.dump(unit, open(os.path.join(outdir, 'unit.json'), 'w'), indent=2, ensure_ascii=False)
    open(os.path.join(outdir, 'UNIT.md'), 'w').write(to_md(unit))
    return unit


def to_md(u):
    L = [f'# {u["id"]} · {u["title"]} — educational unit', '',
         f'**Status: {u["status"]}** — {u["status_note"]}', '',
         f'Video: `{u["catalog_item"]["video_location"]}` · level {u["catalog_item"]["level"]} · category {u["catalog_item"]["category"]} · '
         f'{len(u["examples"])} diagrams · {len(u["questions"])} questions', '', '## Summary (by chapter, extractive)', '']
    for s in u['summary']:
        L.append(f'### {s["t"]} · {s["chapter"]}')
        L += [f'- {x}' for x in s['key_sentences']]
        if s['on_screen']:
            L.append(f'- _On screen:_ ' + ' / '.join(s['on_screen']))
        L.append('')
    L += ['## Key concepts', ''] + [f'- `{c["id"]}` {c["name"] or ""}' + (': ' + '; '.join(c['key_points']) if c['key_points'] else '') for c in u['key_concepts']]
    L += ['', '## Glossary', ''] + [f'- **{g["term"]}** — {g["definition"]} _({g["evidence"]})_' for g in u['glossary']]
    L += ['', '## Examples and diagrams', '']
    for e in u['examples']:
        L += [f'### {e["id"]} · {e["chapter"]} · {e["master_time"]}' + (f' · {e["verdict"]}' if e['verdict'] else ''),
              f'{e["what_happens"]}.', '', f'![{e["id"]}]({e["diagram"]})', '']
    L += ['## Common mistakes (from the video)', ''] + [
        f'- **{m["label"]}** ({m["master_time"]}): {m["shown_text"] or "(no caption)"}' + (f' → right way: {m["fix_text"]}' if m['fix_text'] else '') +
        ('' if m['right_way'] else ' · ⚠ no RIGHT WAY verdict follows') for m in u['common_mistakes']]
    L += ['', '## Conclusions', ''] + [f'- {c}' for c in u['conclusions']]
    L += ['', '## Comprehension questions', '']
    for q in u['questions']:
        L.append(f'- **{q["id"]}** [{q["review"]}] {q["stem"]} — ' + ' · '.join(('✔ ' if o['correct'] else '') + o['text'] for o in q['options']) + f' _(source: {q["source"]})_')
    L += ['', '## Related lessons', '', ', '.join(u['related_lessons']) or '—', '', '## Catalog item (contract 2)', '',
          '```json', json.dumps(u['catalog_item'], indent=2, ensure_ascii=False), '```', '']
    return '\n'.join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--props', required=True)
    ap.add_argument('--id', required=True)
    ap.add_argument('--video')
    ap.add_argument('--academy-dir', help='folder with academy.json / catalog.json (default docs/e2a-learn/academy)')
    ap.add_argument('--out', default=os.path.join(ROOT, 'docs', 'e2a-learn', 'automation', 'units'))
    a = ap.parse_args(argv)
    props = json.load(open(a.props))
    props['_path'] = a.props
    u = build(props, a.id, os.path.join(a.out, a.id), a.video, a.academy_dir)
    print(f'{a.id}: {len(u["chapters"])} chapters · {len(u["key_concepts"])} concepts · {len(u["glossary"])} glossary · '
          f'{len(u["examples"])} examples/diagrams · {len(u["common_mistakes"])} mistakes · {len(u["questions"])} questions '
          f'({sum(q["review"] == "AUTO_VALIDATED" for q in u["questions"])} AUTO_VALIDATED) · related {len(u["related_lessons"])} · {u["status"]}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
