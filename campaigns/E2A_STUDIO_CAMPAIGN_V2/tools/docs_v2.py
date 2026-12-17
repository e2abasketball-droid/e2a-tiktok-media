#!/usr/bin/env python3
"""SRT, timelines, asset manifest and rights manifest for Studio V2 (generated from the props, so they match the renders)."""
import json, os, glob, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = f'{ROOT}/12_REMOTION_COMPOSITIONS'; D = f'{ROOT}/06_DOCS'; os.makedirs(D, exist_ok=True)
def ts(t): h, r = divmod(t, 3600); m, s = divmod(r, 60); return f'{int(h):02}:{int(m):02}:{int(s):02},{int(round((s-int(s))*1000)):03}'
SRC = {
 'laieta.mp4': ('Europa vs Laietà "1922" reel (E2A original, published IG)', 'Owner WhatsApp copy 17 Dec (576x1024, upscaled). Higher-res export NOT recovered', 'E2A own production. Founders on camera (E2A). Archive 1922 photo: rights/attribution unverified. Burned captions from source.', 'OK with caveats'),
 'gym.mp4': ('Three strength exercises reel (two players)', 'Drive 1mNTDVz1lEEj2zKE8vib2Gcs52lrZoJbP (gym.mov 1440x2560)', 'E2A own footage. PLAYER CONSENT for commercial ad use pending (two named players).', 'PENDING consent'),
 'elev_clean.mp4': ('Curry Elevator Screen - clean 3D reconstruction plate (V2)', '/mnt/project-files/tactical-studio/E2A_WARRIORS_ELEVATOR_SCREEN/V2/clean_3d/', 'E2A original 3D; no NBA footage. Subject is a real NBA play (Warriors) - no team marks shown in the clip used.', 'OK'),
 'elev_v2_INTERNAL.mp4': ('Curry Elevator V2 with real NBA broadcast footage', '/mnt/project-files/tactical-studio/E2A_WARRIORS_ELEVATOR_SCREEN/V2/ (INTERNAL_PREVIEW)', 'Unlicensed NBA broadcast compilation + team marks. INTERNAL REFERENCE ONLY.', 'NOT CLEARED'),
 'hammer.mp4': ('Spurs Hammer Action V3 clean 3D reconstruction', '/mnt/project-files/tactical-studio/E2A_SPURS_HAMMER_ACTION/V3/', 'E2A original 3D, no graphics, no NBA footage (720p source upscaled).', 'OK'),
 'miami.mp4': ('Miami Action master (3D tactical)', '/mnt/project-files/tactical-studio/E2A_MIAMI_ACTION/', 'E2A original 3D.', 'OK'),
 'euroway.mp4': ('The European Way - NBA documentary V02', '/mnt/project-files/E2A_THE_EUROPEAN_WAY_NBA_DOCUMENTARY/V02/', 'E2A edit; some segments show athlete photos (Commons CC, credited) and the NBA mark. Used only in gallery cards; frames used are mostly map/typography, but athlete likeness and NBA logo appear in some cards: review before publishing.', 'REVIEW'),
 'pf1.mp4': ('Twirl Action V2 3D', 'E2A_TWIRL_ACTION', 'E2A original 3D.', 'OK'), 'pf3.mp4': ('1-3-1 Zone Explained', 'E2A_THE_1_3_1_ZONE_EXPLAINED', 'E2A original animation.', 'OK'),
 'pf6.mp4': ('Hide in Games V4 (character story)', 'hide-in-games-v4', 'E2A original animation.', 'OK'),
 'p_h0.mp4': ('Twirl V2 clean 3D plate, E2A kit', 'rendered 17 Dec (Twirl V2 plates)', 'E2A original 3D.', 'OK'),
 'v_h0.mp4': ('Same plate, VALLENCOURT concept kit + court crest', 'rendered 17 Dec (kitSet vallencourt)', 'E2A original 3D, fictional club.', 'OK'),
 'm_ov.mp4': ('Top view plate, MERIDIAN concept kit + court crest', 'rendered 17 Dec (kitSet meridian)', 'E2A original 3D, fictional club.', 'OK'),
 'e_ov.mp4': ('Top view plate, E2A kit', 'rendered 17 Dec', 'E2A original 3D.', 'OK'),
}
use = collections.defaultdict(list)
for f in sorted(glob.glob(f'{P}/*_props.json') + glob.glob(f'{P}/stories/*_props.json')):
    n = os.path.basename(f).replace('_props.json', ''); p = json.load(open(f))
    lines = [f'# {n} ({p["duration"]} s)', '', '| from | to | segment | source @ in-point | label |', '|---|---|---|---|---|']
    for s in p['segs']:
        srcs = [s.get('src')] + [c['src'] for c in s.get('cards', [])] + [s.get('src2')]
        for x in filter(None, srcs): use[os.path.basename(x)].append(n)
        lines.append(f"| {s['from']:.2f} | {s['to']:.2f} | {s['kind']}{(' / ' + s['brand']['name']) if s.get('brand') else ''} | {os.path.basename(s.get('src') or '-')} @ {s.get('at', '-')} | {s.get('label', '')} |")
    for t in p.get('titles', []): lines.append(f"\nTitle {t['from']:.2f}-{t['to']:.2f}: {' / '.join(t['lines'])}")
    if p.get('cta'): lines.append(f"\nCTA {p['cta']['from']:.2f}-{p['cta']['to']:.2f}: YOUR SPORT. YOUR IDENTITY. OUR CREATIVITY. WORK WITH E2A · DM \"CONTENT\"")
    os.makedirs(f'{D}/timelines', exist_ok=True); open(f'{D}/timelines/{n}.md', 'w').write('\n'.join(lines) + '\n')
    if p.get('subs') and 'COMMERCIAL' in n:
        open(f'{D}/{n.replace("_COMMERCIAL", "")}.srt', 'w').write('\n'.join(f'{i+1}\n{ts(s["from"])} --> {ts(s["to"])}\n{s["text"]}\n' for i, s in enumerate(p['subs'])))
man = {k: {'what': v[0], 'source': v[1], 'rights_note': v[2], 'status': v[3], 'used_in': sorted(set(use.get(k, [])))} for k, v in SRC.items()}
json.dump(man, open(f'{D}/E2A_Studio_V2_Asset_Manifest.json', 'w'), indent=1, ensure_ascii=False)
print('docs ok', sorted(use))
