// E2A Graphics Engine V3: folds of the jersey and the shorts that come from the pose (kits.ts `wrinkle`; none or 0 = V2.1, the shader does not change).
// Cloth pulls towards a raised arm, twists when the shoulders turn against the hips, sags in shallow arcs over the waistband, hangs down the legs of the
// shorts and bunches in the groin when the thigh comes up. Each of these is a DIRECTION with a weight; they are added as double angles (a fold has no
// sense, only a direction) and the folds are short waves of finite length that lie along the sum: irregular like cloth, glued to the garment, no texture.
// The relief turns the light (exact slope, no blocks of 2 x 2 pixels) and the valleys are shaded: white cloth in the key light is close to white and hides
// what the normal alone does.
import * as THREE from 'three';

/** metres: relief of a fold; shade of a valley (part of the colour); pixel size (metres) where the folds begin to fade and where they are gone */
export const WRINKLE = {height: 0.022, shade: 0.5, near: 0.006, far: 0.015};

const n = (x: number) => x.toFixed(4);
export const WRINKLE_DECL = /* glsl */ `
  uniform float uTurn; uniform vec4 uPull;      // shoulders against hips (radians); left arm up, right arm up, trunk bent forward (0..1)
  vec3 e2aH32(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973)); q += dot(q, q.yxz + 33.33); return fract((q.xxy + q.yzz) * q.zyx); }
  vec2 e2aTwice(float a) { return vec2(cos(2.0 * a), sin(2.0 * a)); }
  /* height and slope of the folds at p (metres on the garment: round it, up); a0 = where they lie; cell = half the length of a fold; round_ cells close the circle */
  vec3 e2aFolds(vec2 p, float a0, float cell, float wave, float round_, float seed) {
    vec3 s = vec3(0.0); vec2 g = p / cell, i = floor(g), f = g - i; float R = 1.21 * cell * cell, k = 6.2831853 / wave;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
      vec2 c = vec2(float(x), float(y)), id = i + c; vec3 r = e2aH32(vec2(mod(id.x, round_), id.y + 40.0) + seed);
      vec2 d = (c + 0.15 + 0.7 * r.xy - f) * cell; float a = a0 + (r.z - 0.5) * 0.75; vec2 u = vec2(cos(a), sin(a)), v = vec2(-u.y, u.x);
      float l = dot(d, u), w = dot(d, v), q = 1.0 - (l * l + 2.2 * w * w) / R;
      if (q > 0.0) { float m = 0.55 + 0.9 * fract(r.x * 7.31), C = cos(k * w), S = sin(k * w);
        s += m * vec3(q * q * C, 2.0 * q * C * (2.0 * l * u + 4.4 * w * v) / R + q * q * k * S * v); }
    }
    return s;
  }
  vec3 e2aSlope(vec3 N, vec3 p, vec2 h) { vec3 sx = dFdx(p), sy = dFdy(p), r1 = cross(sy, N), r2 = cross(N, sx); float d = dot(sx, r1); return normalize(abs(d) * N - sign(d) * (h.x * r1 + h.y * r2)); }
`;      // the new line at the end matters: `#define` follows

/** T_ direction and strength, p_ metres, dx_ dy_ = change of p_ from pixel to pixel; big = [half length, distance of two folds, cells round, seed], small: the same, half as deep */
const END = (k: number, big: number[], small: number[]) => /* glsl */ `
        float px_ = length(dFdx(vViewPosition)) + length(dFdy(vViewPosition)), k_ = (1.0 - smoothstep(${n(WRINKLE.near)}, ${n(WRINKLE.far)}, 0.5 * px_)) * ${n(k)};
        if (k_ > 0.01) {
          float A_ = min(1.25, length(T_)), a_ = 0.5 * atan(T_.y, T_.x + 1e-5);
          vec3 h_ = A_ * (e2aFolds(p_, a_, ${big.map(n).join(', ')}) + ${n(0.45 * small[1] / big[1])} * e2aFolds(p_, a_, ${small.map(n).join(', ')})) * vec3(1.0);
          normal = e2aSlope(normal, -vViewPosition, ${n(WRINKLE.height)} * k_ * vec2(dot(h_.yz, dx_), dot(h_.yz, dy_)));
          float v_ = smoothstep(0.0, 0.40, -h_.x);
          diffuseColor.rgb *= mix(vec3(1.0), vec3(0.94, 0.985, 1.06), v_) * (1.0 - ${n(WRINKLE.shade)} * min(1.0, k_) * v_);
        }`;

/** jersey, after normal_fragment_maps: vBind = the garment in the rest pose (metres, y up, +z front, +x his left; waistband 1.27, shoulder 1.80) */
export const WRINKLE_TRUNK = (k: number) => /* glsl */ `
      { float th_ = atan(vBind.x, vBind.z), low_ = smoothstep(1.66, 1.34, vBind.y); vec2 p_ = vec2(th_ * 0.1671, vBind.y), T_ = vec2(0.0);
        vec3 bx_ = dFdx(vBind), by_ = dFdy(vBind); float r2_ = max(1e-4, dot(vBind.xz, vBind.xz)) / 0.1671;
        vec2 dx_ = vec2((vBind.z * bx_.x - vBind.x * bx_.z) / r2_, bx_.y), dy_ = vec2((vBind.z * by_.x - vBind.x * by_.z) / r2_, by_.y);
        T_ += 0.62 * low_ * low_ * e2aTwice(0.62 * sin(2.0 * th_) + 0.5 * (e2aN2(vec2(th_ * 1.3 + 9.0, vBind.y * 7.0)) - 0.5));      // the slack over the waistband: arcs from hip to hip
        T_ += 0.34 * (1.0 - 0.6 * low_) * vec2(-1.0, 0.0);                                                           // hangs from the chest
        T_ += clamp(abs(uTurn) / 0.55, 0.0, 1.0) * 0.85 * smoothstep(1.76, 1.60, vBind.y) * e2aTwice(-sign(uTurn) * 0.90);      // twist: diagonals all the way round
        T_ += 0.55 * uPull.z * low_ * smoothstep(-0.2, 0.7, cos(th_)) * vec2(1.0, 0.0);                              // bent forward: the front lies in rings
        for (int s_ = 0; s_ < 2; s_++) {                                                                             // a raised arm pulls from the far hip up to its shoulder
          float e_ = s_ == 0 ? 1.0 : -1.0, up_ = s_ == 0 ? uPull.x : uPull.y; vec2 d_ = vec2(e_ * 0.215, 1.80) - p_; d_.x -= 1.05 * floor(d_.x / 1.05 + 0.5);
          float r_ = length(d_); T_ += 1.25 * up_ * exp(-r_ * r_ / 0.105) * e2aTwice(atan(d_.y, d_.x));
        }${END(k, [0.15, 0.074, 7, 3], [0.0875, 0.040, 12, 29])}
      }`;

/** shorts, after normal_fragment_maps: vMapUv = the pattern (1.42 x 0.597 m; middle of the front at u 0.25, his left side 0.5, crotch at v 0.42) */
export const WRINKLE_LEGS = (k: number) => /* glsl */ `
      { float u_ = vMapUv.x, dn_ = vMapUv.y * 0.597, left_ = step(0.25, u_) * step(u_, 0.75), fx_ = clamp(left_ > 0.5 ? uFlex.x : uFlex.y, 0.0, 1.0), e_ = left_ > 0.5 ? 1.0 : -1.0;
        float x_ = left_ > 0.5 ? u_ - 0.25 : (u_ <= 0.25 ? 0.25 - u_ : 1.25 - u_), front_ = 1.0 - smoothstep(0.20, 0.30, x_), up_ = 0.251 - dn_; vec2 p_ = vec2(u_ * 1.42, -dn_), T_;
        vec2 dx_ = dFdx(vMapUv) * vec2(1.42, -0.597), dy_ = dFdy(vMapUv) * vec2(1.42, -0.597);
        T_ = mix(0.30, 0.85, smoothstep(0.08, 0.50, dn_)) * (1.0 - 0.55 * fx_ * front_) * e2aTwice(1.5708 + 0.16 * e_ * sin(6.2831853 * 2.0 * x_));       // hangs down the leg
        vec2 q_ = vec2(x_ * 1.42 - 0.10, up_ - 0.045);
        T_ += 1.5 * fx_ * front_ * exp(-q_.x * q_.x / 0.020 - q_.y * q_.y / 0.012) * e2aTwice(e_ * 0.55);                // thigh up: from the crotch out to the hip bone
        T_ += 0.95 * fx_ * (1.0 - front_) * smoothstep(0.05, 0.30, dn_) * e2aTwice(-e_ * 0.35);                          // and it sags in arcs behind the thigh
        ${END(k, [0.157778, 0.080, 9, 11], [0.088750, 0.042, 16, 47])}
        float pl_ = exp(-max(0.0, dn_ - 0.045) / 0.030) * smoothstep(0.030, 0.050, dn_) * (1.0 - smoothstep(0.0022, 0.0045, 0.5 * px_));      // small pleats under the elastic
        diffuseColor.rgb *= 1.0 - 0.22 * ${n(k)} * pl_ * smoothstep(0.2, 1.0, cos(p_.x * 262.0 + 5.0 * e2aN2(vec2(p_.x * 19.0, dn_ * 9.0))));
      }`;

/** how high the arm is: 0 hangs .. 1 straight up; arm = from the shoulder to the elbow, down = from the chest to the hips (unit vectors) */
export const armUp = (arm: THREE.Vector3, down: THREE.Vector3) => THREE.MathUtils.smoothstep(-arm.dot(down), -0.35, 0.85);
