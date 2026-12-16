/**
 * Gioia's skin, hair and eyes: the shading approved on 1/12 (mondo/gioco/src/avatar.js), ported to three.js
 * ShaderMaterials that receive the sun shadow map and the light of the world through uniforms.
 *
 * Face, eyes, blink, curls: same formulas and constants as the approved version. What changed: the sky function now
 * comes from uniforms instead of the old world, the sun is multiplied by the shadow map (sampled a little towards the
 * sun so that her own curls do not shadow her face), and she can fade out when the camera gets inside her.
 *
 * Wiring for the world (see `gioiaLight`): sun direction, colour and intensity, ambient from above and from below,
 * sky colours for reflections, a 0..1 shadow factor (e.g. from baked probes) and how much the real-time shadow map
 * counts.
 */
import {
  Color,
  DoubleSide,
  ShaderMaterial,
  UniformsLib,
  UniformsUtils,
  Vector3,
  Vector4,
  type IUniform,
  type Texture,
} from 'three';

export type GioiaPart = 'hair' | 'head' | 'body';

/** Shared by every part. Change `.value`s, never replace the objects. */
export const gioiaLight = {
  /** Unit vector towards the sun (world). */
  uSunDir: { value: new Vector3(-0.816, 0.453, 0.358).normalize() },
  /** Linear colour of the sun as it lights her (radiance factor, about colour * intensity / PI of a three light). */
  uSunColor: { value: new Color(1.0, 0.62, 0.3).multiplyScalar(1.2) },
  /** 0..n multiplier of the sun (0 at night if the moon is not wanted). */
  uSunIntensity: { value: 0.8 },
  /** Ambient light from the sky above and from the ground below (linear radiance factors). */
  uAmbientUp: { value: new Color(0.36, 0.45, 0.83) },
  uAmbientDown: { value: new Color(0.73, 0.34, 0.27) },
  /** Ambient from the four horizontal directions of the piazza frame (ambient cube; baked probes). */
  uAmbientEast: { value: new Color(0.55, 0.4, 0.55) },
  uAmbientWest: { value: new Color(0.55, 0.4, 0.55) },
  uAmbientNorth: { value: new Color(0.55, 0.4, 0.55) },
  uAmbientSouth: { value: new Color(0.55, 0.4, 0.55) },
  /** East and north of the piazza frame at her position (world). */
  uAxisEast: { value: new Vector3(1, 0, 0) },
  uAxisNorth: { value: new Vector3(0, 0, -1) },
  /** Sky used by reflections (eyes, earrings, the sheen of the hair). */
  uSkyZenith: { value: new Color(0.25, 0.4, 0.75) },
  uSkyHorizon: { value: new Color(1.0, 0.65, 0.38) },
  /** 0..1: in the shade of something the shadow map does not know about (baked probes). */
  uShadow: { value: 1 },
  /** 0..1: how much the real-time shadow map darkens the sun. */
  uShadowMap: { value: 1 },
  /** Metres towards the sun where the shadow map is read: hides self-shadowing of curls on the face. */
  uShadowOffset: { value: 0.32 },
  uExposure: { value: 1 },
};

/** Per character state written by the animation every frame: one for each Gioia (outfit), never shared. */
export function makeGioiaState() {
  return {
    /** Local up of the character (world). */
    uUp: { value: new Vector3(0, 1, 0) },
    /** 0 open .. 1 closed. */
    uBlink: { value: 0 },
    /** Hair sway in model space (metres at the tips). */
    uSway: { value: new Vector3() },
    /** 1 visible .. 0 gone (dithered), when the camera is too close. */
    uFade: { value: 1 },
    /** Outfit change: progress 0..1 of the dotted dissolve. */
    uSwapT: { value: 0 },
    /** 1 the Gioia appearing, -1 the one going, 0 no change under way. Both use the same dots, so they never overlap. */
    uSwapIn: { value: 0 },
  };
}
export type GioiaState = ReturnType<typeof makeGioiaState>;

/**
 * Eyelids for a model without the approved face projection (the Tripo avatars): each eye is an almond between its two
 * corners, in bind-pose model metres seen from the front (x her left, y up); `top`/`bottom` are how far the lash line and
 * the lower lid are from the line of the corners. The lid comes down over it with the lashes, as on the v2.
 */
export interface GioiaEyes {
  right: { corners: [number, number, number, number]; top: number; bottom: number };
  left: { corners: [number, number, number, number]; top: number; bottom: number };
  /** Only surfaces in front of this z (model metres) are face: not the back of the head behind the eyes. */
  front: number;
  /** Linear albedo of the closed lid and of the lash line. */
  lid: [number, number, number];
  lash: [number, number, number];
}

const VERT = /* glsl */ `
varying vec3 vN, vW, vC; varying vec2 vU, vU1;
#ifdef OCCHI
varying vec3 vP;
#endif
attribute vec4 color;
#ifdef TESTA
attribute vec2 uv1;
#endif
uniform vec3 uSway, uSunDir; uniform float uShadowOffset;
#include <common>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
void main(){
  vU = uv; vC = color.rgb; vU1 = vec2(0., 1.);
#ifdef TESTA
  vU1 = uv1;
#endif
#ifdef OCCHI
  vP = position;
#endif
#include <beginnormal_vertex>
#include <skinbase_vertex>
#include <skinnormal_vertex>
#include <begin_vertex>
#ifdef HAIR
  transformed += uSway * uv.x;
#endif
#include <skinning_vertex>
  vec4 w = modelMatrix * vec4(transformed, 1.);
  vW = w.xyz; vN = normalize(mat3(modelMatrix) * objectNormal);
  vec4 mvPosition = viewMatrix * w;
  gl_Position = projectionMatrix * mvPosition;
  vec3 transformedNormal = normalMatrix * objectNormal;
  vec4 worldPosition = vec4(w.xyz + uSunDir * uShadowOffset, 1.);
#include <shadowmap_vertex>
}`;

const FRAG = /* glsl */ `
varying vec3 vN, vW, vC; varying vec2 vU, vU1;
uniform sampler2D tC, tN;
uniform vec3 uSunDir, uUp, uAmbientUp, uAmbientDown, uSunColor, uSkyZenith, uSkyHorizon;
uniform vec3 uAmbientEast, uAmbientWest, uAmbientNorth, uAmbientSouth, uAxisEast, uAxisNorth;
uniform float uExposure, uSunIntensity, uShadow, uShadowMap, uBlink, uFade, uSwapT, uSwapIn;
#ifdef OCCHI
varying vec3 vP;
uniform vec4 uEyeR, uEyeL, uEyeH; uniform float uEyeFront; uniform vec3 uLid, uLash;
// almond eye between two corners k.xy, k.zw: (u -1..1 along the corners, v metres below their line, half-height factor)
vec3 mandorla(vec2 p, vec4 k){ vec2 m=.5*(k.xy+k.zw), ax=k.zw-k.xy; float L=.5*length(ax); ax/=2.*L; vec2 dn=vec2(ax.y,-ax.x); if(dn.y>0.) dn=-dn; vec2 d=p-m; float u=dot(d,ax)/L; return vec3(u, dot(d,dn), sqrt(max(0.,1.-u*u))); }
// closed part of the lid over one eye: returns 1 lid, 0 lash line, -1 open (or not this eye)
float palpebra(vec2 p, vec4 k, vec2 tb, out float s){ vec3 q=mandorla(p,k); float top=-tb.x*q.z, bot=tb.y*q.z; s=0.; if(abs(q.x)>=1.||q.y<=top||q.y>=bot) return -1.; float edge=mix(top-.002,bot,uBlink); if(q.y>=edge) return -1.; s=clamp((q.y-top)/max(bot-top,1e-5),0.,1.); return smoothstep(0.,.0022,edge-q.y); }
#endif
#include <common>
#include <packing>
#include <bsdfs>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
vec3 skyCol(vec3 d){
  float e = dot(d, uUp);
  vec3 c = mix(uSkyHorizon, uSkyZenith, smoothstep(-.02, .62, e));
  c = mix(uAmbientDown, c, smoothstep(-.35, .02, e));
  float s = max(dot(d, uSunDir), 0.);
  return c + uSunColor * (pow(s, 6.) * .25 + pow(s, 60.) * .7);
}
vec3 bump(vec3 N, vec3 P, vec2 uv, vec3 m){ vec3 a=dFdx(P), b=dFdy(P); vec2 c=dFdx(uv), d=dFdy(uv); vec3 q=cross(b,N), r=cross(N,a); vec3 T=q*c.x+r*d.x, B=q*c.y+r*d.y; float k=1./sqrt(max(dot(T,T),dot(B,B))+1e-12); return normalize(T*k*m.x+B*k*m.y+N*m.z); }
// eye: ellipse in the face image; x > 0 inside, y = -1 top .. +1 bottom, z = horizontal
vec3 occhio(vec2 p, vec2 c, vec2 r, float tilt){ vec2 d=p-c; d.y+=d.x*tilt; d/=r; return vec3(1.-dot(d,d),d.y,d.x); }
void main(){
  if (uFade < .999 && fract(52.98*fract(dot(gl_FragCoord.xy, vec2(.0671, .00584)))) > uFade) discard;
  float dots = fract(52.98*fract(dot(gl_FragCoord.xy, vec2(.0671, .00584))));
  if ((uSwapIn > .5 && dots >= uSwapT) || (uSwapIn < -.5 && dots < uSwapT)) discard;
  vec3 uSun = uSunDir, uSunC = uSunColor, uAmbT = uAmbientUp, uAmbB = uAmbientDown, uSole = uSunColor * .85;
  float uSunK = uSunIntensity * uShadow * mix(1., getShadowMask(), uShadowMap);
  vec3 V=normalize(cameraPosition-vW), N=normalize(vN); if(!gl_FrontFacing) N=-N; vec3 alb; float skin=0., occ=0., hair=0., metal=0., cam=0.;
#ifdef HAIR
  alb=vC; hair=1.;
#elif defined(TESTA)
  skin=1.; vec3 tx=texture2D(tC,vU).rgb; vec2 p=vU; if(vU1.x>.3){ vec3 a=occhio(p,vec2(.306,.480),vec2(.100,.064),.10), b=occhio(p,vec2(.697,.483),vec2(.100,.064),-.10); vec3 e=a.x>b.x?a:b; if(e.x>.0){ occ=smoothstep(.0,.12,e.x); if(uBlink>.02){ float y=mix(-1.15,.96,uBlink); if(e.y<y){ float l=smoothstep(.0,.17,y-e.y); tx=mix(vec3(.030,.016,.013),vec3(.70,.385,.275)*(.86+.10*e.y),l); occ=0.; } } } }
  alb=mix(vC,tx,smoothstep(0.,1.,vU1.x)); metal=step(.5,1.-vU1.y); skin*=(1.-metal)*(1.-occ); if(metal<.5 && occ<.1 && ((dot(vC,vec3(1.))<.14 && vU1.x<.3) || (dot(alb,vec3(1.))<.22 && p.y<.21))){ hair=.6; skin=0.; }
#else
  alb=texture2D(tC,vU).rgb; vec3 m=texture2D(tN,vU).xyz*2.-1.;
#ifdef OCCHI
  if(uBlink>.02 && vP.z>uEyeFront){ float s; float l=palpebra(vP.xy,uEyeR,uEyeH.xy,s); if(l<0.) l=palpebra(vP.xy,uEyeL,uEyeH.zw,s); if(l>=0.){ alb=mix(uLash,uLid*(.9+.1*s),l); m=vec3(0.,0.,1.); } }
#endif
  skin=smoothstep(.10,.20,alb.r-alb.b)*smoothstep(.25,.4,alb.r)*step(alb.g,alb.r*.72); if(vC.r>.6){ alb=vec3(.60,.325,.235); skin=1.; m=vec3(0.,0.,1.); } N=bump(N,vW,vU,normalize(m)); cam=1.-skin;
#endif
  alb*=mix(vec3(1.),vec3(.93,.835,.765),skin); vec3 sunC=mix(uSunC,vec3(dot(uSunC,vec3(.36,.45,.19)))*vec3(1.22,1.,.78),hair*.62+skin*.22+cam*.25);
  float nl=dot(N,uSun), w=mix(smoothstep(-.10,.95,nl),smoothstep(-.50,.95,nl),max(skin,hair*.8)); vec3 nc=vec3(dot(N,uAxisEast),dot(N,uAxisNorth),dot(N,uUp)), w2=nc*nc; vec3 amb=(w2.x*(nc.x>0.?uAmbientEast:uAmbientWest)+w2.y*(nc.y>0.?uAmbientNorth:uAmbientSouth)+w2.z*(nc.z>0.?uAmbT:uAmbB))/max(w2.x+w2.y+w2.z,1e-4); float al=dot(amb,vec3(.33)); amb=mix(amb,vec3(al)*vec3(1.10,.99,.90),max(max(skin*.55,hair*.75),cam*.5));
  vec3 sss=mix(vec3(1.),vec3(1.12,.86,.74),skin*(1.-smoothstep(-.1,.55,nl))*.6); vec3 ir=amb+sunC*uSunK*w*sss; vec3 c=alb*ir; vec3 H=normalize(V+uSun); float f=pow(1.-clamp(dot(N,V),0.,1.),3.);
#ifdef HAIR
  float nh=max(dot(N,H),0.); c+=(alb*1.6+.016)*sunC*(pow(nh,9.)*.35+pow(nh,40.)*.16)*uSunK; c+=alb*amb*f*.9; c+=uSunC*vec3(1.,.72,.45)*pow(max(dot(-V,uSun),0.),2.)*f*.55*uSunK*(alb+.05); c+=alb*sunC*pow(max(dot(-V,uSun),0.),4.)*.5*uSunK;
#else
  float gl=occ>.3?150.:(skin>.4?18.:14.), ks=occ>.3?.9:(skin>.4?.06:.03); if(metal>.5){ gl=50.; ks=.9; c+=skyCol(reflect(-V,N))*(.18+.5*f)*(vC*1.5+.05); } c+=uSole*pow(max(dot(N,H),0.),gl)*ks*uSunK; c+=mix(skyCol(reflect(-V,N)),vec3(al)*vec3(1.2,.95,.8),.5)*f*(occ>.3?.18:hair>.5?.0:.20)*min(dot(ir,vec3(.33)),1.2); c+=uSunC*pow(max(dot(-V,uSun),0.),2.)*f*.40*uSunK*(alb+.06);
#endif
  gl_FragColor = vec4(c * uExposure, 1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`;

/** Approved part names in the GLB: capelli (curls), testa (head with the projected face), corpo (body). */
export function partOf(materialName: string): GioiaPart {
  const n = materialName.split('.')[0]!.toLowerCase();
  return n === 'capelli' ? 'hair' : n === 'testa' ? 'head' : 'body';
}

export function makeGioiaMaterial(
  part: GioiaPart,
  map: Texture | null,
  normalMap: Texture | null,
  state: GioiaState,
  eyes: GioiaEyes | null = null,
): ShaderMaterial {
  const uniforms: Record<string, IUniform> = {
    ...UniformsUtils.clone(UniformsLib.lights),
    ...gioiaLight,
    ...state,
    tC: { value: map },
    tN: { value: normalMap },
  };
  const occhi = part === 'body' && !!eyes;
  if (eyes && occhi) {
    uniforms.uEyeR = { value: new Vector4(...eyes.right.corners) };
    uniforms.uEyeL = { value: new Vector4(...eyes.left.corners) };
    uniforms.uEyeH = { value: new Vector4(eyes.right.top, eyes.right.bottom, eyes.left.top, eyes.left.bottom) };
    uniforms.uEyeFront = { value: eyes.front };
    uniforms.uLid = { value: new Vector3(...eyes.lid) };
    uniforms.uLash = { value: new Vector3(...eyes.lash) };
  }
  const m = new ShaderMaterial({
    name: `gioia-${part}`,
    uniforms,
    vertexShader: VERT,
    fragmentShader: FRAG,
    defines: part === 'hair' ? { HAIR: 1 } : part === 'head' ? { TESTA: 1 } : occhi ? { OCCHI: 1 } : {},
    side: DoubleSide,
    lights: true,
  });
  return m;
}
