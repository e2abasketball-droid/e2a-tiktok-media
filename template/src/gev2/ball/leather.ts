// E2A Graphics Engine V2.1: the ball as a thing that is touched. (1) leather: burnt orange with brown in it, pebbles and sunk seams that bend the light, no clear coat of plastic;
// (2) the hand that holds it is darker where it touches it. Hangs in LATE (shader.ts), so World.ts, which owns the ball, does not change. Pure function of the frame.
import * as THREE from 'three';
import {LATE, rep} from '../shader';

/** ball in play metres: x, y, height of its centre, radius. World.ts writes it every frame through Court.u.uBallP; the floor and the skin read the same numbers */
export const BALL_AT = {value: new THREE.Vector4(99, 99, 9, 0.121)};
/** what the colour of the ball is multiplied by (linear): World.ts paints #C65A1E, this takes it to the brown of a used indoor ball */
export const LEATHER: [number, number, number] = [0.86, 1.13, 1.75];
/** share of the light of the hall that the ball keeps from the skin that touches it */
export const TOUCH = 0.80;

LATE.push((_m, key, sh) => {
  if (key === 'ball') {
    sh.fragmentShader = rep(sh.fragmentShader, '#include <color_fragment>', `#include <color_fragment>
      float e2aSink = 1.0 - smoothstep(0.012, 0.050, s), e2aNear = 1.0 - smoothstep(0.0009, 0.0026, fw);      // the seam lies in a groove; pebbles go before one of them is a pixel
      diffuseColor.rgb *= mix(vec3(${LEATHER.map((x) => x.toFixed(3)).join(', ')}) * (0.93 + 0.14 * e2aN3(q * 2.3 + 4.0)), vec3(1.0), seam) * (1.0 - 0.22 * e2aSink * (1.0 - seam));`);
    sh.fragmentShader = rep(sh.fragmentShader, '#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      { float hB = -0.0016 * e2aSink * (1.0 - smoothstep(0.0020, 0.0075, fw)) + (e2aNear > 0.0 ? 0.00042 * e2aNear * (1.0 - seam) * smoothstep(0.30, 0.72, e2aN3(vB * 440.0)) : 0.0);
        vec3 sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition), r1 = cross(sy, normal), r2 = cross(normal, sx); float dB = dot(sx, r1);
        normal = normalize(abs(dB) * normal - sign(dB) * (dFdx(hB) * r1 + dFdy(hB) * r2)); }`);
    sh.fragmentShader = rep(sh.fragmentShader, '#include <lights_physical_fragment>', `#include <lights_physical_fragment>
      material.roughness = clamp(material.roughness + 0.12, 0.0, 1.0); material.clearcoat *= 0.15;`);
    return;
  }
  if (!key.startsWith('skin')) return;
  sh.uniforms.uBallP = BALL_AT;
  sh.fragmentShader = 'uniform vec4 uBallP;\n' + rep(sh.fragmentShader, '#include <opaque_fragment>', `
    { vec3 toB = vec3(uBallP.x, uBallP.z, -uBallP.y) - (cameraPosition - vViewPosition * mat3(viewMatrix)); float d2 = dot(toB, toB);
      if (d2 < 0.09) outgoingLight *= 1.0 - ${TOUCH.toFixed(2)} * min(1.0, uBallP.w * uBallP.w / d2) * smoothstep(0.09, 0.05, d2) * saturate(0.30 + 0.70 * dot(inverseTransformDirection(normal, viewMatrix), toB * inversesqrt(d2))); }      // a sphere over a small patch of skin
    #include <opaque_fragment>`);
});
