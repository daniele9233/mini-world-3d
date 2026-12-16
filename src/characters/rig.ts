/**
 * Gioia in the world: model, materials, animation, foot IK, head look-at, lean, blink, hair sway, fade.
 * Plain class (no React) so that it can be stepped by the engine and by tests at any rate.
 */
import { BufferAttribute, Group, Matrix4, Quaternion, Vector3, type Bone, type Object3D, type PerspectiveCamera } from 'three';
import type { GLTF } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { player } from '../physics/player';
import { emit } from '../store/events';
import { runtime } from '../store/runtime';
import { globeFlight } from '../story/globeFlight';
import { vespa } from '../story/vespa';
import { Animator, type Motion } from './animator';
import { prepareClips, type AnimMeta, type ClipName } from './clips';
import { makeGioiaMaterial, makeGioiaState, partOf, type GioiaEyes } from './gioiaMaterial';
import { lookChain, makeLeg, probeGround, rotateWorld, solveTwoBone, type Leg, type TwoBoneChain } from './ik';

const _q = new Quaternion();
const _q2 = new Quaternion();
const _v = new Vector3();
const _a = new Vector3();
const _left = new Vector3();
const _fwd = new Vector3();
const _head = new Vector3();
const _dir = new Vector3();
const _one = new Vector3(1, 1, 1);
const Z = new Vector3(0, 0, 1);
const RIDER_SIDES = [['Left', 1], ['Right', -1]] as const;
// The scooter points along -Z, while Gioia's model points along +Z.
const RIDER_ORIENTATION = new Quaternion().setFromAxisAngle(new Vector3(0, 1, 0), Math.PI);
const _riderUp = new Vector3();
const _gripRight = new Vector3();
const _handForward = new Vector3();
const _handNormal = new Vector3();
const _wrist = new Vector3();
const _elbowBend = new Vector3();
const _handBasis = new Matrix4();

const towards = (v: number, t: number, rate: number, dt: number) => v + (t - v) * (1 - Math.exp(-rate * dt));
const smooth = (a: number, b: number, x: number) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};
const clamp = (x: number, a: number, b: number) => Math.min(b, Math.max(a, x));

export interface GioiaOptions {
  hairShadow: boolean;
  /** Eyelids for models without the approved face projection (see GioiaEyes). */
  eyes?: GioiaEyes | null;
}

export class GioiaRig {
  readonly root = new Group();
  readonly animator: Animator;
  readonly bones: Record<string, Bone> = {};
  /** This Gioia's own shader state (blink, fade, outfit change). */
  readonly state = makeGioiaState();
  private readonly legs: Leg[] = [];
  private readonly arms: Partial<Record<'Left' | 'Right', TwoBoneChain>> = {};
  private readonly look: (Bone | null)[];
  private readonly hair: Object3D[] = [];
  private lean = 0;
  private pitchLean = 0;
  private lastSpeed = 0;
  private accel = 0;
  private ikW = 0;
  private drop = 0;
  private yaw = 0;
  private pitch = 0;
  private lookW = 0;
  private blinkIn = 1.5;
  private blinkT = -1;
  private readonly sway = new Vector3();
  private readonly swayV = new Vector3();
  private time = 0;
  private speedS = 0;
  /** A world point she looks at (memories, the camera), or null. */
  interest: Vector3 | null = null;
  /** Seat height minus the 0.45 m the sit clips were made for: the hips go up or down by this much. */
  seatOffset = 0;
  forceBlink: number | null = null;
  /** No footstep, jump or landing sounds (the Gioia fading out during an outfit change). */
  muted = false;

  constructor(gltf: GLTF, meta: AnimMeta, opts: GioiaOptions) {
    const model = gltf.scene;
    this.root.name = 'Gioia';
    this.root.matrixAutoUpdate = false;
    this.root.add(model);
    model.traverse((o) => {
      if ((o as Bone).isBone) this.bones[o.name] = o as Bone;
      const mesh = o as import('three').SkinnedMesh;
      if (!mesh.isMesh) return;
      const src = mesh.material as import('three').MeshStandardMaterial;
      const part = partOf(src.name ?? '');
      if (src.map) src.map.anisotropy = 8;
      if (!mesh.geometry.getAttribute('color')) {
        const n = mesh.geometry.getAttribute('position').count;
        mesh.geometry.setAttribute('color', new BufferAttribute(new Float32Array(n * 4), 4));
      }
      mesh.material = makeGioiaMaterial(part, src.map ?? null, src.normalMap ?? null, this.state, opts.eyes ?? null);
      src.dispose();
      mesh.castShadow = part !== 'hair' || opts.hairShadow;
      mesh.receiveShadow = true;
      mesh.frustumCulled = false;
      if (part === 'hair') this.hair.push(mesh);
    });
    const b = this.bones;
    const clips = prepareClips(model, gltf.animations, meta, { left: b.LeftFoot ?? null, right: b.RightFoot ?? null });
    this.animator = new Animator(model, clips, meta.takeoff ?? 0.2);
    for (const [s] of RIDER_SIDES) {
      const up = b[`${s}UpLeg`];
      const mid = b[`${s}Leg`];
      const end = b[`${s}Foot`];
      if (up && mid && end) this.legs.push(makeLeg(up, mid, end, b[`${s}ToeBase`] ?? null, model));
      const shoulder = b[`${s}Arm`];
      const elbow = b[`${s}ForeArm`];
      const wrist = b[`${s}Hand`];
      if (shoulder && elbow && wrist) {
        this.arms[s] = { up: shoulder, mid: elbow, end: wrist, lengthA: elbow.position.length(), lengthB: wrist.position.length() };
      }
    }
    this.look = [b.Spine1 ?? null, b.Spine2 ?? null, b.Neck ?? null, b.Head ?? null];
  }

  setHairShadow(on: boolean): void {
    for (const h of this.hair) h.castShadow = on;
  }

  /** Outfit change: 1 appearing, -1 going away, 0 none; `t` 0..1 through the dotted dissolve. */
  setSwap(side: -1 | 0 | 1, t: number): void {
    this.state.uSwapIn.value = side;
    this.state.uSwapT.value = t;
  }

  /** Take the place of another Gioia (outfit change): same step, lean, gaze, blink, feet on the ground. */
  copyStateFrom(o: GioiaRig): void {
    this.animator.copyFrom(o.animator);
    this.lean = o.lean;
    this.pitchLean = o.pitchLean;
    this.lastSpeed = o.lastSpeed;
    this.accel = o.accel;
    this.ikW = o.ikW;
    this.drop = o.drop;
    this.yaw = o.yaw;
    this.pitch = o.pitch;
    this.lookW = o.lookW;
    this.blinkIn = o.blinkIn;
    this.blinkT = o.blinkT;
    this.sway.copy(o.sway);
    this.swayV.copy(o.swayV);
    this.time = o.time;
    this.speedS = o.speedS;
    this.interest = o.interest;
    this.seatOffset = o.seatOffset;
    this.forceBlink = o.forceBlink;
    this.legs.forEach((leg, i) => {
      const from = o.legs[i];
      if (!from) return;
      leg.lift = from.lift;
      leg.normal.copy(from.normal);
    });
  }

  play(name: ClipName, opts?: Parameters<Animator['play']>[1]): boolean {
    return this.animator.play(name, opts);
  }

  update(dt: number, camera: PerspectiveCamera): void {
    this.time += dt;
    const p = runtime.player;
    const c = player.controller;
    const riding = vespa.riding;

    // Hide walking avatar while flying inside the twin-engine aircraft!
    this.root.visible = !globeFlight.active;
    if (!this.root.visible) return;

    // ---- motion seen by the animation
    this.speedS = riding ? 0 : towards(this.speedS, p.speed, 14, dt);
    const motion: Motion = {
      speed: this.speedS,
      backpedal: riding ? false : player.intent.backpedal,
      grounded: riding ? true : p.grounded,
      airTime: riding ? 0 : p.airTime,
      jumped: riding ? false : (c?.jumped ?? false),
      landed: riding ? 0 : (c?.landed ?? 0),
      turnRate: riding ? 0 : p.turnRate,
    };
    if (c?.jumped && !this.muted) emit('jump', { surface: p.surface });
    if (c) {
      // Smooth continuous turning while walking (Abeto Messenger style), never freezing on the spot.
      c.turnClips = false;
      c.jumped = false;
      c.landed = 0;
      c.turnStarted = 0;
    }
    if (dt > 0) {
      this.accel = towards(this.accel, (this.speedS - this.lastSpeed) / dt, 6, dt);
      this.lastSpeed = this.speedS;
    }

    // ---- root: interpolated feet, facing, lean into turns (or seated saddle pose on Vespa!)
    if (riding) {
      this.lean = 0;
      this.pitchLean = 0;
      // Bank with the scooter and slide slightly toward the saddle nose in tight turns.
      _q.copy(vespa.quat).multiply(RIDER_ORIENTATION);
      _v.set(0, 0.14, 0.105 - 0.16 * Math.abs(vespa.steer)).applyQuaternion(vespa.quat).add(vespa.pos);
      this.root.matrix.compose(_v, _q, _one);
    } else {
      const roll = clamp(-0.065 * this.speedS * p.turnRate, -0.18, 0.18) * smooth(0.45, 2.2, this.speedS);
      this.lean = towards(this.lean, roll, 7.5, dt);
      this.pitchLean = towards(this.pitchLean, clamp(this.accel * 0.018, -0.07, 0.09), 5, dt);
      _q.copy(p.quat).multiply(_q2.setFromAxisAngle(Z, this.lean));
      this.root.matrix.compose(p.pos, _q, _one);
    }
    this.root.matrixWorldNeedsUpdate = true;

    // ---- animation
    this.animator.update(dt, motion);
    for (const e of this.animator.events) {
      if (this.muted) continue;
      if (e.type === 'step') emit('step', { foot: e.foot, strength: e.strength, surface: p.surface });
      else if (e.type === 'land') emit('land', { strength: e.strength, surface: p.surface });
    }
    this.animator.events.length = 0;
    this.root.updateMatrixWorld(true);

    _left.crossVectors(p.up, p.facing).normalize();
    _fwd.copy(p.facing);
    this.procedural(dt, camera);

    // ---- shader state
    this.blink(dt);
    this.swayHair(dt);
    this.state.uUp.value.copy(p.up);
    this.state.uFade.value = smooth(0.42, 0.85, runtime.camera.distance);
  }

  private procedural(dt: number, camera: PerspectiveCamera): void {
    const b = this.bones;
    if (vespa.riding) {
      _riderUp.set(0, 1, 0).applyQuaternion(vespa.quat);
      _left.set(-1, 0, 0).applyQuaternion(vespa.quat);
      const hips = b.Hips;
      if (hips && hips.parent) {
        _v.copy(_riderUp).multiplyScalar(-0.18);
        hips.parent.getWorldQuaternion(_q).invert();
        hips.position.add(_v.applyQuaternion(_q));
        hips.updateMatrixWorld(true);
      }
      if (b.Spine) {
        rotateWorld(b.Spine, _q.setFromAxisAngle(_left, 0.56 + 0.40 * Math.abs(vespa.steer)));
        rotateWorld(b.Spine, _q.setFromAxisAngle(_riderUp, vespa.steer * 0.50));
      }
      if (b.Spine1) rotateWorld(b.Spine1, _q.setFromAxisAngle(_left, 0.12));
      for (const [s, sign] of RIDER_SIDES) {
        const up = b[`${s}UpLeg`];
        const leg = b[`${s}Leg`];
        const foot = b[`${s}Foot`];
        if (up) {
          rotateWorld(up, _q.setFromAxisAngle(_left, -1.28));
          rotateWorld(up, _q.setFromAxisAngle(_fwd, sign * 0.12));
        }
        if (leg) rotateWorld(leg, _q.setFromAxisAngle(_left, 1.32));
        if (foot) rotateWorld(foot, _q.setFromAxisAngle(_left, -0.10));
      }
      this.headLook(dt, camera);
      this.gripHandlebar();
      return;
    }

    // Lean forward when speeding up, back when stopping.
    if (b.Spine && Math.abs(this.pitchLean) > 1e-3) rotateWorld(b.Spine, _q.setFromAxisAngle(_left, -this.pitchLean));

    // Air pose for rigs without jump clips: knees up, arms a little out.
    const air = this.animator.airPose;
    if (air > 0.01) {
      for (const [s, sign] of [
        ['Left', 1],
        ['Right', -1],
      ] as const) {
        const up = b[`${s}UpLeg`];
        const leg = b[`${s}Leg`];
        const arm = b[`${s}Arm`];
        if (up) rotateWorld(up, _q.setFromAxisAngle(_left, -0.55 * air));
        if (leg) rotateWorld(leg, _q.setFromAxisAngle(_left, 0.9 * air));
        if (arm) rotateWorld(arm, _q.setFromAxisAngle(_fwd, -sign * 0.35 * air));
      }
    }

    this.seatHeight();
    this.footIK(dt);
    this.headLook(dt, camera);
  }

  private seatHeight(): void {
    const k = this.animator.seatBlend * this.seatOffset;
    const hips = this.bones.Hips;
    if (!hips || Math.abs(k) < 1e-4 || !hips.parent) return;
    _v.copy(runtime.player.up).multiplyScalar(k);
    hips.parent.getWorldQuaternion(_q).invert();
    hips.position.add(_v.applyQuaternion(_q));
    hips.updateMatrixWorld(true);
  }

  private footIK(dt: number): void {
    const p = runtime.player;
    const want = p.grounded && this.animator.sitting === 'no' ? 1 - smooth(0.35, 1.4, this.speedS) : 0;
    this.ikW = towards(this.ikW, want, 8, dt);
    const hips = this.bones.Hips;
    if (this.ikW < 0.01 || !hips || this.legs.length < 2) {
      this.drop = 0;
      return;
    }
    // Ground under each ankle, relative to the feet of the controller.
    let low = 0;
    for (const leg of this.legs) {
      leg.end.getWorldPosition(_a);
      const hit = probeGround(_a, p.up, 0.55, 0.6, leg.hit);
      let lift = 0;
      if (hit.hit) {
        lift = clamp(_v.copy(hit.point).sub(p.pos).dot(p.up), -0.3, 0.32);
        leg.normal.copy(hit.normal);
      } else leg.normal.copy(p.up);
      leg.lift = towards(leg.lift, lift, 18, dt);
      low = Math.min(low, leg.lift);
    }
    this.drop = towards(this.drop, low, 14, dt);
    // Lower the pelvis so that the lower foot can reach.
    const parent = hips.parent;
    if (parent && Math.abs(this.drop) > 1e-4) {
      _v.copy(p.up).multiplyScalar(this.drop * this.ikW);
      parent.getWorldQuaternion(_q).invert();
      _v.applyQuaternion(_q);
      hips.position.add(_v);
      hips.updateMatrixWorld(true);
    }
    for (const leg of this.legs) {
      leg.end.getWorldPosition(_a);
      // The animation already sits on the pelvis drop: move the ankle by what is left.
      _a.addScaledVector(p.up, (leg.lift - this.drop) * this.ikW);
      solveTwoBone(leg, _a);
      // Foot flat on the ground, within 25 degrees.
      const n = leg.normal;
      const angle = Math.acos(clamp(n.dot(p.up), -1, 1));
      if (angle > 1e-3) {
        _v.crossVectors(p.up, n).normalize();
        rotateWorld(leg.end, _q.setFromAxisAngle(_v, Math.min(angle, 0.44) * this.ikW));
      }
    }
  }

  private gripHandlebar(): void {
    for (const [side, sign] of RIDER_SIDES) {
      const arm = this.arms[side];
      const grip = vespa.grips[side];
      if (!arm || !grip) continue;

      // The cylinder's local Y follows the grip. Gioia's hand Y runs from wrist to fingertips.
      _gripRight.set(0, 1, 0).applyQuaternion(grip.getWorldQuaternion(_q));
      _handForward.crossVectors(_riderUp, _gripRight).addScaledVector(_riderUp, -0.65).normalize();
      _handNormal.crossVectors(_gripRight, _handForward).normalize();
      _q2.setFromRotationMatrix(_handBasis.makeBasis(_gripRight, _handForward, _handNormal));
      // Put the palm against the rubber and solve the shoulder and elbow for the wrist behind it.
      grip.getWorldPosition(_wrist).addScaledVector(_riderUp, 0.018).addScaledVector(_handForward, -0.065);
      _elbowBend.copy(_riderUp).negate().addScaledVector(_left, sign * 0.55);
      solveTwoBone(arm, _wrist, _elbowBend);
      arm.end.quaternion.copy(arm.mid.getWorldQuaternion(_q).invert().multiply(_q2));
      arm.end.updateMatrixWorld(true);
    }
  }

  private headLook(dt: number, camera: PerspectiveCamera): void {
    const p = runtime.player;
    const head = this.bones.Head;
    if (!head) return;
    head.getWorldPosition(_head);
    let w = 1;
    if (this.interest) _dir.copy(this.interest).sub(_head);
    else {
      // Look where the camera looks; if the camera faces her, glance at it.
      _dir.set(0, 0, -1).applyQuaternion(camera.quaternion);
      if (_dir.dot(p.facing) < -0.35) {
        _dir.copy(camera.position).sub(_head);
        w = 0.75;
      } else _dir.multiplyScalar(10).add(camera.position).sub(_head);
    }
    const len = _dir.length();
    if (len < 1e-3) return;
    _dir.multiplyScalar(1 / len);
    const fwd = _dir.dot(p.facing);
    const side = _dir.dot(_left);
    let yaw = Math.atan2(side, fwd);
    const pitch = clamp(Math.asin(clamp(_dir.dot(p.up), -1, 1)), -0.42, 0.32);
    if (Math.abs(yaw) > 2.1) w = 0;
    yaw = clamp(yaw, -1.15, 1.15);
    const busy = this.animator.busy ? 0.35 : 1;
    const moving = 1 - 0.55 * smooth(1.5, 4.2, this.speedS);
    const target = w * busy * moving * (runtime.camera.ground > 0.5 || this.interest ? 1 : 0);
    this.lookW = towards(this.lookW, target, 3, dt);
    this.yaw = towards(this.yaw, yaw, 4.5, dt);
    this.pitch = towards(this.pitch, pitch, 4.5, dt);
    if (this.lookW < 0.01) return;
    const shares = vespa.riding ? [0, 0, 0.3, 0.44] : [0.1, 0.16, 0.3, 0.44];
    lookChain(this.look, shares, this.yaw * this.lookW, this.pitch * this.lookW, p.up, _left);
  }

  private blink(dt: number): void {
    if (this.forceBlink !== null) {
      this.state.uBlink.value = this.forceBlink;
      return;
    }
    this.blinkIn -= dt;
    if (this.blinkIn <= 0 && this.blinkT < 0) this.blinkT = 0;
    if (this.blinkT >= 0) {
      this.blinkT += dt;
      const d = 0.17;
      this.state.uBlink.value = Math.sin(Math.min(1, this.blinkT / d) * Math.PI);
      if (this.blinkT >= d) {
        this.blinkT = -1;
        this.state.uBlink.value = 0;
        this.blinkIn = Math.random() < 0.15 ? 0.12 : 2 + Math.random() * 3;
      }
    }
  }

  private swayHair(dt: number): void {
    if (dt <= 0) return;
    const s = this.speedS;
    const t = this.time;
    // Same spring as the approved version (model space: +Z forward, +Y up).
    _v.set(
      Math.sin(t * s * 2.6) * Math.min(1, s) * 0.01 + Math.sin(t * 1.3) * 0.003,
      Math.abs(Math.sin(t * s * 2.6)) * s * 0.004,
      -s * 0.008 - this.accel * 0.004,
    );
    this.swayV.addScaledVector(_v.sub(this.sway), 60 * dt).multiplyScalar(Math.exp(-6 * dt));
    this.sway.addScaledVector(this.swayV, dt);
    this.state.uSway.value.copy(this.sway);
  }

  dispose(): void {
    this.animator.dispose();
    this.root.traverse((o) => {
      const mesh = o as import('three').Mesh;
      if (!mesh.isMesh) return;
      mesh.geometry.dispose();
      const mat = mesh.material as import('three').ShaderMaterial;
      (mat.uniforms?.tC?.value as import('three').Texture | null)?.dispose();
      (mat.uniforms?.tN?.value as import('three').Texture | null)?.dispose();
      mat.dispose();
    });
  }
}

