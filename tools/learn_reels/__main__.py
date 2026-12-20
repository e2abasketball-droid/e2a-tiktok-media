"""E2A Learn reels CLI (run from the repo root):

  python3 -m tools.learn_reels detect   [--out cands.json]            # all scored segment windows of the 60 masters
  python3 -m tools.learn_reels concepts [--n 20] [--out concepts.json]  # selected + deduped concepts with hooks + draft scripts
  python3 -m tools.learn_reels check-script <slug>                      # script length / tags / support vs master
  python3 -m tools.learn_reels voice  <slug>   # take-raw.mp3 + scribe-words.json -> voice.wav + words.json (reel time)
  python3 -m tools.learn_reels audio  <slug>   # voice.proc + E2A bed + -14 LUFS master (mix.final.wav)
  python3 -m tools.learn_reels props  <slug>   # Tactical3D props + frame-fit req + edit meta -> /tmp/reels/<slug>/
  python3 -m tools.learn_reels render <slug> [--chunk 240] [--conc 2]   # chunked render, each chunk under flock
  python3 -m tools.learn_reels srt    <slug>
Reel folders: plan/script/words in template/learn/reels/<slug>/, audio assets in template/public/learn-reels/<slug>/
(main checkout, untracked). Nothing here publishes or schedules anything.
"""
import argparse
import json
import math
import os
import subprocess
import sys

from . import audio as A
from . import hooks as H
from . import masters as M
from . import script as SC
from . import segments as S
from . import subtitles as SUB
from . import vertical as V

PUBLIC = os.environ.get('E2A_PUBLIC_DIR', '/home/user/e2a-tiktok-media/template/public')
REELS = os.path.join(M.REPO, 'template', 'learn', 'reels')
WORK = os.environ.get('LEARN_REELS_WORK', '/tmp/reels')
HS = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'


def rd(slug, f):
    return os.path.join(REELS, slug, f)


def pub(slug, f=''):
    return os.path.join(PUBLIC, 'learn-reels', slug, f)


def wk(slug, f=''):
    os.makedirs(os.path.join(WORK, slug), exist_ok=True)
    return os.path.join(WORK, slug, f)


def load_json(p):
    with open(p) as f:
        return json.load(f)


def master_text_for(plan):
    p = M.load(plan['episode'])
    ids = {b['shot'] for b in plan['beats']}
    shots = [s for s in p['episode']['shots'] if s['id'] in ids]
    t0, t1 = min(s['at'] for s in shots), max(M.shot_end(s) for s in shots)
    return M.text_of(M.words_in(p['episode']['words'], t0, t1)), p


def cmd_detect(a):
    c = S.detect_all()
    if a.out:
        json.dump(c, open(a.out, 'w'))
    print(json.dumps({'windows': len(c), 'episodes': len({x['episode'] for x in c})}))


def concepts(n=20):
    reg = M.registry()
    sel = S.select(S.detect_all(), n=n)
    out = []
    for x in sel:
        e = reg.get(x['episode'], {})
        hs = H.propose(x, e.get('title', ''), e.get('theme', ''))
        p = M.load(int(x['episode'][-3:]))
        x = dict(x, _words=M.words_in(p['episode']['words'], x['from'], x['to']))
        draft = SC.auto_draft(x, hs[0]['hook'], 'What would you do here?')
        chk = SC.check(draft, x['text'])
        x.pop('_words')
        out.append({**{k: v for k, v in x.items() if k not in ('concept_tokens',)}, 'episode_title': e.get('title', ''),
                    'theme': e.get('theme', ''), 'hooks': hs, 'draft_script': draft,
                    'draft_check': {k: v for k, v in chk.items() if k != 'prompt'}})
    return out


def cmd_concepts(a):
    out = concepts(a.n)
    if a.out:
        json.dump(out, open(a.out, 'w'), indent=1)
    for c in out:
        print(c['score'], c['episode'], c['chapter_title'], c['narration_s'], c['hooks'][0]['hook'])


def cmd_check_script(a):
    plan = load_json(rd(a.slug, 'plan.json'))
    mt, _ = master_text_for(plan)
    r = SC.check(load_json(rd(a.slug, 'script.json')), mt)
    print(json.dumps(r, indent=1))
    sys.exit(0 if r['ok'] else 1)


def cmd_voice(a):
    W = A.stt_words(load_json(pub(a.slug, 'scribe-words.json'))['words'])
    dur = A.voice_track(pub(a.slug, 'take-raw.mp3'), pub(a.slug, 'voice.wav'), W[-1]['end'])
    json.dump(W, open(rd(a.slug, 'words.json'), 'w'), indent=0)
    print(json.dumps({'slug': a.slug, 'words': len(W), 'first': W[0]['start'], 'last_end': W[-1]['end'], 'duration': dur}))


def _word_at(W, phrase):
    try:
        return W[V.find_phrase(W, phrase)]['start']
    except ValueError:
        return None


def cmd_audio(a):
    plan = load_json(rd(a.slug, 'plan.json'))
    W = load_json(rd(a.slug, 'words.json'))
    dur = round(int(round((W[-1]['end'] + plan.get('end_card_s', V.END_CARD_S)) * 30)) / 30, 3)
    rep = A.build_mix(pub(a.slug), rd(a.slug, 'words.json'), dur, plan.get('track', 'cine_a'),
                      _word_at(W, plan.get('drop_phrase', '')) if plan.get('drop_phrase') else None,
                      _word_at(W, plan.get('payoff_phrase', '')) if plan.get('payoff_phrase') else None)
    json.dump(rep, open(wk(a.slug, 'audio-report.json'), 'w'), indent=1)
    print(json.dumps(rep))


def cmd_props(a):
    plan = load_json(rd(a.slug, 'plan.json'))
    W = load_json(rd(a.slug, 'words.json'))
    props, req, meta = V.build(plan, W, M.load(plan['episode']))
    if a.nosubs:
        props['episode']['noSubtitles'] = True
    json.dump(props, open(wk(a.slug, 'props.json'), 'w'))
    json.dump(req, open(wk(a.slug, 'req.json'), 'w'), indent=1)
    json.dump(meta, open(wk(a.slug, 'meta.json'), 'w'), indent=1)
    print(json.dumps(meta, indent=1))


def cmd_render(a):
    meta = load_json(wk(a.slug, 'meta.json'))
    N = meta['frames']
    os.makedirs(wk(a.slug, 'ch'), exist_ok=True)
    tpl = os.path.join(M.REPO, 'template')
    files = []
    for i, f0 in enumerate(range(0, N, a.chunk)):
        f1 = min(N - 1, f0 + a.chunk - 1)
        out = wk(a.slug, f'ch/c{i:03d}.mp4')
        files.append(out)
        if os.path.exists(out) and os.path.getsize(out) > 0:
            continue
        cmd = ['flock', '/tmp/e2a_render.lock', 'npx', 'remotion', 'render', 'Tactical3DV2', out + '.part.mp4',
               f'--props={wk(a.slug, "props.json")}', f'--frames={f0}-{f1}', '--gl=swangle', f'--browser-executable={HS}',
               f'--concurrency={a.conc}', '--timeout=240000', '--log=error', '--muted', f'--public-dir={PUBLIC}']
        print('render', i, f0, f1, flush=True)
        subprocess.run(cmd, cwd=tpl, check=True)
        os.replace(out + '.part.mp4', out)
    lst = []
    for f in files:
        lst += ['-i', f]
    fc = ''.join(f'[{k}:v]' for k in range(len(files))) + f'concat=n={len(files)}:v=1:a=0[v]'
    master = wk(a.slug, f'{a.slug}_master.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *lst, '-i', pub(a.slug, 'mix.final.wav'), '-filter_complex', fc, '-map', '[v]',
                    '-map', f'{len(files)}:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', '30',
                    '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', '-shortest', master], check=True)
    print(master)


def cmd_srt(a):
    W = load_json(rd(a.slug, 'words.json'))
    bl = SUB.blocks(W)
    p = wk(a.slug, f'{a.slug}.srt')
    open(p, 'w').write(SUB.srt(bl))
    print(p, len(bl), SUB.check(bl, W))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('detect'); p.add_argument('--out'); p.set_defaults(f=cmd_detect)
    p = sub.add_parser('concepts'); p.add_argument('--n', type=int, default=20); p.add_argument('--out'); p.set_defaults(f=cmd_concepts)
    for name, f in (('check-script', cmd_check_script), ('voice', cmd_voice), ('audio', cmd_audio), ('srt', cmd_srt)):
        p = sub.add_parser(name); p.add_argument('slug'); p.set_defaults(f=f)
    p = sub.add_parser('props'); p.add_argument('slug'); p.add_argument('--nosubs', action='store_true'); p.set_defaults(f=cmd_props)
    p = sub.add_parser('render'); p.add_argument('slug'); p.add_argument('--chunk', type=int, default=240); p.add_argument('--conc', type=int, default=2)
    p.set_defaults(f=cmd_render)
    a = ap.parse_args(argv)
    a.f(a)


if __name__ == '__main__':
    main()
