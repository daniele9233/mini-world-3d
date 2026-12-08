// Shared GLSL of the world materials: baked light decoding, layered plaster, wind, aerial perspective, soft contact-hardening shadows.
import * as THREE from 'three';

export const VERT_PARS = /* glsl */ `
attribute vec4 _tint;
#ifdef OLW_BAKED
attribute vec4 _ba; attribute vec4 _bb; attribute vec4 _bc;
#endif
#ifdef OLW_INST
attribute vec4 iTint; attribute vec4 iA; attribute vec4 iB; attribute vec4 iC;
#endif
varying vec4 vTint; varying vec4 vBA; varying vec3 vBB; varying vec3 vBC; varying vec3 vWP; varying vec2 vUvM;
uniform float uTime; uniform float uWind;
vec3 olwLin(vec3 c){ return pow(c, vec3(2.2)); }
vec3 olwWind(vec3 p, float flex){
  vec3 up = normalize(p); float g = sin(dot(p, vec3(.11,.07,.13)) - uTime*.55)*.5+.5; g = .35 + .65*g*g; float a = flex*flex*uWind*g;
  vec3 w = vec3(sin(uTime*1.7 + p.x*1.9 + p.z*.8), sin(uTime*2.3 + p.z*2.3 + p.y*.7)*.5, sin(uTime*1.3 + p.z*1.7 + p.x*.6));
  vec3 f = vec3(sin(uTime*7.1 + p.x*17. + p.z*11.), sin(uTime*8.3 + p.y*19.), sin(uTime*6.7 + p.z*15. + p.x*7.));
  vec3 d = w*.030 + f*.008; return (d - up*dot(d,up)*.6)*a;
}
`;

export const VERT_MAIN = /* glsl */ `
  vTint = vec4(olwLin(_tint.rgb), _tint.a); vUvM = uv;
  #ifdef OLW_BAKED
    vBA = vec4(_ba.rgb*_ba.rgb*1.5, _ba.a*_ba.a); vBB = _bb.rgb*_bb.rgb; vBC = _bc.rgb*_bc.rgb*4.;
  #else
    vBA = vec4(.6,.6,.6,.3); vBB = vec3(.12); vBC = vec3(0.);
  #endif
  #ifdef OLW_INST
    vTint.rgb *= olwLin(iTint.rgb); vBA = vec4(iA.rgb*iA.rgb*1.5, iA.a*iA.a); vBB = iB.rgb*iB.rgb; vBC = iC.rgb*iC.rgb*4.;
  #endif
  vec4 olwW = vec4(transformed, 1.);
  #ifdef USE_INSTANCING
    olwW = instanceMatrix * olwW;
  #endif
  olwW = modelMatrix * olwW; vWP = olwW.xyz;
`;

export const VERT_WIND = /* glsl */ `
  #ifdef OLW_WIND
    { vec3 olwD = olwWind(vWP, vTint.a); vWP += olwD; mvPosition.xyz += mat3(viewMatrix)*olwD; gl_Position = projectionMatrix * mvPosition; }
  #endif
`;

export const FRAG_PARS = /* glsl */ `
varying vec4 vTint; varying vec4 vBA; varying vec3 vBB; varying vec3 vBC; varying vec3 vWP; varying vec2 vUvM;
uniform vec3 uSkyC, uLobeC, uBounceC, uLampC, uSunDir, uSunC, uFogCool, uFogWarm, uZenith, uHorizon; uniform float uOrbit, uFogD, uTime, uGlow, uWindows, uEnvK;
#if defined(OLW_TEX) || defined(OLW_GROUNDTEX)
uniform sampler2D tC, tN, tR; uniform float uUv, uNK, uNeutral, uRoughK, uMetalK;
#endif
#ifdef OLW_GROUNDTEX
uniform sampler2D tG, tS, tSa;
#endif
#ifdef OLW_PLASTER
uniform sampler2D tG, tUC, tUN, tBC, tBN;
#endif
#ifdef OLW_GRUNGE
uniform sampler2D tG;
#endif
#ifdef OLW_SHALLOW
uniform sampler2D tG;
#endif
#ifdef OLW_SIGN
uniform sampler2D tSign;
#endif
#ifdef OLW_LEAF
uniform float uTrans;
#endif
vec3 olwN = vec3(0.,0.,1.); float olwRough = .6; float olwAO = 1.; float olwMetal = 0.;
vec3 olwIrr(){ return PI*(vBA.rgb*uSkyC + vBA.a*uLobeC + vBB*uBounceC + vBC*uLampC); }
float olwHash(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
`;

// albedo, roughness, tangent normal
export const FRAG_MAP = /* glsl */ `
#if defined(OLW_PLASTER)
  {
    vec2 m = vUvM;
    #ifdef OLW_FLIPV
      m.y = -m.y;
    #endif
    vec4 g1 = texture2D(tG, m*.235); vec4 g2 = texture2D(tG, m*.071 + .37); vec3 pc = texture2D(tC, m*uUv).rgb*2.; vec4 pr = texture2D(tR, m*uUv); vec3 pn = texture2D(tN, m*uUv).xyz*2.-1.;
    float over = vTint.a*1.12 - g1.r + (g2.b-.5)*.22; float e1 = smoothstep(0.,.035,over), e2 = smoothstep(.20,.27,over + (g1.b-.5)*.12);
    vec3 base = vTint.rgb*pc; float old = smoothstep(.50,.62,g2.b + (g1.b-.5)*.45); base = mix(base, base*vec3(1.10,1.07,1.02)+.015, old*.55); float fade = smoothstep(.46,.60,g2.g*.6+g1.b*.5); base = mix(base, base*vec3(.90,.88,.86), fade*.55);
    float leak = texture2D(tG, m*vec2(.29,.17)+.13).g; base *= 1. - leak*g2.b*.55; base *= 1. - .10*smoothstep(.55,.8,g1.a);
    float lip = smoothstep(-.06,-.004,over)*(1.-e1); base = mix(base, base*1.08+.010, lip*.7); float oy = vTint.a*1.12 - texture2D(tG, m*.235 + vec2(.0,.0026)).r + (g2.b-.5)*.22, ox = vTint.a*1.12 - texture2D(tG, m*.235 + vec2(.0026,.0)).r + (g2.b-.5)*.22; vec2 edge = vec2(smoothstep(0.,.05,ox) - e1, smoothstep(0.,.05,oy) - e1);
    vec3 un = texture2D(tUC, m*.55).rgb, br = texture2D(tBC, m*.45).rgb; vec3 unN = texture2D(tUN, m*.55).xyz*2.-1., brN = texture2D(tBN, m*.45).xyz*2.-1.;
    float inner = smoothstep(.10,0.,over)*e1; vec3 col = mix(base, un*(1.-.42*inner), e1); col = mix(col, br*(1.-.25*smoothstep(.34,.27,over)), e2);
    diffuseColor.rgb = col; olwN = mix(pn, unN, e1); olwN = mix(olwN, brN, e2); olwN.xy *= uNK; olwN.xy += clamp(edge, -1., 1.)*.9; olwRough = mix(pr.g*uRoughK, .95, e1); olwAO = mix(pr.r, .85, e1)*(1.-.35*inner);
  }
#elif defined(OLW_TEX)
  {
    vec2 m = vUvM*uUv;
    #ifdef OLW_FLIPV
      m.y = -m.y;
    #endif
    vec3 tc = texture2D(tC, m).rgb; vec4 r = texture2D(tR, m); olwN = texture2D(tN, m).xyz*2.-1.; olwN.xy *= uNK;
    diffuseColor.rgb = vTint.rgb*tc*mix(1., 2., uNeutral); olwRough = clamp(r.g*uRoughK, .04, 1.); olwAO = r.r; olwMetal = uMetalK;
    #ifdef OLW_GRUNGE
      vec4 g = texture2D(tG, m/uUv*.31); float d = clamp(vTint.a*(.35+1.1*g.b) - .12 + g.g*.25*vTint.a, 0., 1.); diffuseColor.rgb *= mix(vec3(1.), vec3(.60,.545,.47), d*.85); diffuseColor.rgb *= 1. + (g.b-.5)*.16; olwRough = mix(olwRough, .95, d*.6);
    #endif
  }
#else
  diffuseColor.rgb = vTint.rgb; olwRough = roughness; olwMetal = metalness;
#endif
`;

export const FRAG_NORMAL = /* glsl */ `
#if defined(OLW_TEX) || defined(OLW_PLASTER)
  {
    vec3 q0 = dFdx(-vViewPosition), q1 = dFdy(-vViewPosition); vec2 st0 = dFdx(vUvM), st1 = dFdy(vUvM); vec3 q1p = cross(q1, normal), q0p = cross(normal, q0); vec3 T = q1p*st0.x + q0p*st1.x, B = q1p*st0.y + q0p*st1.y; float det = max(dot(T,T), dot(B,B)); float s = det==0. ? 0. : inversesqrt(det);
    vec3 nn = normalize(T*(olwN.x*s) + B*(olwN.y*s) + normal*max(olwN.z,.2));
    normal = nn;
  }
#endif
`;

export const FRAG_LIGHTS_MAPS = /* glsl */ `
#if defined( RE_IndirectDiffuse )
  vec3 olwE = olwIrr()*olwAO;
  // At orbital distances the actual lanterns are subpixel. Integrate their warm spill
  // around the fountain, retaining baked occlusion and the silhouettes of the roofs.
  if (uOrbit > 0. && vWP.y > 80.) {
    float piazza = exp(-dot(vWP.xz,vWP.xz) / 310.) * (1. - smoothstep(5., 19., vWP.y - 90.));
    olwE += PI * vec3(1.55,.69,.21) * piazza * uOrbit * olwAO;
  }
  irradiance += olwE;
#endif
#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
  { float vis = clamp(dot(olwE, vec3(.3,.5,.2))/(PI*max(.05, dot(uSkyC+uLobeC*.3+uLampC*.15, vec3(.3,.5,.2)))), 0., 1.); vis = mix(.12, 1., vis*vis*(3.-2.*vis)); radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness )*vis*uEnvK; }
#endif
`;

export const FRAG_FOG = /* glsl */ `
  { vec3 olwV = vWP - cameraPosition; float dist = length(olwV); vec3 vd = olwV/max(dist,1e-3); float f = 1. - exp(-pow(dist*uFogD, 1.25)); float s = pow(clamp(dot(vd, uSunDir)*.5+.5, 0., 1.), 5.); gl_FragColor.rgb = mix(gl_FragColor.rgb, mix(uFogCool, uFogWarm, s), f*gl_FragColor.a); }
`;

/** Translucent two-sided lighting for leaves, petals and cloth. */
export const LEAF_DIRECT = /* glsl */ `
void RE_Direct_Leaf( const in IncidentLight dl, const in vec3 gp, const in vec3 gn, const in vec3 gv, const in vec3 gcn, const in PhysicalMaterial mt, inout ReflectedLight rl ) {
  RE_Direct_Physical( dl, gp, gn, gv, gcn, mt, rl );
  float back = saturate( dot( -gn, dl.direction ) ); float fwd = pow( saturate( dot( -gv, dl.direction ) ), 3. ); rl.directDiffuse += ( back*.9 + fwd*.35 )*dl.color*uTrans*BRDF_Lambert( mt.diffuseContribution )*vec3(1.15,1.08,.55);
}
#undef RE_Direct
#define RE_Direct RE_Direct_Leaf
`;

/** Percentage-closer soft shadows on the plain depth map (BasicShadowMap). */
export function installSoftShadows(penumbra = 1.0, blockers = 10, taps = 26) {
  const key = 'shadowmap_pars_fragment', src = THREE.ShaderChunk[key];
  const s = src.lastIndexOf('float getShadow( sampler2D shadowMap'); if (s < 0) { console.warn('olw: basic shadow chunk not found'); return; }
  const e = src.indexOf('#endif', src.indexOf('return mix( 1.0, shadow, shadowIntensity );', s));
  const fn = /* glsl */ `
    float olwIGN( vec2 p ){ return fract( 52.9829189*fract( dot( p, vec2( .06711056, .00583715 ) ) ) ); }
    vec2 olwVogel( int i, int n, float phi ){ float r = sqrt( ( float( i ) + .5 )/float( n ) ); float t = float( i )*2.399963 + phi; return vec2( cos( t ), sin( t ) )*r; }
    float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
      shadowCoord.xyz /= shadowCoord.w; shadowCoord.z += shadowBias; float shadow = 1.0;
      bool inF = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0 && shadowCoord.z <= 1.0;
      if ( inF ) {
        float phi = olwIGN( gl_FragCoord.xy )*PI2; float texel = 1./shadowMapSize.x; float search = shadowRadius*9.*texel; float bd = 0., bn = 0.;
        for ( int i = 0; i < ${blockers}; i ++ ) { float d = texture2D( shadowMap, shadowCoord.xy + olwVogel( i, ${blockers}, phi )*search ).r; float b = step( d, shadowCoord.z - .00002 ); bd += d*b; bn += b; }
        if ( bn > 0. ) { float pen = clamp( ( shadowCoord.z - bd/bn )*${(60 * penumbra).toFixed(1)}*shadowRadius, 1.1, 34. )*texel; float s2 = 0.;
          for ( int i = 0; i < ${taps}; i ++ ) { vec2 o = olwVogel( i, ${taps}, phi + 1.7 )*pen; s2 += step( shadowCoord.z - length( o )*.02, texture2D( shadowMap, shadowCoord.xy + o ).r ); }
          shadow = s2/float( ${taps} ); }
      }
      return mix( 1.0, shadow, shadowIntensity );
    }
`;
  THREE.ShaderChunk[key] = src.slice(0, s) + fn + '\n\t' + src.slice(e);
}
