#!/usr/bin/env python3
"""SRT -> WebVTT converter for E2A Learn captions (PROJECT 9.2). Pure Python, no dependencies.

- Accepts UTF-8 (with or without BOM), CRLF / CR / LF line endings, cue numbers optional, blank-line separated cues.
- Timestamps: "HH:MM:SS,mmm" (also tolerates '.' separator, 1-3 ms digits, 1-digit hours / minutes).
- Output: "WEBVTT" header, cues with "HH:MM:SS.mmm --> HH:MM:SS.mmm", cue ids kept, text kept (basic <i>/<b>/<u> tags kept,
  SRT <font> tags and {\\an8}-style ASS overrides removed), "-->" inside cue text escaped, empty cues dropped.
- Validation (fail with a clear message): end <= start, malformed timing line. Overlaps and out-of-order cues are warnings.

Usage:
  python3 -I interactive/learn-site/tools/srt_to_vtt.py IN.srt [OUT.vtt]          # OUT default: IN with .vtt
  python3 -I interactive/learn-site/tools/srt_to_vtt.py --check IN.srt            # parse + report only
"""
import re, sys
from pathlib import Path

TS = re.compile(r'^\s*(\d{1,2}):(\d{1,2}):(\d{1,2})[,.](\d{1,3})\s*-->\s*(\d{1,2}):(\d{1,2}):(\d{1,2})[,.](\d{1,3})(.*)$')


class SrtError(ValueError):
    pass


def _ms(h, m, s, f):
    return ((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(f.ljust(3, '0'))


def fmt(ms):
    h, r = divmod(ms, 3600000)
    m, r = divmod(r, 60000)
    s, r = divmod(r, 1000)
    return f'{h:02d}:{m:02d}:{s:02d}.{r:03d}'


def clean_text(t):
    t = re.sub(r'\{\\[^}]*\}', '', t)                       # ASS overrides like {\an8}
    t = re.sub(r'</?font[^>]*>', '', t, flags=re.I)          # SRT font tags (not valid VTT)
    t = t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    t = re.sub(r'&lt;(/?)(i|b|u)&gt;', r'<\1\2>', t, flags=re.I)   # keep basic styling tags
    return t.replace('--&gt;', '-&gt;')                     # "-->" not allowed in cue text


def parse(text):
    """Return (cues, warnings); cue = {'id', 'start', 'end', 'text'} (ms)."""
    text = text.lstrip('\ufeff').replace('\r\n', '\n').replace('\r', '\n')
    cues, warnings = [], []
    for n, block in enumerate(re.split(r'\n\s*\n', text.strip()), 1):
        lines = [l for l in block.split('\n')]
        if not lines or not ''.join(lines).strip():
            continue
        cid = None
        if not TS.match(lines[0]):
            cid = lines[0].strip()
            lines = lines[1:]
        if not lines or not TS.match(lines[0]):
            raise SrtError(f'block {n}: missing or malformed timing line: {block[:60]!r}')
        g = TS.match(lines[0]).groups()
        start, end = _ms(*g[0:4]), _ms(*g[4:8])
        if end <= start:
            raise SrtError(f'block {n}: end {fmt(end)} is not after start {fmt(start)}')
        body = '\n'.join(clean_text(l.rstrip()) for l in lines[1:]).strip()
        if not body:
            warnings.append(f'block {n}: empty cue dropped')
            continue
        if cues and start < cues[-1]['start']:
            warnings.append(f'block {n}: cue starts before the previous cue (out of order)')
        elif cues and start < cues[-1]['end']:
            warnings.append(f'block {n}: overlaps the previous cue by {cues[-1]["end"] - start} ms')
        cues.append({'id': cid if cid and cid.isdigit() or (cid and '-->' not in cid) else None,
                     'start': start, 'end': end, 'text': body})
    return cues, warnings


def to_vtt(cues):
    out = ['WEBVTT', '']
    for c in cues:
        if c['id']:
            out.append(c['id'])
        out.append(f'{fmt(c["start"])} --> {fmt(c["end"])}')
        out.append(c['text'])
        out.append('')
    return '\n'.join(out)


def convert(srt_text):
    cues, warnings = parse(srt_text)
    return to_vtt(cues), cues, warnings


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    check = '--check' in argv
    argv = [a for a in argv if a != '--check']
    if not argv:
        print(__doc__); return 2
    src = Path(argv[0])
    try:
        vtt, cues, warnings = convert(src.read_text(encoding='utf-8-sig'))
    except (SrtError, UnicodeDecodeError) as e:
        print(f'ERROR {src.name}: {e}'); return 1
    for w in warnings:
        print(f'warning {src.name}: {w}')
    last = fmt(cues[-1]['end']) if cues else '-'
    if check:
        print(f'OK {src.name}: {len(cues)} cues, last ends {last}'); return 0
    dst = Path(argv[1]) if len(argv) > 1 else src.with_suffix('.vtt')
    dst.write_text(vtt, encoding='utf-8')
    print(f'OK {src.name} -> {dst} ({len(cues)} cues, last ends {last})')
    return 0


if __name__ == '__main__':
    sys.exit(main())
