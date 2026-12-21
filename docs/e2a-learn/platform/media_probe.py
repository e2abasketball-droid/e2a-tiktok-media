#!/usr/bin/env python3
"""PROJECT 9.2: measure the CURRENT E2A Learn masters (read-only) with ffprobe.

For each episode folder /mnt/project-files/E2A_LEARN/E2AL-NNN_*/ the current version is the highest V<n> folder.
Split masters (.partNN / .part0) are read through ffmpeg's concat: protocol (byte concatenation, nothing joined on disk).
Also records: SRT present (current V folder, else the episode root), thumbnails present, chapters file present.

Usage:
  python3 -I docs/e2a-learn/platform/media_probe.py --ids 004,009,... --out docs/e2a-learn/platform/media_probe.json
  python3 -I docs/e2a-learn/platform/media_probe.py --inventory-only --out ...   # file presence for all 60, no ffprobe
"""
import argparse, json, re, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('/mnt/project-files/E2A_LEARN')
IMG = re.compile(r'(thumb|cover|poster)[^/]*\.(jpe?g|png|webp)$', re.I)


def current_version_dir(ep_dir):
    vs = [(int(m.group(1)), p) for p in ep_dir.iterdir() if p.is_dir() and (m := re.fullmatch(r'V(\d+)', p.name))]
    return max(vs)[1] if vs else None


def master_parts(vdir):
    """Return (list of files to read in order, kind) for the master MP4 in vdir, or ([], None)."""
    files = sorted(p for p in vdir.iterdir() if p.is_file())
    whole = [p for p in files if p.suffix.lower() == '.mp4' and 'master' in p.name.lower() and 'preview' not in p.name.lower()]
    if not whole:
        whole = [p for p in files if p.suffix.lower() == '.mp4' and 'preview' not in p.name.lower()
                 and 'antes' not in p.name.lower()]
    parts = [p for p in files if re.search(r'\.mp4\.part\d+$', p.name, re.I)]
    if parts:
        parts.sort(key=lambda p: int(re.search(r'part(\d+)$', p.name).group(1)))
        return parts, 'split'
    if whole:
        return [whole[0]], 'single'
    return [], None


def probe(files):
    src = str(files[0]) if len(files) == 1 else 'concat:' + '|'.join(str(f) for f in files)
    cmd = ['ffprobe', '-v', 'error', '-print_format', 'json', '-show_format', '-show_streams', src]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        return {'error': r.stderr.strip()[:300]}
    d = json.loads(r.stdout)
    fmt = d.get('format', {})
    out = {'container': fmt.get('format_name'), 'duration_s': round(float(fmt.get('duration', 0)), 2),
           'size_bytes': sum(f.stat().st_size for f in files),
           'bitrate_kbps': round(int(fmt.get('bit_rate', 0)) / 1000) if fmt.get('bit_rate') else None,
           'streams': []}
    for s in d.get('streams', []):
        e = {'type': s.get('codec_type'), 'codec': s.get('codec_name'), 'profile': s.get('profile')}
        if s.get('codec_type') == 'video':
            e.update(width=s.get('width'), height=s.get('height'), pix_fmt=s.get('pix_fmt'),
                     fps=s.get('avg_frame_rate'), level=s.get('level'),
                     bitrate_kbps=round(int(s['bit_rate']) / 1000) if s.get('bit_rate') else None)
        elif s.get('codec_type') == 'audio':
            e.update(sample_rate=s.get('sample_rate'), channels=s.get('channels'),
                     bitrate_kbps=round(int(s['bit_rate']) / 1000) if s.get('bit_rate') else None)
        elif s.get('codec_type') == 'subtitle':
            e.update(language=(s.get('tags') or {}).get('language'))
        out['streams'].append(e)
    return out


def side_files(ep_dir, vdir):
    def names(d):
        return [p.name for p in d.iterdir() if p.is_file()] if d and d.exists() else []
    v, r = names(vdir), names(ep_dir)
    return {
        'srt_in_version': sorted(n for n in v if n.lower().endswith('.srt')),
        'srt_in_root': sorted(n for n in r if n.lower().endswith('.srt')),
        'thumb_in_version': sorted(n for n in v if IMG.search(n)),
        'thumb_in_root': sorted(n for n in r if IMG.search(n)),
        'chapters_file': sorted(n for n in v + r if 'chapter' in n.lower()),
        'entrega': sorted(n for n in v if n.upper().startswith('ENTREGA')),
    }


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', default='')
    ap.add_argument('--inventory-only', action='store_true')
    ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args(argv)
    want = {f'E2AL-{int(x):03d}' for x in a.ids.split(',') if x.strip()}
    rows = []
    for ep_dir in sorted(ROOT.glob('E2AL-0*_*/')):
        eid = ep_dir.name[:8]
        vdir = current_version_dir(ep_dir)
        row = {'id': eid, 'folder': ep_dir.name, 'current_version': vdir.name if vdir else None}
        files, kind = master_parts(vdir) if vdir else ([], None)
        row['master_in_folder'] = kind or 'ABSENT'
        row['master_files'] = [f.name for f in files]
        row.update(side_files(ep_dir, vdir))
        if not a.inventory_only and eid in want and files:
            row['probe'] = probe(files)
        if a.inventory_only or eid in want:
            rows.append(row)
        print(eid, row['current_version'], row['master_in_folder'], 'probed' if 'probe' in row else '', flush=True)
    doc = {'schema': 'e2a.learn.media_probe/v1', 'generated': datetime.now(timezone.utc).isoformat(timespec='seconds'),
           'root': str(ROOT), 'note': 'Read-only measurement; split masters read via concat: protocol, nothing joined.',
           'episodes': rows}
    a.out.write_text(json.dumps(doc, indent=2) + '\n', encoding='utf-8')
    return 0


if __name__ == '__main__':
    sys.exit(main())
