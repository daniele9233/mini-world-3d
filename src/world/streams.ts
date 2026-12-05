// Falling water of the fountain: thin tubes along the exported polylines with a flowing translucent shader, plus soft splash rings.
import * as THREE from 'three';
import { U } from './atmosphere';

export interface Stream { points: number[][]; width: number; kind: string }

const VS = /* glsl */ `varying vec2 vUv; varying vec3 vN, vW; void main(){ vUv = uv; vN = normalize(mat3(modelMatrix)*normal); vec4 w = modelMatrix*vec4(position,1.); vW = w.xyz; gl_Position = projectionMatrix*viewMatrix*w; }`;
const FS = /* glsl */ `precision highp float; varying vec2 vUv; varying vec3 vN, vW; uniform float uTime; uniform vec3 uSkyC, uSunC, uSunDir, uLampC; uniform float uGlow;
float h(vec2 p){ return fract(sin(dot(p, vec2(41.3, 289.1)))*43758.5); }
float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(h(i), h(i+vec2(1,0)), f.x), mix(h(i+vec2(0,1)), h(i+vec2(1,1)), f.x), f.y); }
void main(){ vec3 V = normalize(cameraPosition - vW); vec3 N = normalize(vN); float fres = pow(1. - abs(dot(N, V)), 2.); float flow = n(vec2(vUv.x*38. - uTime*7.5, vUv.y*6.)) * n(vec2(vUv.x*17. - uTime*5.1, vUv.y*3. + 4.));
  float a = clamp(.12 + fres*.55 + flow*.35, 0., .85) * smoothstep(0., .04, vUv.x) * (1. - smoothstep(.96, 1., vUv.x));
  vec3 H = normalize(V + uSunDir); float spec = pow(max(dot(N, H), 0.), 60.)*1.6; vec3 c = uSkyC*(.25 + .5*fres) + uSunC*spec*.35 + vec3(.85,.95,1.)*flow*.18*length(uSkyC) + uLampC*.03*uGlow;
  gl_FragColor = vec4(c, a); }`;

export function makeStreams(list: Stream[]): THREE.Group {
  const g = new THREE.Group(); g.name = 'streams';
  const mat = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, uniforms: U as unknown as Record<string, THREE.IUniform>, transparent: true, depthWrite: false, side: THREE.DoubleSide });
  for (const s of list) {
    if (s.points.length < 2) continue;
    const curve = new THREE.CatmullRomCurve3(s.points.map(p => new THREE.Vector3(p[0], p[1], p[2])));
    const geo = new THREE.TubeGeometry(curve, Math.max(8, s.points.length * 3), Math.max(.004, s.width * .5), 6, false);
    const m = new THREE.Mesh(geo, mat); m.renderOrder = 6; m.frustumCulled = true; g.add(m);
  }
  return g;
}
