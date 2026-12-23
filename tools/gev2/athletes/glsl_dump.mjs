// The complete shaders three.js would send to the GPU for every character in every finish, written to a folder: a mock WebGL2 context, no
// browser, nothing is drawn. glsl_check.py compiles them.   node glsl_dump.mjs <folder>
// node glsl_dump.mjs <folder> <name> <template folder>: only the bare skin and jersey shader of any state of the engine, for glsl_cost.py
import fs from 'node:fs';
import {createRequire} from 'node:module';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../../template'), [out, bare, from] = process.argv.slice(2);
const {build} = createRequire(`${root}/package.json`)('esbuild');
fs.mkdirSync(out, {recursive: true});
await build({nodePaths: [`${root}/node_modules`], stdin: {contents: bare ? "export * from './src/gev2/Athlete.tsx'; export * as THREE from 'three';" : "export * from './src/gev2/Athlete.tsx'; export {KITS} from './src/gev2/kits.ts'; export {CAST} from './src/gev2/cast.ts'; export {Arena, ARENAS} from './src/gev2/Arena.tsx'; export {Court} from './src/gev2/Court.tsx'; export {STYLES} from './src/gev2/styles.ts'; export * as THREE from 'three'; export {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';", resolveDir: from ?? root},
  bundle: true, format: 'esm', platform: 'node', outfile: `${out}/bundle.mjs`, logLevel: 'error', banner: {js: "import {createRequire} from 'node:module'; const require = createRequire(import.meta.url);"}});
const canvas = () => ({width: 64, height: 64, style: {}, addEventListener() {}, removeEventListener() {}, getContext: () => new Proxy({}, {get: (_, k) => (k === 'measureText' ? () => ({width: 32}) : () => ({addColorStop() {}, data: new Uint8ClampedArray(4 * 64 * 64)})), set: () => true})});
globalThis.document ??= {createElement: canvas, createElementNS: canvas};
globalThis.self ??= globalThis;
const H = await import(pathToFileURL(`${out}/bundle.mjs`).href), T = H.THREE;

const ids = new Map(), sources = [];
const id = (n) => { if (!ids.has(n)) ids.set(n, 70000 + ids.size); return ids.get(n); };
const CONST = /^[A-Z][A-Z_0-9]+$/;
const special = {
  getExtension: () => new Proxy({}, {get: (_, k) => (typeof k === 'string' && CONST.test(k) ? id(k) : () => null)}),
  getContextAttributes: () => ({alpha: true, antialias: true}), getSupportedExtensions: () => [], getShaderPrecisionFormat: () => ({precision: 23, rangeMin: 127, rangeMax: 127}),
  getParameter: (p) => { const n = [...ids].find(([, b]) => b === p)?.[0]; return /VERSION/.test(n) ? 'WebGL 2.0' : /BOX|VIEWPORT/.test(n) ? [0, 0, 64, 64] : /VENDOR|RENDERER/.test(n) ? 'mock' : 16384; },
  createShader: (type) => ({type}), shaderSource: (s, x) => { sources.push([s.type === id('VERTEX_SHADER') ? 'vert' : 'frag', x]); },
  getProgramParameter: (_, q) => (q === id('LINK_STATUS') ? true : 0), getShaderParameter: () => true, getProgramInfoLog: () => '', getShaderInfoLog: () => '', isContextLost: () => false, getError: () => 0,
};
const gl = new Proxy({}, {get: (_, k) => (typeof k !== 'string' ? undefined : CONST.test(k) ? id(k) : k in special ? special[k] : k === 'canvas' ? canvas() : k.startsWith('drawingBuffer') ? 64 : k.startsWith('create') ? () => ({}) : () => null)});
const renderer = new T.WebGLRenderer({canvas: canvas(), context: gl});
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = T.PCFSoftShadowMap;

const tex = () => { const t = new T.Texture(); t.image = {width: 4, height: 4}; return t; };
/** Node has no images: the GLB is read without its textures and gets empty ones in the same slots */
const mesh = async (n) => {
  const b = fs.readFileSync(`${root}/public/gev2/athletes/${n}`), len = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + len).toString()), has = new Map();
  for (const k of ['images', 'textures', 'samplers']) delete j[k];
  for (const m of j.materials) {
    const p = m.pbrMetallicRoughness;
    has.set(m.name, {normalMap: m.normalTexture, aoMap: m.occlusionTexture, roughnessMap: p.metallicRoughnessTexture, map: p.baseColorTexture});
    delete m.normalTexture; delete m.occlusionTexture; delete m.emissiveTexture; delete p.metallicRoughnessTexture; delete p.baseColorTexture;
  }
  const J = Buffer.from(JSON.stringify(j)), pad = (4 - (J.length % 4)) % 4, bin = b.subarray(20 + len), o = Buffer.alloc(20 + J.length + pad + bin.length, 0x20);
  [0x46546c67, 2, o.length, J.length + pad, 0x4e4f534a].forEach((v, i) => o.writeUInt32LE(v, i * 4)); J.copy(o, 20); bin.copy(o, 20 + J.length + pad);
  const s = (await new H.GLTFLoader().parseAsync(o.buffer.slice(o.byteOffset, o.byteOffset + o.length), '')).scene;
  s.traverse((q) => { if (q.isMesh) for (const [k, v] of Object.entries(has.get(q.material.name) ?? {})) if (v) q.material[k] = tex(); });
  return s;
};
const stage = (o) => {
  const s = new T.Scene(), sun = new T.DirectionalLight();
  sun.castShadow = true;
  s.environment = Object.assign(tex(), {mapping: T.CubeUVReflectionMapping, image: {width: 768, height: 1024}});
  s.add(o, sun, sun.target, new T.DirectionalLight(), new T.HemisphereLight(), new T.SpotLight());
  o.traverse((q) => { if (q.isMesh) q.receiveShadow = true; });
  return s;
};
if (bare) {
  const src = () => new T.MeshPhysicalMaterial({normalMap: tex(), aoMap: tex(), roughnessMap: tex(), vertexColors: true, map: tex()}), v = (value) => ({value});
  const cloth = {uSway: v(new T.Vector3()), uTwist: v(0), uFlutter: v(0), uPhase: v(0), uPelvis: v(new T.Vector3()), uMaxDisp: v(0.06)};
  for (const [k, m] of Object.entries({skin: H.skinMaterial('#ffffff', {}, tex(), src()), cloth: H.fabricMaterial({map: tex(), src: src(), double: true, cloth, panel: 0.15, knit: [300, 200]})})) {
    const g = new T.BufferGeometry(), n = sources.length;
    for (const [a, c] of [['position', 3], ['normal', 3], ['uv', 2], ['color', 4], ['_e2a_hem', 1], ['_e2a_ease', 1]]) g.setAttribute(a, new T.BufferAttribute(new Float32Array(3 * c), c));
    renderer.compile(stage(new T.Mesh(g, m)), new T.PerspectiveCamera());
    for (let i = n; i < sources.length; i++) fs.writeFileSync(`${out}/${k}_${bare}.${sources[i][0]}`, sources[i][1]);
  }
} else for (const finish of Object.keys(H.FINISH)) for (const [k, c] of Object.entries(H.CAST)) {
  const glb = `a4_${c.profile}.glb`, rig = JSON.parse(fs.readFileSync(`${root}/public/gev2/athletes/a4-${c.profile}.rig.json`, 'utf8'));
  const a = new H.Athlete(await mesh(glb), rig, rig.bones.map((b) => b.name), {glb: `gev2/athletes/${glb}`, kind: 'a4', frontU: 0.25}, {kit: H.KITS.navy, num: '7', skin: 0, hair: 0, character: {...c, finish}}, await mesh(`a4_${c.profile}_extras.glb`));
  const n = sources.length;
  renderer.compile(stage(a.obj), new T.PerspectiveCamera());
  a.obj.traverse((q) => { if (q.isMesh && q.customDepthMaterial) q.material = q.customDepthMaterial; }); renderer.compile(stage(a.obj), new T.PerspectiveCamera());      // the own shadow programs of the clothes
  for (let i = n; i < sources.length; i++) fs.writeFileSync(`${out}/${String(i >> 1).padStart(3, '0')}_${finish}_${k}.${sources[i][0]}`, sources[i][1]);
}
// the floor, the stands and the people of the house: every program of an arena with a crowd
if (!bare) {
  const n = sources.length, a = new H.Arena(H.ARENAS.homeCourt, {crowdLight: 0.5, beams: 0, beamColor: '#ffffff', density: 0.3, focus: [0, 5]});
  a.group.add(new H.Court(H.STYLES.signatureV2.court, {c: [0, 5], r0: 6, r1: 12, min: 0.4}).mesh);
  renderer.compile(stage(a.group), new T.PerspectiveCamera());
  for (let i = n; i < sources.length; i++) fs.writeFileSync(`${out}/${String(i >> 1).padStart(3, '0')}_arena.${sources[i][0]}`, sources[i][1]);
}
