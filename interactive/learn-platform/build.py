#!/usr/bin/env python3
"""E2A Learn platform V004: validate every data source and embed it in ONE offline HTML file.

Sources (all optional except the registry; missing sources become labelled empty states in the UI):
  docs/e2a-learn/E2A_LEARN_REGISTRY.json            60 masters (title, theme, duration, version, approval)   REQUIRED
  docs/e2a-learn/pilot-resources/chapters.json      chapter cards of the masters (real timecodes)
  docs/e2a-learn/pilot-resources/out/lessons.json   lesson packs (schema e2a.learn.lesson/v2) + <ID>_drill<k>.svg
  docs/e2a-learn/content/glossary.json              e2a.learn.glossary/v1
  docs/e2a-learn/content/concepts.json              e2a.learn.concepts/v1
  docs/e2a-learn/content/assessments.json           e2a.learn.assessments/v1
  docs/e2a-learn/content/paths.json                 e2a.learn.paths/v1 (fallback: paths generated from lesson audiences)
  interactive/learn-iq/scenarios.json               Basketball IQ questions (scenario_id, situation, episode, difficulty,
                                                    optional mode / concepts)
Masters are private and NOT embedded: the lesson view shows a clearly labelled VIDEO PLACEHOLDER.

Usage:
  python3 -I interactive/learn-platform/build.py                 # validate + write catalog.json and dist/ (exit 1 on errors)
  python3 -I interactive/learn-platform/build.py --check         # validate only
  python3 -I interactive/learn-platform/build.py --content DIR --out FILE   # e.g. tests/fixtures/content (UI tests)
"""
import argparse, base64, io, json, re, sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEARN = ROOT / 'docs' / 'e2a-learn'
OUT = LEARN / 'pilot-resources' / 'out'
CONTENT = LEARN / 'content'
IQ_FILE = ROOT / 'interactive' / 'learn-iq' / 'scenarios.json'
LOGO_CANDIDATES = [ROOT / 'template' / 'public' / 'brand' / 'e2a-logo-2026.png',
                   Path('/home/user/e2a-tiktok-media/template/public/brand/e2a-logo-2026.png')]
MAX_BYTES = 3 * 1024 * 1024

THEMES = {  # registry (Spanish, internal) -> catalog label (English, product)
    'Ataque: acciones y principios': 'Offense: actions & principles',
    'Ataque a zonas y mixtas': 'Attacking zones',
    'Defensas zonales y mixtas': 'Zone & combination defense',
    'Presión / trampas (defensa)': 'Press & traps',
    'Press break (ataque a presión)': 'Press break',
    'Defensa individual y principios': 'Man-to-man defense',
    'Pick and roll / handoff': 'Pick and roll & handoffs',
}
LEVELS = ['Beginner', 'Foundation', 'Intermediate', 'Advanced']
AUDIENCES = {  # audience tags used in the lesson files -> fallback learning paths
    'young players': ('Young players', 'players', 'all'), 'point guards': ('Point guards', 'players', 'guards'),
    'advanced players': ('Advanced players', 'players', 'all'), 'youth coaches': ('Youth coaches', 'coaches', 'all'),
    'advanced coaches': ('Advanced coaches', 'coaches', 'all'),
    'wings': ('Wings', 'players', 'wings'), 'bigs': ('Bigs', 'players', 'bigs'),
    'pick and roll': ('Pick and roll', 'players', 'all'), 'man defense': ('Man-to-man defense', 'players', 'all'),
    'zone attack': ('Zone attack', 'players', 'all'), 'zone defense': ('Zone defense', 'players', 'all'),
    'press break': ('Press break', 'players', 'all'), 'press defense': ('Press defense', 'players', 'all'),
}
POSITIONS = ['guards', 'wings', 'bigs']
PATH_POSITIONS = POSITIONS + ['all']
STATUS_DEFAULT = 'REVIEW_REQUIRED (coach)'
IQ_URL = 'https://claude.ai/artifact/5pXxXoPGn3gVYgTJ5icGZS'
ID_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._-]*$')
EP_RE = re.compile(r'E2AL-\d{3}')
SCHEMAS = {'glossary': ('e2a.learn.glossary/v1', 'terms'), 'concepts': ('e2a.learn.concepts/v1', 'concepts'),
           'assessments': ('e2a.learn.assessments/v1', 'assessments'), 'paths': ('e2a.learn.paths/v1', 'paths')}


class V:
    """Collects errors (block the build) and warnings (printed)."""
    def __init__(self):
        self.errors, self.warnings = [], []

    def err(self, m):
        self.errors.append(m)

    def warn(self, m):
        self.warnings.append(m)

    def need(self, obj, where, fields):
        ok = True
        for f, typ in fields.items():
            if f not in obj:
                self.err(f'{where}: missing field "{f}"'); ok = False
            elif not isinstance(obj[f], typ) or (isinstance(obj[f], str) and not obj[f].strip()):
                self.err(f'{where}: field "{f}" must be a non-empty {typ.__name__ if isinstance(typ, type) else typ}'); ok = False
        return ok

    def unique(self, items, kind):
        seen, out = set(), []
        for i, it in enumerate(items):
            if not isinstance(it, dict):
                self.err(f'{kind}[{i}]: not an object'); continue
            iid = it.get('id')
            if not isinstance(iid, str) or not ID_RE.match(iid):
                self.err(f'{kind}[{i}]: invalid id {iid!r}'); continue
            if iid in seen:
                self.err(f'{kind} {iid}: duplicate id'); continue
            seen.add(iid); out.append(it)
        return out


# V004 integration: Basketball IQ concept tags -> concept library ids (docs/e2a-learn/content/concepts.json).
IQ_CONCEPT_ALIASES = {
    'pnr-reads': 'pnr-offense-reads', 'pnr-drop': 'pnr-coverages', 'pnr-blitz': 'pnr-coverages',
    'pnr-coverage': 'pnr-coverages', 'pnr-hedge': 'pnr-coverages', 'pnr-level': 'pnr-coverages',
    'pnr-switch': 'pnr-coverages', 'pnr-ice': 'pnr-coverages', 'help-defense': 'help-rotation',
    'rotations': 'help-rotation', 'drive-and-kick': 'spacing-drive-kick', 'spacing': 'spacing-drive-kick',
    'switching': 'scram-switch', 'zone-offense': 'zone-attack-principles', 'high-post': 'zone-attack-principles',
    'skip-pass': 'zone-attack-principles', 'overload': 'zone-attack-principles', 'press-break': 'press-break-principles',
    'screens': 'off-ball-screens-offense', 'zone-defense': 'zone-defense-principles',
    'press-defense': 'press-traps-rotations', 'off-ball': 'off-ball-cuts', 'backdoor': 'off-ball-cuts',
}

def tc(t):
    return f"{int(t // 60)}:{int(t % 60):02d}"


def scope_svg(svg, prefix):
    """Namespace element ids so many inline SVGs can live in one page without marker collisions."""
    ids = set(re.findall(r'\bid="([^"]+)"', svg))
    for i in ids:
        svg = svg.replace(f'id="{i}"', f'id="{prefix}{i}"').replace(f'url(#{i})', f'url(#{prefix}{i})')
        svg = svg.replace(f'href="#{i}"', f'href="#{prefix}{i}"')
    svg = re.sub(r'\s(width|height)="\d+(\.\d+)?"', '', svg, count=2)  # responsive: keep viewBox only
    return re.sub(r'>\s+<', '><', svg.strip())


def players_bucket(text):
    """Rough player-count bucket from the free-text 'players' field (used only for filtering, labelled approximate)."""
    t = text.lower()
    m = re.search(r'(\d)\s*v\s*(\d)', t)
    if m:
        n = int(m.group(1)) + int(m.group(2))
    elif 'pairs' in t:
        n = 2
    else:
        nums = [int(x) for x in re.findall(r'\b(\d{1,2})\b', t.split('(')[0])]
        n = sum(nums) if nums else 0
        if not nums and ('ball handler' in t or 'screener' in t):
            n = 2
    if n == 0:
        return 'Any'
    return '1-3 players' if n <= 3 else ('4-6 players' if n <= 6 else '7+ players')


def space_bucket(text):
    t = text.lower()
    if 'full court' in t:
        return 'Full court'
    if t.startswith('half court') and t.strip() == 'half court':
        return 'Half court'
    if 'half court' in t and not ('top' in t or 'wing' in t or 'corner' in t):
        return 'Half court'
    return 'Part of the half court'


def load_json(path, v, label, required=False):
    if not path.exists():
        (v.err if required else v.warn)(f'{label}: {path} not found' + ('' if required else ' (empty state shown)'))
        return None
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except json.JSONDecodeError as e:
        v.err(f'{label}: invalid JSON ({e})')
        return None


def build(registry, lessons, chapters, iq, svg_dir, content=None):
    """Validate everything and return (doc, errors, warnings). content = {'glossary': doc|None, ...}."""
    v = V()
    content = content or {}
    # ---------- registry ----------
    reg = {}
    for i, e in enumerate(registry or []):
        if not v.need(e, f'registry[{i}]', {'id': str, 'title': str, 'theme': str, 'duration_s': (int, float),
                                            'version': str}):
            continue
        if e['id'] in reg:
            v.err('duplicate episode ids in registry'); continue
        if e['theme'] not in THEMES:
            v.err(f"{e['id']}: unknown theme {e['theme']}")
        reg[e['id']] = e
    if not reg:
        v.err('registry: no episodes')

    # ---------- content files (schema + ids) ----------
    items = {}
    for kind, (schema, key) in SCHEMAS.items():
        d = content.get(kind)
        if d is None:
            items[kind] = None; continue
        if not isinstance(d, dict) or d.get('schema') != schema or not isinstance(d.get(key), list):
            v.err(f'{kind}: expected {{"schema":"{schema}","{key}":[...]}}'); items[kind] = None; continue
        items[kind] = v.unique(d[key], kind)
    gl = {t['id']: t for t in items['glossary'] or []}
    co = {c['id']: c for c in items['concepts'] or []}
    asm = {a['id']: a for a in items['assessments'] or []}

    def ref_eps(where, lst, field='episodes'):
        if not isinstance(lst, list):
            v.err(f'{where}: "{field}" must be a list'); return []
        for x in lst:
            if x not in reg:
                v.err(f'{where}: {field} reference {x!r} not in registry')
        return [x for x in lst if x in reg]

    def ref_concepts(where, lst):
        if not isinstance(lst, list):
            v.err(f'{where}: "concepts" must be a list'); return []
        if items['concepts'] is None:
            if lst:
                v.warn(f'{where}: concepts {lst} not checked (concepts.json missing)')
            return []
        for c in lst:
            if c not in co:
                v.err(f'{where}: unknown concept {c!r}')
        return [c for c in lst if c in co]

    # ---------- lessons ----------
    les = {}
    for l in lessons or []:
        lid = l.get('id', '?')
        if not v.need(l, f'lesson {lid}', {'id': str, 'title': str, 'version': str, 'level': str, 'summary': dict,
                                           'drills': list, 'quiz': list}):
            continue
        if lid in les:
            v.err(f'{lid}: duplicate lesson'); continue
        if lid not in reg:
            v.err(f'{lid}: lesson has no registry entry'); continue
        if l['version'] != reg[lid]['version']:
            v.err(f"{lid}: lesson built from {l['version']} but current master is {reg[lid]['version']}")
        if l['level'] not in LEVELS:
            v.err(f"{lid}: unknown level {l['level']}")
        for p in l.get('paths', []):
            if p not in AUDIENCES:
                v.err(f'{lid}: unknown path {p}')
        if len(l['drills']) != 3 or len(l['quiz']) != 5:
            v.err(f'{lid}: needs 3 drills and 5 quiz items')
        for k, d in enumerate(l['drills'], 1):
            v.need(d, f'{lid} drill {k}', {'name': str, 'stage': str, 'objective': str, 'players': str, 'space': str})
            if not (svg_dir / f'{lid}_drill{k}.svg').exists():
                v.err(f'{lid}: missing {lid}_drill{k}.svg')
        for k, q in enumerate(l['quiz'], 1):
            if v.need(q, f'{lid} quiz {k}', {'situation': str, 'options': list, 'why': str}):
                if not isinstance(q.get('answer'), int) or not 0 <= q['answer'] < len(q['options']):
                    v.err(f'{lid} quiz {k}: answer index out of range')
        if 'age' in l and not isinstance(l['age'], str):
            v.err(f'{lid}: "age" must be a string like "U14+"')
        if 'positions' in l and (not isinstance(l['positions'], list) or any(p not in POSITIONS for p in l['positions'])):
            v.err(f'{lid}: "positions" must be a subset of {POSITIONS}')
        for pre in l.get('prerequisites', []):
            for ref in EP_RE.findall(pre):
                if ref not in reg:
                    v.err(f'{lid}: prerequisite references unknown episode {ref}')
                elif ref == lid:
                    v.err(f'{lid}: lesson lists itself as a prerequisite')
        les[lid] = l

    # ---------- glossary ----------
    for t in gl.values():
        w = f"glossary {t['id']}"
        v.need(t, w, {'term': str, 'definition': str})
        for r in t.get('related', []):
            if r not in gl and r not in co:
                v.err(f'{w}: related {r!r} is not a glossary term or concept')
            if r == t['id']:
                v.err(f'{w}: related to itself')
        ref_eps(w, t.get('episodes', []))
    terms = [t.get('term', '').strip().lower() for t in gl.values()]
    for dup in sorted({x for x in terms if terms.count(x) > 1 and x}):
        v.err(f'glossary: duplicate term "{dup}"')

    # ---------- concepts ----------
    for c in co.values():
        w = f"concept {c['id']}"
        v.need(c, w, {'name': str, 'summary': str})
        if c.get('level') not in LEVELS:
            v.err(f'{w}: level must be one of {LEVELS}')
        ref_eps(w, c.get('episodes', []))
        for lid in ref_eps(w, c.get('lessons', []), 'lessons'):
            if lid not in les:
                v.warn(f'{w}: lesson {lid} has no lesson pack yet')
        for g in c.get('glossary', []):
            if items['glossary'] is None:
                v.warn(f'{w}: glossary {g!r} not checked (glossary.json missing)'); break
            if g not in gl:
                v.err(f'{w}: unknown glossary term {g!r}')
    for lid, l in les.items():
        ref_concepts(f'lesson {lid}', l.get('concepts', []))

    # ---------- assessments ----------
    for a in asm.values():
        w = f"assessment {a['id']}"
        v.need(a, w, {'title': str, 'items': list})
        pm = a.get('pass_mark')
        if not isinstance(pm, (int, float)) or not 0 < pm <= 1:
            v.err(f'{w}: pass_mark must be a number in (0, 1]')
        if a.get('level') is not None and a['level'] not in LEVELS:
            v.err(f'{w}: unknown level {a["level"]}')
        ref_concepts(w, a.get('concepts', []))
        if not a.get('items'):
            v.err(f'{w}: no items')
        for k, it in enumerate(a.get('items', []), 1):
            if not v.need(it, f'{w} item {k}', {'situation': str, 'options': list}):
                continue
            if len(it['options']) < 2:
                v.err(f'{w} item {k}: needs at least 2 options')
            if not isinstance(it.get('answer'), int) or not 0 <= it['answer'] < len(it['options']):
                v.err(f'{w} item {k}: answer index out of range')
            if it.get('source') and it['source'] not in reg:
                v.err(f'{w} item {k}: source {it["source"]!r} not in registry')

    # ---------- paths ----------
    paths = []
    if items['paths'] is not None:
        for p in items['paths']:
            w = f"path {p['id']}"
            v.need(p, w, {'name': str, 'steps': list})
            if p.get('audience') not in ('players', 'coaches'):
                v.err(f'{w}: audience must be players|coaches')
            if p.get('position', 'all') not in PATH_POSITIONS:
                v.err(f'{w}: position must be one of {PATH_POSITIONS}')
            steps = []
            for k, s in enumerate(p.get('steps', []), 1):
                keys = [x for x in ('lesson', 'assessment') if x in s] if isinstance(s, dict) else []
                if len(keys) != 1:
                    v.err(f'{w} step {k}: needs exactly one of "lesson" / "assessment"'); continue
                if keys[0] == 'lesson' and s['lesson'] not in reg:
                    v.err(f'{w} step {k}: lesson {s["lesson"]!r} not in registry'); continue
                if keys[0] == 'assessment':
                    if items['assessments'] is None:
                        v.err(f'{w} step {k}: assessment {s["assessment"]!r} but assessments.json is missing'); continue
                    if s['assessment'] not in asm:
                        v.err(f'{w} step {k}: unknown assessment {s["assessment"]!r}'); continue
                steps.append({keys[0]: s[keys[0]]})
            if not p.get('steps'):
                v.err(f'{w}: no steps')
            paths.append({**{k: p.get(k) for k in ('id', 'name', 'audience', 'age', 'position', 'description')},
                          'steps': steps, 'status': p.get('status', STATUS_DEFAULT), 'source': 'paths.json'})
    else:  # fallback: one path per audience tag in the lesson files, ordered by level
        for tag, (name, aud, pos) in AUDIENCES.items():
            ids = sorted((lid for lid, l in les.items() if tag in l.get('paths', [])),
                         key=lambda x: (LEVELS.index(les[x]['level']) if les[x]['level'] in LEVELS else 9, x))
            if ids:
                paths.append({'id': 'AUTO-' + tag.upper().replace(' ', '-'), 'name': name, 'audience': aud, 'age': None,
                              'position': pos, 'description': f'Lessons tagged "{tag}" in the lesson packs, ordered by level.',
                              'steps': [{'lesson': i} for i in ids], 'status': 'AUTO (from lesson audiences)',
                              'source': 'lesson audiences'})

    # ---------- IQ ----------
    iq_out = []
    seen_iq = set()
    for k, q in enumerate((iq or {}).get('questions', [])):
        sid = q.get('scenario_id')
        if not isinstance(sid, str) or not sid:
            v.err(f'IQ question {k}: missing scenario_id'); continue
        if sid in seen_iq:
            v.err(f'{sid}: duplicate IQ scenario_id'); continue
        seen_iq.add(sid)
        ep = 'E2AL-' + str(q.get('episode', ''))
        if ep not in reg:
            v.err(f'{sid}: IQ episode {ep} not in registry')
        diff = q.get('difficulty')
        if diff not in (1, 2, 3):
            v.err(f'{sid}: difficulty must be 1, 2 or 3')
        raw = q.get('concepts', [])
        if items['concepts'] is not None:
            # IQ uses its own short tags; map them to concept-library ids (explicit table, no fuzzy matching).
            mapped = []
            for c in raw if isinstance(raw, list) else []:
                m = c if c in co else IQ_CONCEPT_ALIASES.get(c)
                if m is None:
                    v.warn(f'{sid}: IQ tag {c!r} has no concept in concepts.json (kept as tag only)')
                elif m not in mapped:
                    mapped.append(m)
            raw = mapped
        concepts = ref_concepts(sid, raw)
        iq_out.append({'id': sid, 'situation': q.get('situation', ''), 'prompt': q.get('prompt', ''), 'episode': ep,
                       'level': diff, 'mode': q.get('mode') or ('Defense read' if q.get('side') == 'defense' else 'Offense read'),
                       'mode_source': 'mode' if q.get('mode') else 'side', 'concepts': concepts})

    # ---------- episodes ----------
    eps = []
    for e in reg.values():
        ch = []
        src = chapters.get(e['id']) if chapters else None
        if src is None and e['id'] in les:
            src = les[e['id']].get('chapters', [])
        for c in src or []:
            if not isinstance(c.get('t'), (int, float)) or not 0 <= c['t'] < e['duration_s']:
                v.err(f"{e['id']}: chapter at {c.get('t')} outside 0..{e['duration_s']}")
                continue
            ch.append({'t': c['t'], 'tc': tc(c['t']), 'title': str(c.get('title', '')).strip()})
        if [c['t'] for c in ch] != sorted(c['t'] for c in ch):
            v.err(f"{e['id']}: chapters are not in time order")
        item = {'id': e['id'], 'n': int(e['id'][-3:]), 'title': e['title'], 'theme': THEMES.get(e['theme'], e['theme']),
                'duration': e.get('duration') or tc(e['duration_s']), 'duration_s': e['duration_s'], 'version': e['version'],
                'chapters': ch, 'status': 'Unpublished · no final owner approval'
                if 'NO publicado' in e.get('approval', '') else e.get('approval', 'Unpublished')}
        if e['id'] in les:
            l = les[e['id']]
            lesson = {k: l.get(k) for k in ('level', 'category', 'paths', 'summary', 'quiz', 'prerequisites', 'coach_guide',
                                            'review_notes', 'age', 'positions')}
            lesson['status'] = l.get('status', STATUS_DEFAULT)
            lesson['concepts'] = [c for c in l.get('concepts', []) if c in co]
            lesson['prereq_ids'] = sorted({r for p in l.get('prerequisites', []) for r in EP_RE.findall(p)
                                           if r in reg and r != e['id']})
            drills = []
            for k, d in enumerate(l['drills'], 1):
                svg_p = svg_dir / f"{e['id']}_drill{k}.svg"
                dd = {x: d.get(x) for x in ('name', 'stage', 'objective', 'players', 'space', 'time', 'organization',
                                            'development', 'rules', 'corrections', 'progressions', 'success')}
                dd['players_bucket'] = players_bucket(d.get('players', ''))
                dd['space_bucket'] = space_bucket(d.get('space', ''))
                dd['svg'] = scope_svg(svg_p.read_text(encoding='utf-8'), f"{e['id'][-3:]}d{k}") if svg_p.exists() else ''
                drills.append(dd)
            lesson['drills'] = drills
            item['lesson'] = lesson
        eps.append(item)

    # concept -> lessons/episodes link closure (concept lists + lesson tags)
    concepts = []
    for c in co.values():
        lessons_ids = set(x for x in c.get('lessons', []) if x in reg)
        lessons_ids |= {lid for lid, l in les.items() if c['id'] in l.get('concepts', [])}
        concepts.append({**{k: c.get(k) for k in ('id', 'name', 'category', 'level', 'summary', 'key_points')},
                         'episodes': [x for x in c.get('episodes', []) if x in reg], 'lessons': sorted(lessons_ids),
                         'glossary': [g for g in c.get('glossary', []) if g in gl], 'status': c.get('status', STATUS_DEFAULT)})
    glossary = [{**{k: t.get(k) for k in ('id', 'term', 'definition')}, 'related': t.get('related', []),
                 'episodes': [x for x in t.get('episodes', []) if x in reg], 'status': t.get('status', STATUS_DEFAULT)}
                for t in gl.values()]
    glossary.sort(key=lambda t: t['term'].lower())
    assessments = [{**{k: a.get(k) for k in ('id', 'title', 'level', 'pass_mark')},
                    'concepts': [c for c in a.get('concepts', []) if c in co], 'items': a.get('items', []),
                    'status': a.get('status', STATUS_DEFAULT)} for a in asm.values()]

    sources = {
        'lessons': len(les), 'chapters': sum(len(e['chapters']) for e in eps), 'iq': len(iq_out),
        'glossary': None if items['glossary'] is None else len(glossary),
        'concepts': None if items['concepts'] is None else len(concepts),
        'assessments': None if items['assessments'] is None else len(assessments),
        'paths': len(paths) if items['paths'] is not None else None, 'paths_fallback': items['paths'] is None,
    }
    doc = {'schema': 'e2a.learn.platform/v2', 'built': date.today().isoformat(), 'themes': sorted(set(THEMES.values())),
           'levels': LEVELS, 'positions': POSITIONS, 'iq_url': IQ_URL, 'sources': sources, 'episodes': eps,
           'paths': paths, 'concepts': concepts, 'glossary': glossary, 'assessments': assessments, 'iq': iq_out}
    return doc, v.errors, v.warnings


def logo_data_uri():
    for p in LOGO_CANDIDATES:
        if p.exists():
            raw = p.read_bytes()
            try:  # downscale only (never redraw); keeps the dist small
                from PIL import Image
                im = Image.open(io.BytesIO(raw)); im.thumbnail((320, 320))
                buf = io.BytesIO(); im.save(buf, 'PNG', optimize=True); raw = buf.getvalue()
            except Exception:
                pass
            return 'data:image/png;base64,' + base64.b64encode(raw).decode()
    return ''


def render_html(doc, logo=''):
    tpl = (HERE / 'index.html').read_text(encoding='utf-8')
    css = (HERE / 'src' / 'app.css').read_text(encoding='utf-8')
    js = (HERE / 'src' / 'app.js').read_text(encoding='utf-8')
    data = json.dumps(doc, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    return (tpl.replace('/*__CSS__*/', css).replace('__LOGO__', logo)
            .replace('/*__JS__*/', js.replace('</script', '<\\/script')).replace('__CATALOG__', data))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--content', type=Path, default=CONTENT, help='folder with glossary/concepts/assessments/paths.json')
    ap.add_argument('--lessons', type=Path, default=OUT / 'lessons.json')
    ap.add_argument('--svg-dir', type=Path, default=None, help='drill SVG folder (default: next to lessons.json)')
    ap.add_argument('--iq', type=Path, default=IQ_FILE)
    ap.add_argument('--out', type=Path, default=HERE / 'dist' / 'e2a-learn-platform.html')
    ap.add_argument('--catalog', type=Path, default=HERE / 'catalog.json', help='write merged JSON here ("-" = skip)')
    ap.add_argument('--check', action='store_true', help='validate only')
    a = ap.parse_args(argv)
    v = V()
    registry = load_json(LEARN / 'E2A_LEARN_REGISTRY.json', v, 'registry', required=True)
    ldoc = load_json(a.lessons, v, 'lessons') or {}
    if ldoc and ldoc.get('schema') != 'e2a.learn.lesson/v2':
        v.err('lessons: schema must be e2a.learn.lesson/v2')
    chapters = load_json(LEARN / 'pilot-resources' / 'chapters.json', v, 'chapters') or {}
    iq = load_json(a.iq, v, 'iq') or {}
    content = {k: load_json(a.content / f'{k}.json', v, k) for k in SCHEMAS}
    doc, errors, warnings = build(registry or [], ldoc.get('lessons', []), chapters, iq,
                                  a.svg_dir or a.lessons.parent, content)
    errors, warnings = v.errors + errors, v.warnings + warnings
    for w in warnings:
        print('warning:', w)
    if errors:
        print(f'VALIDATION ERRORS ({len(errors)}):\n  ' + '\n  '.join(errors))
        return 1
    s = doc['sources']
    summary = (f"{len(doc['episodes'])} episodes, {s['lessons']} lesson packs, {s['chapters']} chapters, {s['iq']} IQ, "
               f"glossary {s['glossary']}, concepts {s['concepts']}, assessments {s['assessments']}, "
               f"paths {len(doc['paths'])}{' (fallback)' if s['paths_fallback'] else ''}")
    if a.check:
        print('OK (check only)', summary); return 0
    html = render_html(doc, logo_data_uri())
    if len(html.encode('utf-8')) > MAX_BYTES:
        print(f'VALIDATION ERRORS:\n  dist would be {len(html.encode()) // 1024} KB > {MAX_BYTES // 1024} KB'); return 1
    if '.mp4' in html.lower() or 'lfs_sha256' in html:
        print('VALIDATION ERRORS:\n  master media reference found in the output'); return 1
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(html, encoding='utf-8')
    if str(a.catalog) != '-':
        a.catalog.write_text(json.dumps({k: v_ for k, v_ in doc.items() if k != 'built'}, ensure_ascii=False, indent=1),
                             encoding='utf-8')
    print(f'OK {summary} -> {a.out} {a.out.stat().st_size // 1024} KB')
    return 0


if __name__ == '__main__':
    sys.exit(main())
