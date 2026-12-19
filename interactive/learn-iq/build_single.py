#!/usr/bin/env python3
"""Inline scenarios.json into index.html -> dist/e2a-learn-iq.html (one self-contained file, opens offline)."""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, 'dist', 'e2a-learn-iq.html')
data = json.dumps(json.load(open(os.path.join(here, 'scenarios.json'))), separators=(',', ':')).replace('</', '<\\/')
html = open(os.path.join(here, 'index.html')).read().replace('__SCENARIOS__', data, 1)
os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'w').write(html); print(out, len(html) // 1024, 'KB')
