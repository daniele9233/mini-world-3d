// Sky dome: gradient that follows the local up of the camera, sun glow, painterly clouds, stars and moon.
import * as THREE from 'three';
import { U } from './atmosphere';
import { ISLANDS_GLSL, horizonDip } from './islands';

const VS = /* glsl */ `varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * mat4(mat3(viewMatrix)) * vec4(position, 1.); gl_Position = p.xyww; }`;
const FS = /* glsl */ `precision highp float; varying vec3 vD; uniform vec3 uZenith,uMid,uHorizon,uSunGlow,uSunDir,uCloud,uCloudSh,uUp,uMoonDir; uniform float uSpace,uSunDisc,uStars,uTime,uNightK,uDip,uClear; uniform vec3 uIslN,uIslE; uniform float uIsl,uHorDeg;
${ISLANDS_GLSL}
float h3(vec3 p){ p = fract(p*vec3(.1031,.1030,.0973)); p += dot(p, p.yxz+33.33); return fract((p.x+p.y)*p.z); }
float n3(vec3 p){ vec3 i=floor(p), f=fract(p); f=f*f*f*(f*(f*6.-15.)+10.); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
float fbm(vec3 p){ float a=.5,s=0.; for(int i=0;i<6;i++){ s+=a*n3(p); p=p*2.03+vec3(7.1,3.3,1.7); a*=.5; } return s; }
void main(){ vec3 d = normalize(vD); float e = dot(d, uUp) + uDip; float sd = dot(d, uSunDir);
  vec3 c = mix(uMid, uZenith, smoothstep(.05, .75, e)); float warm = pow(clamp(sd*.5+.5,0.,1.), 2.2); vec3 hz = mix(mix(uMid, uHorizon, .45), uHorizon, warm); c = mix(hz, c, smoothstep(-.02, .34 + .16*warm, e)); c = mix(c, hz*.82, smoothstep(0., -.5, e));
  c += uSunGlow*(pow(max(sd,0.), 6.)*.18 + pow(max(sd,0.), 40.)*.30 + pow(max(sd,0.), 400.)*.9*uSunDisc);
  if(e > -.12){ vec3 t = normalize(cross(abs(uUp.x)<.9?vec3(1,0,0):vec3(0,0,1), uUp)), b = cross(uUp, t); float ee = max(e + .16, .06); vec2 q = vec2(dot(d,t), dot(d,b))/ee; float far = smoothstep(.0, .16, e+.06);
    vec3 p = vec3(q*.55 + uTime*.0022, 0.); float w = fbm(p*1.1 + 3.); float f = fbm(p*vec3(1.2,.85,1.) + w*1.4); float big = fbm(p*.45 + 11.); float cov = smoothstep(.50 + .17*uClear, .74 + .10*uClear, f*.72 + big*.42); float f2 = fbm(p*vec3(1.2,.85,1.) + w*1.4 + vec3(dot(uSunDir,t), dot(uSunDir,b), 0.)*.16);
    float lit = clamp(.55 + (f - f2)*3.2, 0., 1.); float th = smoothstep(.55, .95, f*.72 + big*.42); vec3 cc = mix(uCloudSh, uCloud, lit*.75 + .25*warm); cc += uSunGlow*pow(max(sd,0.), 8.)*(1.-th)*.5; c = mix(c, cc, cov*far*.86);
    float ci = smoothstep(.52,.80, fbm(vec3(q.x*.35+uTime*.0011, q.y*1.6, 5.))); c = mix(c, mix(uMid, uCloud, .6), ci*.22*(1. - .6*uClear)*far*(1.-cov)); }
  if(uStars > .01){ vec3 g = d*170.; vec3 id = floor(g); float r = h3(id); if(r > .985){ vec3 o = fract(g)-.5; float s = smoothstep(.34, .0, length(o)); c += vec3(.9,.95,1.1)*s*(r-.985)*66.*uStars*(.65+.35*sin(uTime*(1.+r*3.)+r*90.))*smoothstep(-.05,.25,e); }
    float md = dot(d, uMoonDir); float disc = smoothstep(.99925,.9994,md); c += vec3(.75,.82,1.)*(disc*(.75+.25*n3(d*90.)) + pow(max(md,0.),300.)*.18 + pow(max(md,0.),24.)*.05)*uNightK*1.6; }
  // Lobos and Lanzarote (islands.ts) on Corralejo's sea horizon: land seen through the haze of the sky behind it
  if (uIsl > .001) { float up = dot(d, uUp); float elv = degrees(asin(clamp(up, -1., 1.))) + uHorDeg;
    if (elv > -1.5 && elv < 5.) { float az = degrees(atan(dot(d, uIslE), dot(d, uIslN))); float hZ = lanzarote(az), hL = lobos(az), aa = max(fwidth(elv), 1e-4)*.7;
      float mZ = hZ > 0. ? smoothstep(hZ + aa, hZ - aa, elv) : 0., mL = hL > 0. ? smoothstep(hL + aa, hL - aa, elv) : 0.;
      if (mZ + mL > 0.) { float sunUp = dot(uSunDir, uUp); vec3 sH = uSunDir - uUp*sunUp + vec3(1e-5), dH = d - uUp*up + vec3(1e-5);
        float front = clamp(-dot(normalize(dH), normalize(sH))*.5 + .5, 0., 1.)*smoothstep(-.08, .30, sunUp);
        vec3 land = mix(uCloudSh, uCloud, front)*vec3(.40, .38, .37); vec3 cZ = mix(land, c, .58 + .16*smoothstep(34., 46., az)), cL = mix(land*.92, c, .40);
        if (uNightK > .01) { float cw = .30, id = floor(az/cw), r1 = fract(sin(id*91.7 + 3.1)*43758.5);          // Playa Blanca's lights, a few towards Puerto del Carmen
          float town = smoothstep(-7., -5., az)*(1. - smoothstep(10., 13., az)) + .35*smoothstep(40., 43., az)*(1. - smoothstep(54., 57., az));
          if (r1 < .75*town) { float ca = (id + .2 + .6*fract(r1*7.13))*cw, ce = .06 + .26*fract(r1*3.77); vec2 q = vec2(az - ca, elv - ce); float px = max(fwidth(az), 1e-4);
            cZ += vec3(1., .72, .42)*exp(-dot(q, q)/(px*px*1.3))*uNightK*(1.2 + .8*fract(r1*11.3)); } }
        c = mix(c, cZ, mZ*uIsl); c = mix(c, cL, mL*uIsl); } } }
  if (uSpace > 0.) {
    // World-fixed stars on two depth layers. They remain visible even looking straight down.
    float rCam = max(91., length(cameraPosition));
    float limb = sqrt(max(0., 1. - 8100. / (rCam*rCam)));
    float edge = max(0., limb + dot(d, cameraPosition/rCam));
    vec3 night = vec3(.0016,.0035,.011) + vec3(.014,.065,.17)*exp(-edge*83.);
    float belt = dot(d, normalize(vec3(.37,.86,-.28)));
    night += vec3(.016,.016,.035)*exp(-belt*belt*38.)*n3(d*7. + 13.);
    for(int i=0;i<2;i++){
      vec3 grid = d*(i==0 ? 103. : 184.);
      vec3 id = floor(grid);
      float lum = h3(id);
      if(lum > .978){
        vec3 q = fract(grid)-.5;
        float dist2 = dot(q,q);
        float size = i==0 ? 119. : 81.;
        float star = exp(-size*dist2) + .065*exp(-size*.16*dist2);
        vec3 tint = mix(vec3(.52,.74,1.),vec3(1.,.77,.53),h3(id+5.));
        night += tint*star*(i==0 ? 2.05 : .78)*(.87+.13*sin(lum*500. + uTime*1.6));
      }
    }
    c = mix(c, night, uSpace);
  }
  gl_FragColor = vec4(c, 1.); }`;

export interface SkyIslands { w: number; n: THREE.Vector3; e: THREE.Vector3 }
export function makeSky(): { mesh: THREE.Mesh; update: (cam: THREE.Camera, space?: number, isl?: SkyIslands) => void } {
  const flight = { value: 0 }, up = { value: new THREE.Vector3(0, 1, 0) }, dip = { value: 0.12 };
  const islW = { value: 0 }, islN = { value: new THREE.Vector3(0, 0, 1) }, islE = { value: new THREE.Vector3(1, 0, 0) }, horDeg = { value: 0 };
  const mat = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, side: THREE.BackSide, depthWrite: false, depthTest: true, toneMapped: false, uniforms: { ...U, uSpace: flight, uUp: up, uDip: dip, uIsl: islW, uIslN: islN, uIslE: islE, uHorDeg: horDeg } });
  const mesh = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 5), mat); mesh.frustumCulled = false; mesh.renderOrder = -10; mesh.name = 'sky';
  const cu = new THREE.Vector3(); return { mesh, update: (cam, space = 0, isl) => { flight.value = space; const r = cam.position.length(), far = THREE.MathUtils.smoothstep(r, 115, 170); up.value.copy(cam.position).normalize(); cu.set(0, 1, 0).applyQuaternion(cam.quaternion); up.value.lerp(cu, far).normalize(); dip.value = 0.13 + far * 0.55;
    islW.value = isl ? isl.w * (1 - far) : 0; if (isl && islW.value > 0) { islN.value.copy(isl.n); islE.value.copy(isl.e); horDeg.value = horizonDip(r); } } };
}
