// E2A Padel Studio: T-shirt sleeves for the A4 athletes, whose jersey is sleeveless. The skin of the shoulder and upper arm is copied, pushed out along its normals
// (tight under the jersey, looser at the hem), cut at a clean hem line and skinned by the same bones: it follows every pose without a new model.
import * as THREE from 'three';
import {NOISE, patch, rep} from '../gev2/shader';
import {BODY} from '../gev2/Athlete';

export type SleeveLook = {cloth: string; trim: string};
const HEM = 0.205;
export const growSleeves = (obj: THREE.Object3D, look: SleeveLook) => {
  let body: THREE.SkinnedMesh | undefined;
  obj.traverse((o) => { const m = o as THREE.SkinnedMesh; if (m.isSkinnedMesh && m.name === 'E2A_Body') body = m; });
  if (!body) return;
  const src = body.geometry, P = src.attributes.position, N = src.attributes.normal, sk = body.skeleton, inv = sk.boneInverses;
  const at = (n: string) => { const i = sk.bones.findIndex((b) => b.name === n || b.name === THREE.PropertyBinding.sanitizeNodeName(n)); return new THREE.Vector3().setFromMatrixPosition(inv[i].clone().invert()); };
  const inBind = body.bindMatrix.clone().invert();
  const s = new Float32Array(P.count).fill(-1), v = new THREE.Vector3();
  for (const e of ['L', 'R']) {
    const a = at(`upperarm.${e}`).applyMatrix4(inBind), b = at(`forearm.${e}`).applyMatrix4(inBind), d = b.clone().sub(a), l = d.length();
    d.divideScalar(l);
    for (let i = 0; i < P.count; i++) {
      v.fromBufferAttribute(P, i).sub(a);
      const t = v.dot(d), r = v.clone().addScaledVector(d, -t).length();
const x = Math.abs(P.getX(i)), y = P.getY(i) - a.y;
      if (Math.sign(P.getX(i)) !== Math.sign(a.x) || x < 0.080 || y < -0.33 || y > 0.17 || t > HEM + 0.09 || (r > 0.13 && x > 0.27)) continue;
      // the arm carries the sleeve (t = way down the arm); the shoulder and the side of the chest lie tight under the jersey
      let w = 0;
      for (let k = 0; k < 4; k++) if (/arm/i.test(sk.bones[src.attributes.skinIndex.getComponent(i, k)].name)) w += src.attributes.skinWeight.getComponent(i, k);
      s[i] = Math.max(s[i], Math.max(-0.29, t * w + Math.min(t, 0) * (1 - w)) + 0.3);
    }
  }
  const I = src.index!, keep: number[] = [];
  for (let i = 0; i < I.count; i += 3) { const t = [I.getX(i), I.getX(i + 1), I.getX(i + 2)]; if (t.every((k) => s[k] >= 0)) keep.push(...t); }
  const g = new THREE.BufferGeometry(), out = new Float32Array(P.count * 3), arm = new Float32Array(P.count);
  // normals of welded points (the skin has seams): the shell must not open there
  const key = (i: number) => `${P.getX(i).toFixed(4)},${P.getY(i).toFixed(4)},${P.getZ(i).toFixed(4)}`, sum = new Map<string, THREE.Vector3>();
  for (let i = 0; i < P.count; i++) { const k = key(i), q = sum.get(k) ?? new THREE.Vector3(); q.add(v.fromBufferAttribute(N, i)); sum.set(k, q); }
  const nn = new Float32Array(P.count * 3);
  for (let i = 0; i < P.count; i++) {
    const t = s[i] - 0.3, k = THREE.MathUtils.smoothstep(t, -0.03, HEM), q = sum.get(key(i))!.clone().normalize(), off = 0.0035 + 0.0125 * k;
    out[i * 3] = P.getX(i) + q.x * off; out[i * 3 + 1] = P.getY(i) + q.y * off; out[i * 3 + 2] = P.getZ(i) + q.z * off;
    nn.set([q.x, q.y, q.z], i * 3);
    arm[i] = t;
  }
  g.setAttribute('position', new THREE.BufferAttribute(out, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(nn, 3));
  g.setAttribute('aArm', new THREE.BufferAttribute(arm, 1));
  g.setAttribute('skinIndex', src.attributes.skinIndex);
  g.setAttribute('skinWeight', src.attributes.skinWeight);
  g.setIndex(keep);
  const col = (h: string) => { const c = new THREE.Color(h); return `vec3(${c.r.toFixed(4)}, ${c.g.toFixed(4)}, ${c.b.toFixed(4)})`; };
  const m = patch(new THREE.MeshPhysicalMaterial({color: look.cloth, roughness: 0.9, sheen: 0.18, sheenRoughness: 0.5, sheenColor: new THREE.Color('#BFC9DD'), specularIntensity: 0.45, side: THREE.DoubleSide}), `fabric|sleeve|${look.cloth}|${look.trim}`, (sh) => {
    Object.assign(sh.uniforms, BODY);
    sh.vertexShader = rep('attribute float aArm; varying float vArm; varying vec3 vBind;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n  vArm = aArm; vBind = position;');
    let f = 'varying float vArm; varying vec3 vBind; uniform float uFill; uniform vec3 uBounce;\n' + NOISE + sh.fragmentShader;
    f = rep(f, '#include <map_fragment>', `#include <map_fragment>
      float cut = ${HEM.toFixed(3)} + 0.004 * sin(vBind.z * 60.0);
      if (vArm > cut) discard;
      float aw = fwidth(vArm) + 1e-5;
      diffuseColor.rgb = mix(diffuseColor.rgb, ${col(look.trim)}, smoothstep(-aw, aw, vArm - cut + 0.020));
      diffuseColor.rgb *= 1.0 - 0.16 * smoothstep(0.0016, 0.0, abs(vArm - cut + 0.020));
      diffuseColor.rgb *= 0.97 + 0.06 * e2aN3(vBind * 60.0);
      if (!gl_FrontFacing) diffuseColor.rgb *= 0.35;`);
    f = rep(f, '#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      { float e = 0.004; float h0 = e2aN3(vBind * vec3(14.0, 22.0, 14.0)); vec3 q = -vViewPosition; vec3 sx = dFdx(q), sy = dFdy(q); float hh = h0 * 0.010 * smoothstep(0.0, 0.12, vArm);
        vec3 r1 = cross(sy, normal), r2 = cross(normal, sx); float dt = dot(sx, r1); if (abs(dt) > 1e-12) normal = normalize(abs(dt) * normal - sign(dt) * (dFdx(hh) * r1 + dFdy(hh) * r2)); }`);
    f = rep(f, '#include <aomap_fragment>', `{ vec3 nW = inverseTransformDirection(normal, viewMatrix); reflectedLight.indirectDiffuse += uBounce * (0.5 - 0.5 * nW.y) * BRDF_Lambert(material.diffuseColor); }
      #include <aomap_fragment>
      reflectedLight.indirectDiffuse *= uFill;`);
    sh.fragmentShader = f;
  });
  // the pose correctives of the skin (morphs) move the sleeve too: same tables, same weights
  g.morphAttributes = src.morphAttributes;
  g.morphTargetsRelative = src.morphTargetsRelative;
  const o = new THREE.SkinnedMesh(g, m);
  o.morphTargetDictionary = body.morphTargetDictionary;
  o.morphTargetInfluences = body.morphTargetInfluences;
  o.name = 'E2A_Sleeves';
  o.castShadow = o.receiveShadow = true;
  o.frustumCulled = false;
  o.layers.enable(1);
  body.parent!.add(o);
  o.bind(sk, body.bindMatrix.clone());
};
