/**
 * The light that marks a memory: a heart drawn by a single thread of warm light, like a long exposure of a sparkler,
 * with a soft halo and a few drifting sparks. Additive and HDR, so the world's bloom carries it.
 */
import {
  AdditiveBlending,
  BufferAttribute,
  BufferGeometry,
  CatmullRomCurve3,
  Color,
  Group,
  Matrix4,
  Mesh,
  PlaneGeometry,
  Points,
  Quaternion,
  ShaderMaterial,
  TubeGeometry,
  Vector3,
  type Camera,
} from 'three';

const HEART_HEIGHT = 0.24;

function heartCurve(): CatmullRomCurve3 {
  const pts: Vector3[] = [];
  const gap = 0.32;
  const n = 96;
  for (let i = 0; i <= n; i++) {
    // From just after the bottom tip, all the way round, to just before it: a stroke, not a closed outline.
    const t = Math.PI + gap / 2 + (i / n) * (Math.PI * 2 - gap);
    const x = 16 * Math.sin(t) ** 3;
    const y = 13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t);
    // A slight twist in depth makes it read as a thing in space, not a sticker.
    const z = Math.sin(t * 2) * 1.6;
    pts.push(new Vector3(x, y + 5, z).multiplyScalar(HEART_HEIGHT / 30));
  }
  return new CatmullRomCurve3(pts, false, 'centripetal');
}

const THREAD_V = /* glsl */ `
varying vec2 vUv; varying vec3 vN, vV;
void main(){ vUv = uv; vec4 w = modelMatrix * vec4(position, 1.); vN = normalize(mat3(modelMatrix) * normal); vV = normalize(cameraPosition - w.xyz); gl_Position = projectionMatrix * viewMatrix * w; }`;
const THREAD_F = /* glsl */ `
varying vec2 vUv; varying vec3 vN, vV;
uniform vec3 uColor, uHot; uniform float uTime, uGain, uBurst;
void main(){
  float u = vUv.x;
  float ends = smoothstep(0., .07, u) * smoothstep(1., .93, u);
  // a brighter bead of light travels along the thread
  float head = fract(uTime * .18);
  float d = abs(u - head); d = min(d, 1. - d);
  float bead = exp(-d * d * 900.) * 2.2;
  float rim = pow(1. - abs(dot(normalize(vN), vV)), 1.5);
  vec3 c = mix(uColor, uHot, .35 + .65 * (1. - rim)) * (1.15 + bead + uBurst * 3.);
  gl_FragColor = vec4(c * uGain * ends, 1.);
}`;

const HALO_V = /* glsl */ `
varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`;
const HALO_F = /* glsl */ `
varying vec2 vUv; uniform vec3 uColor; uniform float uGain, uTime;
void main(){
  vec2 p = vUv * 2. - 1.; float r = length(p);
  float g = exp(-r * r * 9.) * .55 + exp(-r * 3.6) * .12;
  g *= 1. + .08 * sin(uTime * 1.7);
  gl_FragColor = vec4(uColor * g * uGain * smoothstep(1., .75, r), 1.);
}`;

const SPARK_V = /* glsl */ `
attribute vec4 seed; uniform float uTime, uGain, uPx; varying float vA;
void main(){
  float t = fract(seed.w + uTime * (.05 + .07 * seed.z));
  float a = seed.x * 6.2831 + uTime * (.2 + .3 * seed.y);
  float r = .07 + .2 * seed.y;
  vec3 p = vec3(cos(a) * r, -.12 + t * .42, sin(a) * r);
  vec4 w = modelMatrix * vec4(p, 1.);
  vec4 mv = viewMatrix * w;
  vA = sin(t * 3.1416) * uGain;
  gl_PointSize = uPx * (.012 + .012 * seed.z) / max(.2, -mv.z);
  gl_Position = projectionMatrix * mv;
}`;
const SPARK_F = /* glsl */ `
varying float vA; uniform vec3 uColor;
void main(){ vec2 p = gl_PointCoord * 2. - 1.; float g = exp(-dot(p, p) * 4.); gl_FragColor = vec4(uColor * g * vA * 2.5, 1.); }`;

const additive = { transparent: true, depthWrite: false, blending: AdditiveBlending } as const;

const MAT = new Matrix4();
const _q = new Quaternion();
const _up = new Vector3();
const _to = new Vector3();
const _x = new Vector3();
const _z = new Vector3();

export class Mote {
  readonly group = new Group();
  private readonly thread: Mesh<TubeGeometry, ShaderMaterial>;
  private readonly halo: Mesh<PlaneGeometry, ShaderMaterial>;
  private readonly sparks: Points<BufferGeometry, ShaderMaterial>;
  private readonly heart = new Group();
  /** 0 hidden .. 1 shown. */
  private shown = 0;
  private want = 1;
  private burst = 0;
  private near = 0;
  seen = false;
  private t = Math.random() * 10;

  constructor(
    readonly id: string,
    readonly anchor: Vector3,
  ) {
    const color = new Color(1.0, 0.62, 0.36);
    const hot = new Color(1.0, 0.86, 0.66);
    this.thread = new Mesh(
      new TubeGeometry(heartCurve(), 260, 0.0042, 6, false),
      new ShaderMaterial({
        vertexShader: THREAD_V,
        fragmentShader: THREAD_F,
        uniforms: { uColor: { value: color }, uHot: { value: hot }, uTime: { value: 0 }, uGain: { value: 1 }, uBurst: { value: 0 } },
        ...additive,
      }),
    );
    this.halo = new Mesh(
      new PlaneGeometry(1.1, 1.1),
      new ShaderMaterial({
        vertexShader: HALO_V,
        fragmentShader: HALO_F,
        uniforms: { uColor: { value: color.clone().multiplyScalar(0.9) }, uGain: { value: 1 }, uTime: { value: 0 } },
        ...additive,
      }),
    );
    const n = 14;
    const seeds = new Float32Array(n * 4);
    for (let i = 0; i < seeds.length; i++) seeds[i] = Math.random();
    const g = new BufferGeometry();
    g.setAttribute('position', new BufferAttribute(new Float32Array(n * 3), 3));
    g.setAttribute('seed', new BufferAttribute(seeds, 4));
    this.sparks = new Points(
      g,
      new ShaderMaterial({
        vertexShader: SPARK_V,
        fragmentShader: SPARK_F,
        uniforms: { uColor: { value: hot }, uTime: { value: 0 }, uGain: { value: 1 }, uPx: { value: 900 } },
        ...additive,
      }),
    );
    for (const o of [this.thread, this.halo, this.sparks]) {
      o.frustumCulled = false;
      o.renderOrder = 20;
    }
    this.heart.add(this.thread);
    this.group.add(this.heart, this.halo, this.sparks);
    this.group.position.copy(anchor);
    this.group.name = `mote:${id}`;
  }

  /** Visible or not (locked memories are hidden, a lived one stays as a dimmer light). */
  setAvailable(v: boolean): void {
    this.want = v ? 1 : 0;
  }

  /** 0..1 how close the player is: it brightens a little. */
  setNear(v: number): void {
    this.near = v;
  }

  ignite(): void {
    this.burst = 1;
  }

  get visible(): boolean {
    return this.shown > 0.01;
  }

  update(dt: number, camera: Camera, up: Vector3, pixelRatioHeight: number): void {
    this.t += dt;
    this.shown += (this.want - this.shown) * (1 - Math.exp(-2.5 * dt));
    this.burst = Math.max(0, this.burst - dt * 0.7);
    this.group.visible = this.shown > 0.01;
    if (!this.group.visible) return;
    // Upright on the planet, gently turning towards the camera, breathing up and down.
    _up.copy(up);
    _to.copy(camera.position).sub(this.anchor);
    _to.addScaledVector(_up, -_to.dot(_up));
    if (_to.lengthSq() < 1e-6) _to.set(1, 0, 0).addScaledVector(_up, -_up.x);
    _z.copy(_to).normalize().applyAxisAngle(_up, Math.sin(this.t * 0.4) * 0.35);
    _x.crossVectors(_up, _z).normalize();
    _q.setFromRotationMatrix(MAT.makeBasis(_x, _up, _z));
    this.heart.quaternion.copy(_q);
    this.group.position.copy(this.anchor).addScaledVector(_up, Math.sin(this.t * 1.1) * 0.025);
    // Halo faces the camera.
    this.halo.quaternion.copy(camera.quaternion);
    const dim = this.seen ? 0.55 : 1;
    const pulse = 0.9 + 0.1 * Math.sin(this.t * 2.1);
    const gain = this.shown * dim * pulse * (1 + this.near * 0.35);
    const m = this.thread.material.uniforms;
    m.uTime!.value = this.t;
    m.uGain!.value = gain;
    m.uBurst!.value = this.burst;
    const h = this.halo.material.uniforms;
    h.uGain!.value = gain * (1 + this.burst * 2.5);
    h.uTime!.value = this.t;
    const s = this.sparks.material.uniforms;
    s.uTime!.value = this.t;
    s.uGain!.value = gain * (0.6 + this.burst * 2);
    s.uPx!.value = pixelRatioHeight;
    this.heart.scale.setScalar(1 + this.burst * 0.25);
  }

  dispose(): void {
    for (const o of [this.thread, this.halo, this.sparks]) {
      o.geometry.dispose();
      o.material.dispose();
    }
  }
}

