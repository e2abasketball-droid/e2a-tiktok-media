// ENV_03 E2A TACTICAL STUDIO: the court alone in a dark room. Lines of the court give light, everything else steps back, so that graphics are read at once.
import * as THREE from 'three';
import {surface, lit} from '../../core/shaders/surface';
import {mesh} from '../../core/optimization/instancing';
import type {EnvironmentDef} from '../../core/scene/environment';
import {glow, plate} from '../../core/scene/signage';
import {studioMirror} from './mirrors.glsl';
import type {EnvGLSL} from '../../core/materials/library';
import type {Brand} from '../../branding';
export const studioMirrorOf = (b: Brand): EnvGLSL => studioMirror(b);
export const ENV_03: EnvironmentDef = {id: 'ENV_03', label: 'E2A tactical studio', rig: 'C_TACTICAL_STUDIO', mirror: {key: 'studio', code: ''},
  materials: (b) => ({turf: {color: '#' + new THREE.Color(b.court.turf).lerp(new THREE.Color('#1B2A30'), 0.45).getHexString(), dry: '#' + new THREE.Color(b.court.turfDry).lerp(new THREE.Color('#1B2A30'), 0.45).getHexString(), sand: '#4A6370', sandAmount: 0.18, wear: 0.2, lines: '#DDEFF6', glow: 0.55, laneK: 0.05}, steel: {color: '#0C1115', rough: 0.35, wear: 0}, glass: {edge: b.colors.signal, edgeGlow: 0.55, dust: 0.5, mirror: 0.9}, net: {color: '#3A5563', cell: 0.042, cord: 0.0024, rough: 0.8, metal: 0}}),
  build: ({brand: b, logo, courtDistance}) => {
    const G = new THREE.Group(), plates = new THREE.Group(), mir = studioMirror(b);
    // floor: fine metre grid that lives near the court and dies in the dark (hardly any gloss for the four lights: the rim lights drew large pale and orange spots beside the court)
    G.add(mesh(new THREE.PlaneGeometry(120, 120), surface({key: `studiofloor|${b.id}`, bump: 0, base: {color: '#070C10', roughness: 0.6, metalness: 0, specularIntensity: 0.05, envMapIntensity: 0.5}, decl: mir.code, paint: `
      vec2 P = vec2(W.x, -W.z); float dC = ${courtDistance}, a = max(fwidth(P.x), fwidth(P.y)) + 1e-5; vec2 g1 = abs(fract(P - 0.5) - 0.5), g5 = abs(fract(P / 5.0 - 0.5) - 0.5) * 5.0;
      float l1 = 1.0 - smoothstep(0.004, 0.004 + 1.5 * a, min(g1.x, g1.y)), l5 = 1.0 - smoothstep(0.008, 0.008 + 1.5 * a, min(g5.x, g5.y)); float die = exp(-dC * 0.20) * step(0.02, dC);
      emit += ${lit(b.colors.signal)} * die * (0.10 * l1 * keep(px, 0.10) + 0.26 * l5) + ${lit(b.colors.signal)} * 0.030 * exp(-dC * 0.35) * step(0.001, dC) + ${lit(b.colors.primary)} * 0.9 * exp(-pow((dC - 0.16) / 0.012, 2.0)); shut = 1.0 - 0.5 * exp(-max(dC, 0.0) / 0.12);`,
      finish: 'vec3 I = normalize(vSW - cameraPosition), R = reflect(I, vec3(0.0, 1.0, 0.0)); float F = 0.05 + 0.6 * pow(1.0 - max(-I.y, 0.0), 4.0); outgoingLight += envAt(vec3(vSW.x, -vSW.z, 0.0), vec3(R.x, -R.z, R.y), 0.03) * F * 0.5;'}), 0, 10, -0.012, {rx: -Math.PI / 2}));
    const dome = new THREE.Mesh(new THREE.SphereGeometry(60, 48, 24), new THREE.ShaderMaterial({side: THREE.BackSide, depthWrite: false, uniforms: {a: {value: new THREE.Color(b.colors.deep)}}, vertexShader: 'varying vec3 v; void main(){ v = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: 'varying vec3 v; uniform vec3 a; float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); } void main(){ vec3 r = normalize(v); float y = max(r.y, 0.0); vec3 c = a * (1.15 * exp(-y * 4.2) + 0.10) + vec3(0.0015, 0.0025, 0.0035); gl_FragColor = vec4(c + (h(gl_FragCoord.xy) - 0.5) * 0.0015, 1.0); }'})); dome.renderOrder = -10; dome.layers.enable(1); G.add(dome);
    const bars = new THREE.Group(); for (const x of [-3.4, 3.4]) bars.add(mesh(new THREE.PlaneGeometry(0.20, 18), glow('#EAF4F8', 5), x, 10, 9, {rx: Math.PI / 2, receive: false})); G.add(bars, plates);
    const p = plate(b, logo, 1.05, 0.5); p.position.set(0, 5.6, -31); plates.add(p);
    return {group: G, update: (_t, cam, hide) => { dome.position.set(cam[0], 0, -cam[1]); bars.visible = cam[2] < 8.8 && !hide.includes('roof'); plates.visible = !hide.includes('plates'); }};
  }};
