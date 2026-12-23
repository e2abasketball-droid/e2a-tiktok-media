// E2A Graphics Engine V2: glyph outlines of Anton (SIL Open Font License 1.1) as a compact JSON for World Type (letters as real 3D
// objects, template/src/gev2/edit/worldType.ts). Offline, once:
//   node tools/gev2/type_outlines.mjs Anton-Regular.ttf template/src/gev2/edit/anton-outlines.json
// Format: {em, cap, g: {"A": [advance, "M x y L x y Q cx cy x y Z ..."]}, k: {"AV": kern}} in units of 1/em, y up.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const mod = await import(path.resolve(here, '../../template/node_modules/three/examples/jsm/libs/opentype.module.js'));
const opentype = mod.default ?? mod;
const [ttf, out] = process.argv.slice(2);
const buf = fs.readFileSync(ttf);
const f = opentype.parse(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength));
const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789&!?.,:;-+/\'"%()#>=ÁÉÍÓÚÑÜ ';
const R = (x) => Math.round(x), g = {}, k = {};
for (const ch of chars) {
  const gl = f.charToGlyph(ch);
  if (!gl || (gl.index === 0 && ch !== ' ')) { console.warn('no glyph', ch); continue; }
  const d = gl.path.commands.map((c) => (c.type === 'Z' ? 'Z' : c.type === 'Q' ? `Q ${R(c.x1)} ${R(c.y1)} ${R(c.x)} ${R(c.y)}` : c.type === 'C' ? `C ${R(c.x1)} ${R(c.y1)} ${R(c.x2)} ${R(c.y2)} ${R(c.x)} ${R(c.y)}` : `${c.type} ${R(c.x)} ${R(c.y)}`)).join(' ');
  g[ch] = [R(gl.advanceWidth), d];
}
for (const a of chars) for (const b of chars) { if (a === ' ' || b === ' ') continue; const v = f.getKerningValue(f.charToGlyph(a), f.charToGlyph(b)); if (v) k[a + b] = R(v); }
const H = f.charToGlyph('H').getBoundingBox();
fs.writeFileSync(out, JSON.stringify({font: 'Anton (SIL OFL 1.1)', em: f.unitsPerEm, cap: R(H.y2), g, k}));
console.log(out, Object.keys(g).length, 'glyphs', Object.keys(k).length, 'kerning pairs', (fs.statSync(out).size / 1024).toFixed(1), 'KB', 'em', f.unitsPerEm, 'cap', H.y2);
