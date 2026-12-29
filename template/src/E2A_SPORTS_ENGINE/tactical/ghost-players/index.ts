// Ghost players: the same athlete, clothes and racket as a hologram. It shows where somebody was, will be or should be; never a second opponent, so it has no
// skin, no shadow and a fine scan line, and it stands behind the real players in brightness.
import * as THREE from 'three';
import {NOISE, patch, rep} from '../../../gev2/shader';
export const ghostMaterial = (color: string, u: {uGA: {value: number}; uGT: {value: number}}) => {
  const m = new THREE.MeshStandardMaterial({color, transparent: true, depthWrite: true, side: THREE.FrontSide, roughness: 1});
  m.blending = THREE.CustomBlending; m.blendSrc = THREE.OneFactor; m.blendDst = THREE.OneMinusSrcAlphaFactor;
  return patch(m, 'e2ase|ghost', (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = rep('varying float vGh;\n' + sh.vertexShader, '#include <project_vertex>', '#include <project_vertex>\n  vGh = (modelMatrix * vec4(transformed, 1.0)).y;');
    sh.fragmentShader = rep('varying float vGh; uniform float uGA, uGT;\n' + NOISE + sh.fragmentShader, '#include <opaque_fragment>', `
      float fr = pow(1.0 - saturate(abs(dot(normal, normalize(vViewPosition)))), 1.7); float w = fwidth(vGh) + 1e-5; float sc = 0.5 + 0.5 * sin(vGh * 420.0 + uGT * 2.0); sc = mix(sc, 0.5, smoothstep(0.002, 0.008, w));
      float a = uGA * (0.13 + 0.80 * fr) * (0.80 + 0.40 * sc) * smoothstep(-0.02, 0.10, vGh); outgoingLight = diffuse * 1.35 * a; diffuseColor.a = min(0.75, a * 0.9);
      #include <opaque_fragment>`).replace('#include <premultiplied_alpha_fragment>', '');
  });
};
/** gives every mesh below `o` the hologram material */
export const makeGhost = (o: THREE.Object3D, m: THREE.Material) => o.traverse((x) => { const q = x as THREE.Mesh; if (!q.isMesh) return; q.material = m; q.castShadow = q.receiveShadow = false; q.renderOrder = 9; q.layers.set(0); });
