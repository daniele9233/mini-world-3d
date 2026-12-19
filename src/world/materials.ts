// Material factory driven by blender/materials/materials.json (same table as the Blender preview).
import * as THREE from 'three';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import TABLE from '../../blender/materials/materials.json';
import { FRAG_FOG, FRAG_LIGHTS_MAPS, FRAG_MAP, FRAG_NORMAL, FRAG_PARS, LEAF_DIRECT, VERT_MAIN, VERT_PARS, VERT_WIND } from '../shaders/olw';
import { U } from './atmosphere';
import { mezzaTexture, tagliata } from './pacchetti';
import { scarica } from './scarica';

interface Row { fam: string; set?: string; tex?: string; uv?: number; rough?: number; metal?: number; n?: number; neutral?: number; ds?: number; trans?: number; m?: string }
const table = TABLE as unknown as Record<string, Row>;

/** One holder per texture, shared by every material that uses it: replacing its value changes them all at once. */
type Posto = { value: THREE.Texture };
const cache = new Map<string, Posto>();
let loader: THREE.TextureLoader | null = null;
export const texBase = { value: '/textures/', ext: { c: '.jpg', n: '.png', r: '.jpg' } as Record<string, string> };
let maxAniso = 8;
export const setAnisotropy = (n: number) => { maxAniso = n; cache.forEach(({ value: t }) => { t.anisotropy = n; t.needsUpdate = true; }); };

let ktx2: KTX2Loader | null = null;
let renderer: THREE.WebGLRenderer | null = null;
const chieste = new Map<string, Promise<void>>();                          // textures already asked for
const daCompletare: { nome: string; parte: Uint8Array<ArrayBuffer> }[] = []; // shown at half size, waiting for the rest
/** Compressed textures (KTX2 / UASTC -> BC7 on desktop): about a quarter of the video memory of JPG/PNG. Call once with the renderer. */
export function useKTX2(gl: THREE.WebGLRenderer, on = true) {
  renderer = gl; chieste.clear(); daCompletare.length = 0;
  if (!on) { ktx2 = null; return; }
  ktx2 = new KTX2Loader().setTranscoderPath('/basis/').detectSupport(gl);
}
export const ktx2Active = () => ktx2 !== null;
const FAM_SET = new Set(['std', 'plaster', 'leaf', 'ground', 'beachsand', 'dunesand']);
/** The textures a material needs (same choices as makeMaterial). */
export function texturesOf(key: string): string[] {
  const d = table[key], out: string[] = []; if (!d) return out;
  if (d.set && FAM_SET.has(d.fam)) for (const k of ['c', 'n', 'r']) out.push(`${d.set}_${k}${texBase.ext[k]}`);
  if (d.fam === 'plaster') out.push('grunge.png', 'under_c.jpg', 'under_n.png', 'brick_c.jpg', 'brick_n.png');
  if (['std', 'shallow', 'seatyr', 'ground'].includes(d.fam)) out.push('grunge.png');
  if (d.fam === 'ground') out.push('soilfine_c.jpg', 'sand_c.jpg');
  if (d.fam === 'sign') out.push(d.tex ?? 'signs_c.png');
  return out;
}
const urlKtx2 = (nome: string) => texBase.value + nome.replace(/\.(jpg|png)$/, '.ktx2');
async function apri(nome: string, dati: ArrayBuffer): Promise<THREE.Texture> {
  const t = await new Promise<THREE.Texture>((ok, no) => void ktx2!.parse(dati, ok, no));
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = maxAniso; t.colorSpace = /_c\.(jpg|png)$/.test(nome) ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.needsUpdate = true; return t;
}
async function carica(nome: string): Promise<void> {
  try {
    const b = await scarica(urlKtx2(nome) + 'a'); if (!b) return;       // falls back to JPG/PNG
    const parte = new Uint8Array(b), meta = tagliata(parte);
    cache.set(nome, { value: await apri(nome, meta ? mezzaTexture(parte).buffer : parte.slice().buffer) });
    if (meta) daCompletare.push({ nome, parte });
  } catch (e) { console.warn('olw: texture not available as KTX2', nome, e); }
}
/** Loads (once) the textures of these materials, at half size: enough to show them. KTX2 only; JPG/PNG load lazily. */
export async function loadTextures(keys: Iterable<string>, onProgress?: (f: number) => void): Promise<void> {
  if (!ktx2) { onProgress?.(1); return; }
  const nomi = [...new Set([...keys].flatMap(texturesOf))]; let fatte = 0;
  await Promise.all(nomi.map(async n => { let p = chieste.get(n); if (!p) { p = carica(n); chieste.set(n, p); } await p; onProgress?.(++fatte / nomi.length); }));
}
/** Brings the textures shown so far to their full size, in the background: from then on they are the original files. */
export async function completeTextures(insieme = 3): Promise<void> {
  await Promise.all(Array.from({ length: insieme }, async () => {
    for (let x = daCompletare.shift(); x; x = daCompletare.shift()) {
      try {
        const b = await scarica(urlKtx2(x.nome) + 'b'); if (!b) continue;
        const tutto = new Uint8Array(x.parte.byteLength + b.byteLength); tutto.set(x.parte); tutto.set(new Uint8Array(b), x.parte.byteLength);
        const t = await apri(x.nome, tutto.buffer), posto = cache.get(x.nome)!, mezza = posto.value;
        renderer?.initTexture(t); posto.value = t; mezza.dispose();
      } catch (e) { console.warn('olw: texture stays at half size', x.nome, e); }
    }
  }));
}
export function tex(name: string, srgb = false, manager?: THREE.LoadingManager): Posto {
  const c = cache.get(name); if (c) return c;
  if (ktx2) console.warn('olw: texture not preloaded', name);
  loader ??= new THREE.TextureLoader(manager);
  const t = loader.load(texBase.value + name); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = maxAniso; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; const posto = { value: t }; cache.set(name, posto); return posto;
}
const setOf = (s: string) => ({ c: tex(s + '_c' + texBase.ext.c, true), n: tex(s + '_n' + texBase.ext.n), r: tex(s + '_r' + texBase.ext.r) });

export interface MatOpts { instanced?: boolean; baked?: boolean }

const FRAG_WINDOW = /* glsl */ `
  { vec2 p = vUvM; float fold = sin(p.x*46. + sin(p.y*2.3 + p.x*9.)*1.3)*.5 + .5; float side = smoothstep(.13, .30, abs(p.x) + .045*sin(p.y*1.9 + vWP.x)); float val = smoothstep(.0, .35, p.y);
    vec3 dark = mix(vec3(.020,.019,.021), vec3(.060,.045,.034), smoothstep(1.6, .1, p.y)); vec3 cloth = vec3(.52,.48,.41)*(.45 + .55*fold)*(.7 + .3*val); diffuseColor.rgb = mix(dark, cloth*.62, side*.8);
    float g = .55 + .45*smoothstep(.0, 1.5, p.y); vec3 warm = mix(vec3(1.,.58,.24)*1.25*g, vec3(1.,.70,.40)*(.55 + .45*fold)*.95, side*.85); totalEmissiveRadiance += warm*vTint.a*uWindows*.85; olwRough = .06; olwMetal = 0.; }
`;

const FRAG_GROUND = /* glsl */ `
  { vec3 nW = normalize((vec4(normalize(vNormal), 0.)*viewMatrix).xyz); vec3 up = normalize(vWP); vec3 w = pow(abs(nW), vec3(4.)); w /= w.x + w.y + w.z; float h = length(vWP) - 90.;
    #define TRI(t, k) (texture2D(t, vWP.yz*k)*w.x + texture2D(t, vWP.xz*k)*w.y + texture2D(t, vWP.xy*k)*w.z)
    vec4 g = TRI(tG, .031); vec3 mc = TRI(tC, .30).rgb, sc = TRI(tS, .26).rgb, nc = TRI(tSa, .22).rgb; float slope = 1. - clamp(dot(nW, up), 0., 1.);
    float bare = smoothstep(.55, .85, vTint.a*.75 + (g.b - .5)*.7 + slope*2.2); float sand = smoothstep(-.35, -.8, h + (g.b - .5)*.6);
    float ml = dot(mc, vec3(.3,.59,.11)); vec3 col = mix(mc*vTint.rgb*1.55, vTint.rgb*ml*2.6, .55)*mix(vec3(1.), vec3(1.12, 1.04, .78), smoothstep(.45, .75, g.r*.6 + g.b*.5)); col = mix(col, sc*vec3(1.05, .98, .9), bare); col = mix(col, nc*vec3(1.08, 1.02, .94), sand); col *= .88 + .24*g.b;
    diffuseColor.rgb = col; olwRough = mix(.95, .85, sand); olwAO = 1.; }
`;

const FRAG_WATER = /* glsl */ `
  { float dpt = vTint.a; vec3 deep = vec3(.010, .045, .085), shal = vec3(.06, .26, .26); diffuseColor.rgb = mix(shal, deep, smoothstep(.0, .55, dpt)); olwRough = .045; olwMetal = 0.;
    float foam = (1. - smoothstep(.0, .045, dpt))*(.55 + .45*sin(uTime*1.3 + length(vWP)*.0 + dot(vWP, vec3(.7, .3, .5))*2.)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.85, .86, .82), clamp(foam, 0., 1.)*.85); }
`;
const FRAG_WATER_N = /* glsl */ `
  { vec3 p = vWP*.6; float t = uTime; vec2 d1 = vec2(cos(p.x*1.3 + t*1.1 + p.z*.4), cos(p.z*1.1 - t*.9 + p.y*.3)); vec2 d2 = vec2(cos(p.y*3.1 - t*1.7 + p.x*.8), cos(p.x*2.7 + t*1.5 - p.z*.6)); vec2 d3 = vec2(cos(p.z*6.1 + t*2.3), cos(p.y*5.3 - t*2.1));
    float fadeW = clamp(1. - length(vWP - cameraPosition)/140., .08, 1.); vec2 sl = (d1*.045 + d2*.03 + d3*.016)*fadeW; vec3 q0 = dFdx(-vViewPosition), q1 = dFdy(-vViewPosition); vec3 tt = normalize(q0 - normal*dot(q0, normal)), bb = cross(normal, tt); normal = normalize(normal + tt*sl.x + bb*sl.y); }
`;

// sunlit Canarian beach sand: dry rippled golden sand with subtle quartz glints -> glossy wet swash sand at the waterline (vTint.a = wetness)
const FRAG_BEACHSAND = /* glsl */ `
  { vec2 m = vUvM*uUv;
    #ifdef OLW_FLIPV
      m.y = -m.y;
    #endif
    vec3 tc = texture2D(tC, m).rgb; vec3 tc2 = texture2D(tC, m*.23 + vec2(.37, .61)).rgb;
    vec4 r = texture2D(tR, m); olwN = texture2D(tN, m).xyz*2.-1.;
    float wet = clamp(vTint.a, 0., 1.);
    olwN.xy *= uNK * mix(1.0, 0.30, wet);
    vec3 sand = vTint.rgb * mix(tc, tc2, .32) * 2.0;
    sand *= mix(vec3(1.0), vec3(.58, .52, .43), wet);
    // subtle sun sparkle on dry quartz grains
    vec2 cell = floor(vUvM * 48.); float sp = step(.965, olwHash(cell));
    vec3 Vw = normalize(cameraPosition - vWP); float gl = sp * (1. - wet) * pow(max(dot(normalize(Vw + uSunDir), normalize(vWP)), 0.), 24.);
    sand += uSunC * gl * .045;
    diffuseColor.rgb = sand;
    olwRough = mix(clamp(r.g * uRoughK, .66, .98), .13, wet * wet);
    olwAO = mix(r.r, 1.0, wet * .55); olwMetal = 0.; }
`;

// cream-white Corralejo dune sand: wind-oriented ripples (multi-scale, zero repetition), discrete sunlit quartz glints, glossy wet swash at shore (vTint.a = wetness)
const FRAG_DUNESAND = /* glsl */ `
  { vec2 m = vUvM*uUv;
    #ifdef OLW_FLIPV
      m.y = -m.y;
    #endif
    vec3 tc = texture2D(tC, m).rgb; vec3 tc2 = texture2D(tC, m*.19 + vec2(.41, .29)).rgb;
    vec4 r = texture2D(tR, m); vec3 n1 = texture2D(tN, m).xyz*2.-1.; vec3 n2 = texture2D(tN, m*.27 + vec2(.17, .53)).xyz*2.-1.;
    float wet = clamp(vTint.a, 0., 1.);
    olwN = normalize(vec3((n1.xy*.78 + n2.xy*.32) * uNK * mix(1.0, 0.28, wet), 1.0));
    vec3 sand = vTint.rgb * mix(tc, tc2, .36) * 2.0;
    sand *= mix(vec3(1.0), vec3(.56, .51, .42), wet);
    // crisp subtle quartz grain glints in sunlit dry dune crests
    vec2 cell = floor(vUvM * 56.); float sp = step(.968, olwHash(cell));
    vec3 Vw = normalize(cameraPosition - vWP); float gl = sp * (1. - wet) * pow(max(dot(normalize(Vw + uSunDir), normalize(vWP)), 0.), 28.);
    sand += uSunC * gl * .055;
    diffuseColor.rgb = sand;
    olwRough = mix(clamp(r.g * uRoughK, .68, .98), .14, wet * wet);
    olwAO = mix(r.r, 1.0, wet * .55); olwMetal = 0.; }
`;

// shallow clear sea (Corralejo): transparent feathered waterline, turquoise Beer-Lambert absorption over sand & algae, caustics, shore foam, fades smoothly into sea.glb
const FRAG_SHALLOW = /* glsl */ `
  { float dpt = vTint.a; float edge = clamp(vTint.r, 0., 1.);
    vec3 up = normalize(vWP); vec3 ax = normalize(cross(up, vec3(0.,0.,1.))); vec3 ay = cross(up, ax); vec2 p = vec2(dot(vWP, ax), dot(vWP, ay));
    float t = uTime;
    float g1 = texture2D(tG, p*.083).b, g2 = texture2D(tG, p*.21 + .31).g, g3 = texture2D(tG, p*.047 + .7).r;
    float algae = smoothstep(.50, .64, g1*.72 + g3*.48 - dpt*.08) * smoothstep(.025, .12, dpt);
    vec3 sand = vec3(.74, .59, .37)*(.88 + .24*g2); vec3 bed = mix(sand, vec3(.058, .068, .034), algae*.86);
    float c = sin(p.x*3.4 + t*1.15 + sin(p.y*2.5 - t*.72)) + sin(p.y*3.9 - t*.95 + sin(p.x*2.1 + t*.55));
    float caus = pow(clamp(c*.25 + .5, 0., 1.), 5.0) * (1. - smoothstep(.04, .60, dpt)) * smoothstep(.008, .055, dpt);
    bed *= 1. + caus*1.95;
    vec3 ab = exp(-dpt*vec3(5.0, 1.32, 1.12)*2.05); vec3 scat = vec3(.026, .225, .245)*(1. - exp(-dpt*4.8));
    vec3 col = bed*ab*.95 + scat; col = mix(col, vec3(.012, .052, .095), smoothstep(.48, .90, dpt));
    // crisp lacy animated swash foam ribbon at the shoreline
    float sw = .008*sin(t*1.1 + p.x*.65 + g2*3.0);
    float fBand = (1. - smoothstep(.0, .056, max(dpt + sw, 0.))) * smoothstep(.0, .008, dpt + sw + .005);
    float lace = smoothstep(.22, .68, g2*.65 + .35*sin(p.x*4.5 - t*.9 + g1*5.0)*.5 + .5);
    float foam = clamp(fBand * (.52 + .65*lace), 0., 1.);
    col = mix(col, vec3(.93, .94, .91), foam*.92);
    float waterA = smoothstep(.002, .054, dpt + sw) * (.82 + .18*smoothstep(.06, .35, dpt));
    diffuseColor.rgb = col;
    diffuseColor.a = clamp(max(waterA, foam*.90) * edge, 0., 1.);
    olwRough = mix(.038, .68, foam); olwMetal = 0.; }
`;
const FRAG_SHALLOW_N = /* glsl */ `
  { vec3 p = vWP*1.45; float t = uTime;
    vec2 d1 = vec2(cos(p.x*1.6 + t*1.25 + p.z*.6), cos(p.z*1.4 - t*1.05 + p.y*.4));
    vec2 d2 = vec2(cos(p.y*3.4 - t*1.9 + p.x*1.1), cos(p.x*3.1 + t*1.65 - p.z*.8));
    vec2 d3 = vec2(cos(p.z*7.2 + t*2.5), cos(p.y*6.4 - t*2.2));
    float fadeW = clamp(1. - length(vWP - cameraPosition)/90., .10, 1.) * smoothstep(.005, .06, vTint.a);
    vec2 sl = (d1*.032 + d2*.022 + d3*.012)*fadeW;
    vec3 q0 = dFdx(-vViewPosition), q1 = dFdy(-vViewPosition); vec3 tt = normalize(q0 - normal*dot(q0, normal)), bb = cross(normal, tt);
    normal = normalize(normal + tt*sl.x + bb*sl.y); }
`;
// Tyrrhenian sea at Campo di Mare: flat sea with small waves over dark volcanic sand. Light turquoise on the shore, deep blue
// towards the horizon, white swash foam and thin breaking lines moving in, sun sparkles. vTint.a = signed depth / 3 m + .1 (so the
// waterline falls where it really is between two vertices), vTint.r = edge fade.
const FRAG_SEATYR = /* glsl */ `
  { float dpt = vTint.a - .1; float edge = clamp(vTint.r, 0., 1.); float t = uTime;
    vec3 up = normalize(vWP); vec3 ax = normalize(cross(up, vec3(0.,0.,1.))); vec3 ay = cross(up, ax); vec2 p = vec2(dot(vWP, ax), dot(vWP, ay));
    float g1 = texture2D(tG, p*.061 + vec2(t*.004, 0.)).b, g2 = texture2D(tG, p*.19 + .31).g, g3 = texture2D(tG, p*.033 - vec2(0., t*.003)).r;
    vec3 shal = vec3(.050, .235, .215), mid = vec3(.016, .105, .165), deep = vec3(.006, .040, .105);
    vec3 col = mix(shal, mid, smoothstep(.03, .32, dpt)); col = mix(col, deep, smoothstep(.30, .80, dpt));
    col *= .90 + .20*g3;                                              // slow patches of colour, as wind on the water
    vec3 sandW = vec3(.060, .052, .044);                              // wet dark sand seen through the first centimetres
    col = mix(sandW, col, smoothstep(.0, .05, dpt));
    // swash: the water slides up and back on the sand, a lacy white ribbon at its edge
    float sw = .010*sin(t*.85 + p.x*.31 + g2*2.4) + .004*sin(t*1.7 + p.y*.6);
    float fBand = (1. - smoothstep(.006, .060, max(dpt + sw, 0.))) * smoothstep(-.012, .002, dpt + sw);
    float lace = smoothstep(.25, .70, g2*.6 + .4*(.5 + .5*sin(p.x*3.7 - t*.8 + g1*6.)));
    float foam = fBand*(.55 + .6*lace) + (1. - smoothstep(.0, .11, max(dpt + sw*1.6, 0.)))*smoothstep(-.006, .01, dpt)*lace*.35;
    // small waves breaking: thin lines on the depth contours that move in towards the shore and fade
    float ph = dpt*70. + t*1.25 + g1*1.6; float wl = smoothstep(.86, .985, sin(ph)) * smoothstep(.17, .04, dpt) * smoothstep(.0, .025, dpt) * smoothstep(.22, .55, g2*.7 + g1*.5);
    foam = clamp(foam + wl*.85, 0., 1.);
    float dayK = clamp(dot(uSunC, vec3(.3, .5, .2))*.6, 0., 1.);       // at dusk the foam is grey, not a glowing line
    col = mix(col, vec3(.86, .88, .86)*mix(.30, 1., dayK), foam*mix(.7, .92, dayK));
    // sun sparkles on the ripples (sparse, twinkling, only by day)
    vec2 cell = floor(p*3.2); float h = fract(sin(dot(cell, vec2(127.1, 311.7)))*43758.5); float tw = .5 + .5*sin(t*(2.2 + h*4.) + h*40.);
    vec2 cf = fract(p*3.2) - .5; float spark = step(.955, h) * smoothstep(.22, .0, length(cf)) * tw*tw;
    float dc = length(vWP - cameraPosition); spark *= smoothstep(2., 5., dc) * (1. - smoothstep(30., 60., dc)) * smoothstep(.04, .2, dpt) * clamp(dot(uSunDir, up)*2., 0., 1.);
    totalEmissiveRadiance += uSunC * spark * .16;
    float waterA = smoothstep(-.002, .035, dpt + sw) * mix(.80, 1., smoothstep(.04, .25, dpt));
    diffuseColor.rgb = col; diffuseColor.a = clamp(max(waterA, foam*.95) * edge, 0., 1.);
    olwRough = mix(.05, .7, foam); olwMetal = 0.; }
`;
const FRAG_SEATYR_N = /* glsl */ `
  { vec3 p = vWP*1.1; float t = uTime;
    vec2 d1 = vec2(cos(p.x*1.2 + t*1.05 + p.z*.5), cos(p.z*1.0 - t*.85 + p.y*.35));
    vec2 d2 = vec2(cos(p.y*2.9 - t*1.6 + p.x*1.1), cos(p.x*2.6 + t*1.4 - p.z*.8));
    vec2 d3 = vec2(cos(p.z*6.3 + t*2.3 + p.x*.4), cos(p.y*5.7 - t*2.0));
    float dc = length(vWP - cameraPosition); float fadeW = clamp(1. - dc/110., .12, 1.) * smoothstep(.004, .05, vTint.a - .1);
    vec2 sl = (d1*.050 + d2*.032 + d3*.018)*fadeW;
    vec3 q0 = dFdx(-vViewPosition); vec3 tt = normalize(q0 - normal*dot(q0, normal)), bb = cross(normal, tt);
    normal = normalize(normal + tt*sl.x + bb*sl.y); }
`;
// shop signs: the atlas painted in tools (blender/scripts/olw/signs.py), uv = atlas coordinates
const FRAG_SIGN = /* glsl */ `
  { vec2 m = vUvM;
    #ifdef OLW_FLIPV
      m.y = 1. - m.y;
    #endif
    vec4 s = texture2D(tSign, m); diffuseColor.rgb = s.rgb*vTint.rgb; olwRough = roughness; olwMetal = 0.; }
`;

const FRAG_POOL = /* glsl */ `
  { diffuseColor.rgb = vec3(.010, .024, .021); olwRough = .025; olwMetal = 0.; }
`;
// fountain water: dark clear water, reflections of the warm facades below the horizon line and of the sky above, sun glints
const POOL_OUT = /* glsl */ `
  { vec3 Vv = normalize(vViewPosition); float NoV = clamp(dot(normal, Vv), 0., 1.); float Fr = .02 + .98*pow(1. - NoV, 5.);
    vec3 Rw = normalize((vec4(reflect(-Vv, normal), 0.)*viewMatrix).xyz); vec3 up = normalize(vWP); float e = dot(Rw, up);
    vec3 irr = olwIrr();
    #ifdef USE_ENVMAP
      vec3 refl = getIBLRadiance(Vv, normal, .015);
    #else
      vec3 facade = vec3(.72, .47, .33)*(irr*.30 + uSunC*.05); vec3 refl = mix(facade, mix(uHorizon, uZenith, smoothstep(.25, .85, e)), smoothstep(.16, .34, e));
    #endif
    vec3 body = vec3(.020, .034, .028)*irr*.55; float glint = pow(max(dot(Rw, uSunDir), 0.), 900.)*6.;
    gl_FragColor = vec4(body + refl*Fr*1.15 + uSunC*glint, clamp(.82 + Fr*.4, 0., 1.)); }
`;
const FRAG_POOL_N = /* glsl */ `
  { vec3 p = vWP; float t = uTime; float r = length(p.xz - vec2(0., 0.)); vec2 sl = vec2(0.);
    for (int i = 0; i < 4; i++) { vec2 dir = normalize(vec2(sin(float(i)*2.1 + .3), cos(float(i)*1.7 + .9))); float ph = dot(p.xz, dir)*(7. + float(i)*3.1) - t*(2.2 + float(i)*.7); sl += dir*cos(ph)*.018; }
    vec3 q0 = dFdx(-vViewPosition); vec3 tt = normalize(q0 - normal*dot(q0, normal)), bb = cross(normal, tt); normal = normalize(normal + tt*sl.x + bb*sl.y); }
`;

export function makeMaterial(key: string, o: MatOpts = {}): THREE.Material {
  const d = table[key] ?? { fam: 'flat', rough: 0.8 };
  const fam = d.fam, hasTex = !!d.set && ['std', 'plaster', 'leaf', 'ground', 'beachsand', 'dunesand'].includes(fam);
  const m = new THREE.MeshStandardMaterial({ roughness: d.rough ?? 0.7, metalness: d.metal ?? 0, side: d.ds || (o.instanced && key === 'ROOF') ? THREE.DoubleSide : THREE.FrontSide, envMapIntensity: 1 });
  m.name = key;
  const defines: Record<string, string> = {}; const uni: Record<string, THREE.IUniform> = {};
  if (ktx2 && cache.size) defines.OLW_FLIPV = '';
  if (o.baked) defines.OLW_BAKED = ''; if (o.instanced) defines.OLW_INST = '';
  if (hasTex) { const s = setOf(d.set!); if (fam !== 'ground') defines.OLW_TEX = ''; else defines.OLW_GROUNDTEX = ''; Object.assign(uni, { tC: s.c, tN: s.n, tR: s.r, uUv: { value: d.uv ?? 1 }, uNK: { value: d.n ?? 1 }, uNeutral: { value: d.neutral ?? 0 }, uRoughK: { value: d.rough ?? 1 }, uMetalK: { value: d.metal ?? 0 } }); }
  if (fam === 'plaster') { defines.OLW_PLASTER = ''; Object.assign(uni, { tG: tex('grunge.png'), tUC: tex('under_c.jpg', true), tUN: tex('under_n.png'), tBC: tex('brick_c.jpg', true), tBN: tex('brick_n.png') }); }
  else if (hasTex && fam === 'std') { defines.OLW_GRUNGE = ''; uni.tG = tex('grunge.png'); }
  if (fam === 'leaf') { defines.OLW_LEAF = ''; defines.OLW_WIND = ''; uni.uTrans = { value: d.trans ?? 0.4 }; }
  if (fam === 'ground') { Object.assign(uni, { tG: tex('grunge.png'), tS: tex('soilfine_c.jpg', true), tSa: tex('sand_c.jpg', true) }); }
  if (fam === 'seatyr') { defines.OLW_SHALLOW = ''; uni.tG = tex('grunge.png'); m.transparent = true; m.depthWrite = false; }
  if (fam === 'shallow') { defines.OLW_SHALLOW = ''; uni.tG = tex('grunge.png'); m.transparent = true; m.depthWrite = false; }
  if (fam === 'sign') { defines.OLW_SIGN = ''; uni.tSign = tex(d.tex ?? 'signs_c.png', true); }
  const glass = fam === 'glass';
  if (fam === 'pool') { m.transparent = true; m.depthWrite = false; }
  if (glass) { m.transparent = true; m.opacity = 0.03; m.premultipliedAlpha = true; m.depthWrite = false; m.side = THREE.DoubleSide; }
  m.defines = { ...(m.defines ?? {}), ...defines };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, uni);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VERT_PARS).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + VERT_MAIN).replace('#include <project_vertex>', '#include <project_vertex>\n' + VERT_WIND);
    if (!s.vertexShader.includes('attribute vec2 uv;')) s.vertexShader = s.vertexShader.replace('attribute vec4 _tint;', 'attribute vec4 _tint;');
    let f = s.fragmentShader.replace('#include <common>', '#include <common>\n' + FRAG_PARS);
    let map = fam === 'window' ? FRAG_WINDOW : fam === 'ground' ? FRAG_GROUND : fam === 'beachsand' ? FRAG_BEACHSAND : fam === 'dunesand' ? FRAG_DUNESAND : fam === 'water' ? FRAG_WATER : fam === 'shallow' ? FRAG_SHALLOW : fam === 'seatyr' ? FRAG_SEATYR : fam === 'sign' ? FRAG_SIGN : fam === 'pool' ? FRAG_POOL : FRAG_MAP;
    if (fam === 'lamp') map = 'diffuseColor.rgb = vTint.rgb*.25; totalEmissiveRadiance += vTint.rgb*vTint.a*uGlow*2.2; olwRough = .4;';
    f = f.replace('#include <map_fragment>', map).replace('#include <roughnessmap_fragment>', 'float roughnessFactor = olwRough;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = olwMetal;').replace('#include <normal_fragment_maps>', FRAG_NORMAL).replace('#include <lights_fragment_maps>', FRAG_LIGHTS_MAPS).replace('#include <fog_fragment>', FRAG_FOG);
    if (fam === 'ground') f = f.replace('#include <normal_fragment_maps>', '');
    if (fam === 'water') f = f.replace(FRAG_NORMAL, FRAG_WATER_N);
    if (fam === 'shallow') f = f.replace(FRAG_NORMAL, FRAG_SHALLOW_N);
    if (fam === 'seatyr') f = f.replace(FRAG_NORMAL, FRAG_SEATYR_N).replace('*vis*uEnvK; }', '*vis*uEnvK*mix(vec3(1.), vec3(.50, .68, .92), clamp(dot(uSunC, vec3(.3, .5, .2))*.6, 0., 1.)); }');   // by day the sea mirrors a deeper blue than the hazy horizon
    if (fam === 'pool') f = f.replace(FRAG_NORMAL, FRAG_POOL_N).replace('#include <opaque_fragment>', POOL_OUT);
    if (fam === 'leaf') f = f.replace('#include <lights_physical_pars_fragment>', '#include <lights_physical_pars_fragment>\n' + LEAF_DIRECT);
    if (glass) f = f.replace('#include <premultiplied_alpha_fragment>', 'gl_FragColor.rgb = totalSpecular*.55 + totalDiffuse*opacity; gl_FragColor.a = clamp(opacity + dot(totalSpecular, vec3(.3,.5,.2))*.3, 0., 1.);');
    s.fragmentShader = f;
  };
  m.customProgramCacheKey = () => `olw-${fam}-${Object.keys(defines).sort().join()}`;
  return m;
}
export const familyOf = (key: string) => table[key]?.fam ?? 'flat';
