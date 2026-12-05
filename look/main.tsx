import { Canvas, useThree } from '@react-three/fiber';
import { useEffect, useRef } from 'react';
import { createRoot } from 'react-dom/client';
import * as THREE from 'three';
import { installSoftShadows } from '../src/shaders/olw';
import { GOLDEN, type Atmo } from '../src/world/atmosphere';
import { PostChain } from '../src/world/PostChain';
import { WorldVisual } from '../src/world/WorldVisual';
function q0(k: string) { return new URLSearchParams(location.search).get(k); }

if (q0('pcss') !== '0') installSoftShadows(1);
const R = 90, q = new URLSearchParams(location.search); let time = +(q.get('time') ?? 0);
const l2w = (x: number, y: number, z: number) => { const d = Math.hypot(x, y), th = d / R, k = d > 1e-9 ? Math.sin(th) / d : 1 / R, h = R + z; return new THREE.Vector3(x * k * h, Math.cos(th) * h, -y * k * h); };
const w = window as never as Record<string, unknown>;
// shadow and sun focus: the pole while looking at the piazza (as approved), else the point looked at
const POLE = new THREE.Vector3(0, R, 0), FOCUS = POLE.clone(); const focus = () => FOCUS;

function Rig() {
  const { camera, gl } = useThree();
  useEffect(() => {
    const pose = (p: number[], l: number[], fov: number, u?: number[]) => { const a = l2w(p[0], p[1], p[2]), b = l2w(l[0], l[1], l[2]); if (Math.hypot(l[0], l[1]) < 40) FOCUS.copy(POLE); else FOCUS.copy(b); camera.up.copy(u ? l2w(u[0], u[1], u[2]) : a).normalize(); camera.position.copy(a); camera.lookAt(b); (camera as THREE.PerspectiveCamera).fov = fov; camera.updateProjectionMatrix(); };
    w.__look = { gl, setTime: (t: number) => { time = t; }, pose, info: () => ({ calls: gl.info.render.calls, triangles: gl.info.render.triangles }) };
    pose([3.6, -11, 1.75], [-1.2, 2, 2.6], 48);
  }, [camera, gl]);
  return null;
}
function App() {
  const atmo = useRef<Atmo>({ ...GOLDEN });
  return (
    <Canvas shadows={{ type: THREE.BasicShadowMap }} dpr={+(q.get('dpr') ?? 1)} gl={{ antialias: false, powerPreference: 'high-performance', preserveDrawingBuffer: true }} camera={{ fov: 48, near: 0.08, far: 900 }}>
      <Rig />
      <WorldVisual time={() => time} focus={focus} shadowSize={+(q.get('sm') ?? 4096)} onAtmo={a => { atmo.current = a; }} onReady={area => { if (q.get('inst') === '0') area.group.traverse(o => { if ((o as THREE.InstancedMesh).isInstancedMesh) o.visible = false; }); if (q.get('cast') === '0') area.group.traverse(o => { o.castShadow = false; }); setTimeout(() => { w.__ready = true; }, 2500); }} />
      <PostChain atmo={() => atmo.current} settings={{ ao: q.get('ao') !== '0', aoHalf: true, msaa: +(q.get('msaa') ?? 4), bloom: true }} />
    </Canvas>);
}
createRoot(document.getElementById('root')!).render(<App />);
