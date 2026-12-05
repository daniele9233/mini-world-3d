// Cinematic post chain: MSAA HDR -> ambient occlusion -> bloom -> AgX + grade + vignette + grain.
import { useFrame, useThree } from '@react-three/fiber';
import { BlendFunction, BloomEffect, Effect, EffectComposer, EffectPass, RenderPass, ToneMappingEffect, ToneMappingMode, SMAAEffect } from 'postprocessing';
import { N8AOPostPass } from 'n8ao';
import { useEffect, useMemo } from 'react';
import * as THREE from 'three';
import type { Atmo } from './atmosphere';

const GRADE = /* glsl */ `
uniform vec3 uLift, uGain; uniform float uSat, uCon, uVig, uGrain, uExp, uT, uBars;
float hh(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)) + uT)*43758.5453); }
void mainImage(const in vec4 i, const in vec2 uv, out vec4 o){ vec3 c = pow(max(i.rgb, 0.), vec3(1./2.2)); c = c*uGain + uLift*(1.-c); float l = dot(c, vec3(.2126,.7152,.0722)); c = mix(vec3(l), c, uSat); vec3 sc = c*c*(3.-2.*c); c = mix(c, sc, uCon);
  vec2 q = uv-.5; q.x *= mix(1., resolution.x/resolution.y, .35); float v = smoothstep(.95,.30,length(q)); c *= mix(1.-uVig, 1., v); c += (hh(uv*resolution.xy)-.5)*uGrain; float bar = step(uBars, uv.y)*step(uBars, 1.-uv.y); o = vec4(pow(clamp(c,0.,1.), vec3(2.2))*bar, 1.); }`;

class GradeEffect extends Effect {
  constructor() {
    super('GradeEffect', GRADE, { blendFunction: BlendFunction.SRC, uniforms: new Map<string, THREE.Uniform>([['uLift', new THREE.Uniform(new THREE.Vector3())], ['uGain', new THREE.Uniform(new THREE.Vector3(1, 1, 1))], ['uSat', new THREE.Uniform(1)], ['uCon', new THREE.Uniform(1)], ['uVig', new THREE.Uniform(0.28)], ['uGrain', new THREE.Uniform(0.018)], ['uExp', new THREE.Uniform(1)], ['uT', new THREE.Uniform(0)], ['uBars', new THREE.Uniform(0)]]) });
  }
}

export interface PostSettings { ao: boolean; aoHalf: boolean; msaa: number; bloom: boolean; bars?: () => number }

export function PostChain({ atmo, settings }: { atmo: () => Atmo; settings: PostSettings }) {
  const { gl, scene, camera, size } = useThree();
  const fx = useMemo(() => {
    gl.toneMapping = THREE.NoToneMapping;
    const comp = new EffectComposer(gl, { frameBufferType: THREE.HalfFloatType, multisampling: settings.msaa });
    comp.addPass(new RenderPass(scene, camera));
    let ao: InstanceType<typeof N8AOPostPass> | null = null;
    if (settings.ao) { ao = new N8AOPostPass(scene, camera, size.width, size.height); const c = ao.configuration; c.aoRadius = 1.1; c.distanceFalloff = 0.6; c.intensity = 2.6; c.color = new THREE.Color(0.05, 0.035, 0.03); c.halfRes = settings.aoHalf; c.gammaCorrection = false; c.denoiseRadius = 8; ao.setQualityMode('Medium'); comp.addPass(ao); }
    const bloom = new BloomEffect({ luminanceThreshold: 1.0, luminanceSmoothing: 0.35, intensity: 0.55, mipmapBlur: true, radius: 0.72 });
    const tone = new ToneMappingEffect({ mode: ToneMappingMode.AGX }); const grade = new GradeEffect();
    if (settings.bloom) comp.addPass(new EffectPass(camera, bloom, tone, grade)); else comp.addPass(new EffectPass(camera, tone, grade));
    if (settings.msaa === 0) comp.addPass(new EffectPass(camera, new SMAAEffect()));
    return { comp, bloom, grade, ao };
  }, [gl, scene, camera, settings.ao, settings.aoHalf, settings.msaa, settings.bloom]);
  useEffect(() => { fx.comp.setSize(size.width, size.height); }, [fx, size]);
  useEffect(() => () => fx.comp.dispose(), [fx]);
  useFrame(({ clock }, dt) => {
    const a = atmo(), u = fx.grade.uniforms; gl.toneMappingExposure = a.exposure; fx.bloom.intensity = a.bloom; u.get('uSat')!.value = a.saturation; u.get('uCon')!.value = a.contrast; (u.get('uLift')!.value as THREE.Vector3).fromArray(a.lift); (u.get('uGain')!.value as THREE.Vector3).fromArray(a.gain); u.get('uT')!.value = clock.elapsedTime % 10; u.get('uBars')!.value = settings.bars?.() ?? 0;
    fx.comp.render(dt);
  }, 1);
  return null;
}
