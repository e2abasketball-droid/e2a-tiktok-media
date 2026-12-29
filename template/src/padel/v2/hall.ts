// E2A Padel Studio: the hall around the court. Dark indoor club, LED lines, lamp posts of the court, brand signs with the real logo file (never redrawn: a
// picture on a white plate, in its own proportions). Nothing here ever stands between a camera and the ball.
import * as THREE from 'three';
import {NOISE, patch, rep} from '../../gev2/shader';
import type {Brand, Side} from './court';
import type {Hide} from './spec';

const glow = (c: string, k: number) => { const m = new THREE.MeshBasicMaterial(); m.color.set(c).multiplyScalar(k); return m; };
const put = (g: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, ry = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, z, -y); o.rotation.y = ry; o.receiveShadow = true; o.layers.enable(1); return o; };

export class Hall {
  group = new THREE.Group();
  /** trusses and tubes under the roof: gone for a camera that looks down from above them */
  roof = new THREE.Group();
  plates: THREE.Group[] = [];
  lines = new THREE.Group();
  private floorLine = {value: 1};
  sides: Record<Side, THREE.Group> = {left: new THREE.Group(), right: new THREE.Group(), near: new THREE.Group(), far: new THREE.Group()};
  constructor(b: Brand, logo: THREE.Texture) {
    const G = this.group, X = 17, Y0 = -13, Y1 = 33, H = 10.5, cy = (Y0 + Y1) / 2;
    for (const k of Object.keys(this.sides) as Side[]) G.add(this.sides[k]);
    G.add(this.roof, this.lines);
    // floor around the court
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(2 * X, Y1 - Y0), patch(new THREE.MeshPhysicalMaterial({color: b.surround, roughness: 0.5, metalness: 0, specularIntensity: 0.6}), 'hallfloor', (sh) => {
      sh.uniforms.uLine = this.floorLine;
      sh.vertexShader = rep('varying vec3 vW;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n  vW = (modelMatrix * vec4(position, 1.0)).xyz;');
      sh.fragmentShader = rep('varying vec3 vW;\nuniform float uLine;\n' + NOISE + sh.fragmentShader, '#include <map_fragment>', `#include <map_fragment>
        { vec2 P = vec2(vW.x, -vW.z); vec2 q = max(abs(P - vec2(0.0, 10.0)) - vec2(5.0, 10.0), 0.0); float d = length(q);
          diffuseColor.rgb *= mix(0.30, 1.0, exp(-d * 0.42)) * (0.92 + 0.16 * e2aN2(P * 1.7));
          float a = fwidth(d) + 1e-5; float l = smoothstep(a, -a, abs(d - 1.05) - 0.03); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.991, 0.144, 0.0), l * 0.85 * uLine); }`);
    }));
    floor.rotation.x = -Math.PI / 2;
    floor.position.set(0, -0.012, -cy);
    floor.receiveShadow = true;
    floor.layers.enable(1);
    G.add(floor);
    // walls: dark vertical panels, washed by light from below and above
    const wall = (w: number) => patch(new THREE.MeshStandardMaterial({color: '#0E2A36', roughness: 0.85}), `hallwall|${w}`, (sh) => {
      sh.vertexShader = rep('varying vec2 vU;\n' + sh.vertexShader, '#include <begin_vertex>', `#include <begin_vertex>\n  vU = uv * vec2(${w.toFixed(1)}, ${H.toFixed(1)});`);
      sh.fragmentShader = rep(rep('varying vec2 vU;\n' + sh.fragmentShader, '#include <map_fragment>', `#include <map_fragment>
        { float q = fract(vU.x / 1.2), a = fwidth(vU.x / 1.2) + 1e-5; float gap = smoothstep(0.02 + a, 0.02, min(q, 1.0 - q)); diffuseColor.rgb *= (0.78 + 0.22 * step(0.5, fract(floor(vU.x / 1.2) * 0.5))) * (1.0 - 0.75 * gap); }`),
      '#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        totalEmissiveRadiance += vec3(0.0025, 0.030, 0.046) * (exp(-vU.y * 0.55) * 1.3 + 0.35 * exp(-(${H.toFixed(1)} - vU.y) * 0.5)) + vec3(0.030, 0.0042, 0.0) * exp(-vU.y * 1.6);`);
    });
    G.add(put(new THREE.PlaneGeometry(2 * X, H), wall(2 * X), 0, Y1, H / 2), put(new THREE.PlaneGeometry(2 * X, H), wall(2 * X), 0, Y0, H / 2, Math.PI), put(new THREE.PlaneGeometry(Y1 - Y0, H), wall(Y1 - Y0), -X, cy, H / 2, Math.PI / 2), put(new THREE.PlaneGeometry(Y1 - Y0, H), wall(Y1 - Y0), X, cy, H / 2, -Math.PI / 2));
    const roof = new THREE.Mesh(new THREE.PlaneGeometry(2 * X, Y1 - Y0), new THREE.MeshBasicMaterial({color: '#030A0E'}));
    roof.rotation.x = Math.PI / 2; roof.position.set(0, H, -cy);
    G.add(roof);
    // LED lines at the foot of the walls and across the roof
    const line = glow(b.orange, 2.6), cool = glow('#7FD6F2', 1.8), white = glow('#EAF6FA', 3.4), dark = patch(new THREE.MeshStandardMaterial({color: '#0A1116', roughness: 0.6, metalness: 0.4}), 'truss');
    for (const [w, x, y, r] of [[2 * X, 0, Y1 - 0.05, 0], [2 * X, 0, Y0 + 0.05, Math.PI]] as const) { this.lines.add(put(new THREE.PlaneGeometry(w, 0.07), line, x, y, 0.32, r)); G.add(put(new THREE.PlaneGeometry(w, 0.045), cool, x, y, H - 1.1, r)); }
    for (const [x, r] of [[-X + 0.05, Math.PI / 2], [X - 0.05, -Math.PI / 2]] as const) { this.lines.add(put(new THREE.PlaneGeometry(Y1 - Y0, 0.07), line, x, cy, 0.32, r)); G.add(put(new THREE.PlaneGeometry(Y1 - Y0, 0.045), cool, x, cy, H - 1.1, r)); }
    for (let i = 0; i < 6; i++) {
      const y = -7 + i * 7;
      this.roof.add(put(new THREE.BoxGeometry(2 * X, 0.22, 0.16), dark, 0, y, H - 0.5));
      for (const x of [-11, -4.2, 4.2, 11]) { const o = put(new THREE.PlaneGeometry(2.6, 0.14), white, x, y + 0.6, H - 0.62); o.rotation.x = Math.PI / 2; this.roof.add(o); }
    }
    // lamp posts of the court: outside the enclosure, heads over it
    const steel = patch(new THREE.MeshStandardMaterial({color: '#15191D', roughness: 0.4, metalness: 0.8}), 'lamppost'), led = glow('#FBFDFF', 9);
    for (const s of ['left', 'right'] as Side[]) for (const y of [3.0, 17.0]) {
      const x = s === 'left' ? -5.22 : 5.22, a = s === 'left' ? 1 : -1;
      const p = put(new THREE.BoxGeometry(0.1, 6.2, 0.1), steel, x, y, 3.1), arm = put(new THREE.BoxGeometry(0.9, 0.08, 0.08), steel, x + a * 0.35, y, 6.2), h = put(new THREE.BoxGeometry(0.62, 0.07, 0.5), steel, x + a * 0.75, y, 6.15), l = put(new THREE.PlaneGeometry(0.54, 0.42), led, x + a * 0.75, y, 6.11);
      l.rotation.x = Math.PI / 2;
      p.castShadow = false;
      this.sides[s].add(p, arm, h, l);
    }
    // brand: low boards behind the back glass, plates with the logo high on the end walls
    const board = (w: number, h: number) => {
      const c = document.createElement('canvas'); c.width = 2048; c.height = Math.round((2048 * h) / w);
      const g = c.getContext('2d')!, W = c.width, HH = c.height;
      g.fillStyle = b.deep; g.fillRect(0, 0, W, HH);
      const gr = g.createLinearGradient(0, 0, W, 0); gr.addColorStop(0, 'rgba(0,104,143,0)'); gr.addColorStop(0.5, 'rgba(0,136,186,.55)'); gr.addColorStop(1, 'rgba(0,104,143,0)');
      g.fillStyle = gr; g.fillRect(0, 0, W, HH);
      g.fillStyle = b.orange; g.fillRect(0, HH - HH * 0.09, W, HH * 0.09);
      const chev = (x: number, dir: number, a: number) => { g.globalAlpha = a; g.beginPath(); const t = HH * 0.16, q = HH * 0.28, y0 = HH * 0.2, y1 = HH * 0.76, m = (y0 + y1) / 2; g.moveTo(x, y0); g.lineTo(x + dir * t, y0); g.lineTo(x + dir * (t + q), m); g.lineTo(x + dir * t, y1); g.lineTo(x, y1); g.lineTo(x + dir * q, m); g.closePath(); g.fill(); g.globalAlpha = 1; };
      for (let i = 0; i < 5; i++) { g.fillStyle = b.orange; chev(W * 0.04 + i * HH * 0.42, 1, 0.25 + 0.15 * i); chev(W * 0.96 - i * HH * 0.42, -1, 0.25 + 0.15 * i); }
      g.fillStyle = '#FFFFFF'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `800 ${Math.round(HH * 0.46)}px "Barlow Condensed", Inter, sans-serif`; (g as unknown as {letterSpacing: string}).letterSpacing = `${Math.round(HH * 0.05)}px`;
      g.fillText('CONSTRUYE EL PUNTO', W / 2, HH * 0.47);
      const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
      const m = new THREE.MeshBasicMaterial({map: t}); m.color.setScalar(0.62);
      return m;
    };
    const bm = board(9.6, 0.86);
    this.sides.far.add(put(new THREE.PlaneGeometry(9.6, 0.86), bm, 0, 21.6, 0.5), put(new THREE.BoxGeometry(9.7, 0.92, 0.12), dark, 0, 21.68, 0.48));
    this.sides.near.add(put(new THREE.PlaneGeometry(9.6, 0.86), bm, 0, -1.6, 0.5, Math.PI), put(new THREE.BoxGeometry(9.7, 0.92, 0.12), dark, 0, -1.68, 0.48));
    const img = logo.image as {width: number; height: number}, ar = img.width / img.height;
    const plate = (h: number) => {      // white rounded plate, logo inside in its own proportions
      const pw = h * ar + 0.55, ph = h + 0.55, r = 0.22, s = new THREE.Shape(), g = new THREE.Group();
      s.moveTo(-pw / 2 + r, -ph / 2); s.lineTo(pw / 2 - r, -ph / 2); s.quadraticCurveTo(pw / 2, -ph / 2, pw / 2, -ph / 2 + r); s.lineTo(pw / 2, ph / 2 - r); s.quadraticCurveTo(pw / 2, ph / 2, pw / 2 - r, ph / 2); s.lineTo(-pw / 2 + r, ph / 2); s.quadraticCurveTo(-pw / 2, ph / 2, -pw / 2, ph / 2 - r); s.lineTo(-pw / 2, -ph / 2 + r); s.quadraticCurveTo(-pw / 2, -ph / 2, -pw / 2 + r, -ph / 2);
      const back = new THREE.Mesh(new THREE.ShapeGeometry(s, 10), new THREE.MeshBasicMaterial({color: new THREE.Color(0.80, 0.82, 0.83)}));
      const lm = new THREE.MeshBasicMaterial({map: logo, transparent: true, depthWrite: false}); lm.color.setScalar(0.86);
      const l = new THREE.Mesh(new THREE.PlaneGeometry(h * ar, h), lm); l.position.z = 0.02; l.renderOrder = 1;
      const halo = new THREE.Mesh(new THREE.ShapeGeometry(s, 10), glow(b.orange, 1.6)); halo.scale.set(1.045, 1.055, 1); halo.position.z = -0.03;
      g.add(halo, back, l);
      return g;
    };
    const a = plate(2.1); a.position.set(0, 6.2, -(Y1 - 0.12)); G.add(a);
    const c = plate(2.1); c.position.set(0, 6.2, -(Y0 + 0.12)); c.rotation.y = Math.PI; G.add(c);
    const d = plate(2.1); d.position.set(-X + 0.12, 5.6, -10); d.rotation.y = Math.PI / 2; G.add(d);
    const e = plate(2.1); e.position.set(X - 0.12, 5.6, -10); e.rotation.y = -Math.PI / 2; G.add(e);
    this.plates.push(a, c, d, e);
  }
  /** 'plates' leaves the logo plates of the walls out of a shot that would cut them or show the logo twice; 'lines' the line on the floor around the
   *  court and the LED at the foot of the walls, 'roof' the roof lights where they would run through a title */
  hide(h: Hide[], camHeight = 0) { this.roof.visible = camHeight < 9.2 && !h.includes('roof'); this.lines.visible = !h.includes('lines'); this.floorLine.value = h.includes('lines') ? 0 : 1; for (const p of this.plates) p.visible = !h.includes('plates'); for (const k of Object.keys(this.sides) as Side[]) this.sides[k].visible = !h.includes(k); }
}
