// Heads of the athletes for headview.py: the real materials and shells of the engine (Athlete.tsx, hair.ts, face.ts) for some characters, written as shaders, numbers and
// geometry. A mock WebGL2 context, no browser, nothing is drawn here.   node headview.mjs <job.json>
// job = {out, glb: folder of the a4_*.glb, mask: {n, file: raw RGBA}, heads: [{cast: 'c5', character?: {...}, face?: FaceNow, lod?: '_lod1'}], keep: [mesh names]}
import fs from 'node:fs';
import {createRequire} from 'node:module';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../../template'), J = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), out = J.out;
const {build} = createRequire(`${root}/package.json`)('esbuild');
fs.mkdirSync(out, {recursive: true});
await build({nodePaths: [`${root}/node_modules`], stdin: {contents: "export * from './src/gev2/Athlete.tsx'; export {KITS} from './src/gev2/kits.ts'; export {CAST} from './src/gev2/cast.ts'; export {setHairMap} from './src/gev2/hair.ts'; import './src/gev2/World.ts'; export * as THREE from 'three'; export {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';", resolveDir: root},
  bundle: true, format: 'esm', platform: 'node', outfile: `${out}/bundle.mjs`, logLevel: 'error', loader: {'.css': 'empty', '.woff2': 'empty'}, banner: {js: "import {createRequire} from 'node:module'; const require = createRequire(import.meta.url);"}});
let cover = null;
const canvas = () => { const c = {width: 64, height: 64, style: {}, addEventListener() {}, removeEventListener() {}, getContext: () => new Proxy({}, {get: (_, k) => (k === 'measureText' ? () => ({width: 32}) : k === 'getImageData' && cover ? () => ({data: cover}) : () => ({addColorStop() {}, data: new Uint8ClampedArray(4 * 64 * 64)})), set: () => true})}; return c; };
globalThis.document ??= {createElement: canvas, createElementNS: canvas};
globalThis.self ??= globalThis;
const H = await import(pathToFileURL(`${out}/bundle.mjs`).href), T = H.THREE;
const ids = new Map(), sources = [], id = (n) => { if (!ids.has(n)) ids.set(n, 70000 + ids.size); return ids.get(n); }, CONST = /^[A-Z][A-Z_0-9]+$/;
const special = {
  getExtension: () => new Proxy({}, {get: (_, k) => (typeof k === 'string' && CONST.test(k) ? id(k) : () => null)}), getContextAttributes: () => ({alpha: true, antialias: true}), getSupportedExtensions: () => [], getShaderPrecisionFormat: () => ({precision: 23, rangeMin: 127, rangeMax: 127}),
  getParameter: (p) => { const n = [...ids].find(([, b]) => b === p)?.[0]; return /VERSION/.test(n) ? 'WebGL 2.0' : /BOX|VIEWPORT/.test(n) ? [0, 0, 64, 64] : /VENDOR|RENDERER/.test(n) ? 'mock' : 16384; },
  createShader: (type) => ({type}), shaderSource: (s, x) => { sources.push([s.type === id('VERTEX_SHADER') ? 'vert' : 'frag', x]); },
  getProgramParameter: (_, q) => (q === id('LINK_STATUS') ? true : 0), getShaderParameter: () => true, getProgramInfoLog: () => '', getShaderInfoLog: () => '', isContextLost: () => false, getError: () => 0,
};
const gl = new Proxy({}, {get: (_, k) => (typeof k !== 'string' ? undefined : CONST.test(k) ? id(k) : k in special ? special[k] : k === 'canvas' ? canvas() : k.startsWith('drawingBuffer') ? 64 : k.startsWith('create') ? () => ({}) : () => null)});
const R = new T.WebGLRenderer({canvas: canvas(), context: gl});
R.shadowMap.enabled = true;
R.shadowMap.type = T.PCFShadowMap;
const tex = (tag) => { const t = new T.Texture(); t.image = {width: 4, height: 4}; t.tag = tag; return t; };
const load = async (f) => {
  const b = fs.readFileSync(f), len = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + len).toString()), has = new Map(), im = (t) => (t ? j.images?.[j.textures[t.index].source]?.uri : undefined);
  for (const m of j.materials) {
    const p = m.pbrMetallicRoughness;
    has.set(m.name, {normalMap: im(m.normalTexture), aoMap: im(m.occlusionTexture), roughnessMap: im(p.metallicRoughnessTexture), map: im(p.baseColorTexture)});
    for (const k of ['normalTexture', 'occlusionTexture', 'emissiveTexture']) delete m[k];
    delete p.metallicRoughnessTexture; delete p.baseColorTexture;
  }
  for (const k of ['images', 'textures', 'samplers']) delete j[k];
  const S = Buffer.from(JSON.stringify(j)), pad = (4 - (S.length % 4)) % 4, bin = b.subarray(20 + len), o = Buffer.alloc(20 + S.length + pad + bin.length, 0x20);
  [0x46546c67, 2, o.length, S.length + pad, 0x4e4f534a].forEach((v, i) => o.writeUInt32LE(v, i * 4)); S.copy(o, 20); bin.copy(o, 20 + S.length + pad);
  const s = (await new H.GLTFLoader().parseAsync(o.buffer.slice(o.byteOffset, o.byteOffset + o.length), '')).scene;
  s.traverse((q) => { if (q.isMesh) for (const [k, v] of Object.entries(has.get(q.material.name) ?? {})) if (v) q.material[k] = tex(v); });
  return s;
};
const px = new Uint8ClampedArray(fs.readFileSync(J.mask.file)), num = (v) => (typeof v === 'number' ? [v] : v?.isTexture ? {tex: v.tag ?? (v.isDataTexture ? '@mask' : '?')} : v?.toArray ? v.toArray() : Array.isArray(v) && typeof v[0] === 'number' ? v : undefined);
const prog = new Map(), res = [];
for (const h of J.heads) {
  const c = {...H.CAST[h.cast], ...h.character}, f = `${J.glb}/a4_${c.profile}`, rig = JSON.parse(fs.readFileSync(`${J.glb}/a4-${c.profile}.rig.json`, 'utf8'));
  cover = new Uint8ClampedArray(px.length).fill(255);
  H.setHairMap(J.mask.n, new Uint8ClampedArray(px));
  const a = new H.Athlete(await load(`${f}${h.lod ?? ''}.glb`), rig, rig.bones.map((b) => b.name), {glb: `${f}${h.lod ?? ''}.glb`, kind: 'a4', frontU: 0.25}, {kit: H.KITS.navy, num: '7', skin: 0, hair: 0, character: c}, await load(`${f}_extras.glb`)), L = [];
  if (h.face) a.look(h.face);
  const M = []; a.obj.updateMatrixWorld(true); a.obj.traverse((m) => { if (m.isMesh && m.visible && m.material.colorWrite !== false && (J.keep ?? ['E2A_Body', 'E2A_Eyes', 'E2A_Hair', 'E2A_Headband', 'E2A_Glasses', 'E2A_Mouth']).some((k) => m.name.startsWith(k)) && !m.name.includes('Lens')) M.push(m); });
  M.sort((x, y) => Number(x.material.transparent) - Number(y.material.transparent));
  for (const m of M) {
    const g = m.geometry, n = sources.length, mat = m.material, s = new T.Scene(), sun = new T.DirectionalLight();
    m.receiveShadow = true; sun.castShadow = true;
    s.environment = Object.assign(tex('@env'), {mapping: T.CubeUVReflectionMapping, image: {width: 768, height: 1024}});
    s.add(m, sun, sun.target, new T.DirectionalLight(), new T.HemisphereLight());
    const key = `${mat.customProgramCacheKey()}|${!!g.attributes.color}|${!!mat.map}|${!!mat.normalMap}|${!!mat.aoMap}|${!!g.morphAttributes.position}`;
    R.compile(s, new T.PerspectiveCamera());
    if (!prog.has(key)) { const k = `p${prog.size}`; if (sources.length > n) { for (let i = n; i < sources.length; i++) fs.writeFileSync(`${out}/${k}.${sources[i][0]}`, sources[i][1]); prog.set(key, k); } else { console.log('no program for', m.name, key); continue; } }
    const P = g.attributes.position.clone(), D = m.morphTargetDictionary ?? {};
    const W = {...a.fixed, ...(h.face ? {'face.breathe': h.face.breathe ?? 0, 'face.focus': h.face.focus ?? 0, 'face.zero': -(h.face.breathe ?? 0) - (h.face.focus ?? 0)} : {})};
    for (const [k, w] of Object.entries(W)) if (w && D[k] !== undefined) { const q = g.morphAttributes.position[D[k]]; for (let i = 0; i < P.count; i++) P.setXYZ(i, P.getX(i) + w * q.getX(i), P.getY(i) + w * q.getY(i), P.getZ(i) + w * q.getZ(i)); }
    const put = (nm, arr) => { const fn = `${res.length}_${L.length}_${nm}.bin`; fs.writeFileSync(`${out}/${fn}`, Buffer.from(arr.buffer, arr.byteOffset, arr.byteLength)); return fn; };
    const flat = (at) => { const k = at.itemSize, v = new Float32Array(at.count * k); for (let i = 0; i < at.count; i++) for (let j = 0; j < k; j++) v[i * k + j] = at.getComponent(i, j); return [put, v, k]; };
    const attr = {}; for (const nm of ['position', 'normal', 'uv', 'color', 'aLen', 'aEdge', 'skinIndex', 'skinWeight', 'aBreathe', 'aFocus']) { const at = nm === 'position' ? P : g.attributes[nm]; if (at) { const [, v, k] = flat(at); attr[nm] = [put(nm, v), k]; } }
    const uni = {}; for (const [k, v] of Object.entries(R.properties.get(mat).uniforms ?? {})) { const x = num(v?.value); if (x !== undefined) uni[k] = x; }
    Object.assign(uni, {diffuse: mat.color.toArray(), roughness: [mat.roughness], metalness: [mat.metalness], opacity: [mat.opacity], specularIntensity: [mat.specularIntensity], specularColor: [1, 1, 1], ior: [mat.ior], clearcoat: [mat.clearcoat], clearcoatRoughness: [mat.clearcoatRoughness], sheen: [mat.sheen], sheenRoughness: [mat.sheenRoughness], sheenColor: mat.sheenColor.clone().multiplyScalar(mat.sheen).toArray(), normalScale: mat.normalScale.toArray(), aoMapIntensity: [mat.aoMapIntensity]});
    for (const k of ['map', 'normalMap', 'aoMap', 'roughnessMap']) if (mat[k]) uni[k] = {tex: mat[k].tag ?? '?'};
    if (mat.name === 'E2A_skin') uni.map = {tex: `tex/skin_${c.skin}.jpg`};
    if (mat.name === 'E2A_eye') uni.uSkinMap = {tex: `tex/skin_${c.skin}.jpg`};
    L.push({name: m.name, prog: prog.get(key), attr, index: put('index', new Uint32Array(g.index.array)), count: g.index.count, inst: g.isInstancedBufferGeometry ? g.instanceCount : 0, uni, a2c: !!mat.alphaToCoverage, blend: !!mat.transparent, double: mat.side === T.DoubleSide});
  }
  res.push(L);
}
fs.writeFileSync(`${out}/heads.json`, JSON.stringify(res));
