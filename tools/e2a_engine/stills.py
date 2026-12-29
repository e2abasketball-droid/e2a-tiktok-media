"""frames of a film for a contact sheet: python3 stills.py film.json n -> comma list, n per shot"""
import json, sys
F = json.load(open(sys.argv[1])); n = int(sys.argv[2]); out = []
for s in F['shots']:
    a, b = round(s['from'] * F['fps']), round(s['to'] * F['fps']) - 1
    out += [round(a + (b - a) * (i + 0.6) / n) for i in range(n)]
print(','.join(map(str, out)))
