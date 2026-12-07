/**
 * Dev-only 3D raycast object picker + 3D pin markers + post-processed annotated screenshot capture.
 * Active only when import.meta.env.DEV and game().pickMode === true.
 */
import { useFrame, useThree } from '@react-three/fiber';
import { useEffect, useMemo, useRef } from 'react';
import * as THREE from 'three';
import { upAt } from '../physics/planet';
import { useGame } from '../store/game';
import { useFeedback, worldToCorralejo, worldToPoleTuple } from './feedbackStore';

const AREA_NAMES = new Set([
  'piazza',
  'corralejo_p1',
  'corralejo_p1_trans',
  'corralejo_p2',
  'corralejo_p2_trans',
  'corralejo_p4',
  'corralejo_p4_trans',
  'corralejo_p5',
  'corralejo_p5_trans',
  'corralejo_p6',
  'corralejo_p6_trans',
  'p0_layout',
  'planet',
  'sea',
]);

const AREA_LABELS: Record<string, string> = {
  piazza: 'Piazza',
  corralejo_p1: 'Corralejo P1 (Dune/FV-104)',
  corralejo_p1_trans: 'Corralejo P1 (Riva/Vetro)',
  corralejo_p2: 'Corralejo P2 (Dune complete/FV-104)',
  corralejo_p2_trans: 'Corralejo P2 (Riva turchese)',
  corralejo_p4: 'Corralejo P4 (Av. Maritima)',
  corralejo_p4_trans: 'Corralejo P4 (Acqua/Vetro)',
  corralejo_p5: 'Corralejo P5 (Tapas Oscar / Calle Iglesia)',
  corralejo_p5_trans: 'Corralejo P5 (Vetri/Luci)',
  corralejo_p6: 'Corralejo P6 (Piazza ALE-HOP / Av. del Carmen)',
  corralejo_p6_trans: 'Corralejo P6 (Vetrine/Luci)',
  p0_layout: 'Placeholder P0 (volumi grigi)',
  planet: 'Terreno pianeta',
  sea: 'Mare',
};

function findArea(obj: THREE.Object3D): string {
  let cur: THREE.Object3D | null = obj;
  while (cur) {
    if (AREA_NAMES.has(cur.name)) return AREA_LABELS[cur.name] ?? cur.name;
    cur = cur.parent;
  }
  const m = obj.name.split('__')[0] ?? '';
  if (m === 'GROUND') return 'Terreno pianeta';
  if (m === 'WATER') return 'Mare';
  return 'Mondo 3D';
}

function isIgnored(obj: THREE.Object3D): boolean {
  let cur: THREE.Object3D | null = obj;
  while (cur) {
    if (cur.name === 'Gioia' || cur.name === 'OLW_INSPECTOR_PINS' || cur.name === 'Sky') return true;
    cur = cur.parent;
  }
  // Ignore the giant inverted sky sphere (no name or BackSide shader sphere)
  const mesh = obj as THREE.Mesh;
  if (mesh.isMesh) {
    const mat = mesh.material as THREE.Material | undefined;
    if (mat && mat.side === THREE.BackSide) return true;
    if (mesh.geometry?.type === 'SphereGeometry' && mesh.scale.x > 200) return true;
  }
  return false;
}

const _ray = new THREE.Raycaster();
const _ndc = new THREE.Vector2();
const _up = new THREE.Vector3();
const _n = new THREE.Vector3();
const _q = new THREE.Quaternion();
const _Y = new THREE.Vector3(0, 1, 0);
const _Z = new THREE.Vector3(0, 0, 1);

interface PendingShot {
  id: string;
  num: number;
  nx: number;
  ny: number;
}

export function WorldInspector3D() {
  const { gl, scene, camera } = useThree();
  const pickMode = useGame((s) => s.pickMode);
  const phase = useGame((s) => s.phase);
  const pins = useFeedback((s) => s.pins);
  const activeId = useFeedback((s) => s.activeId);
  const hover = useFeedback((s) => s.hover);

  const pendingShot = useRef<PendingShot | null>(null);
  const hoverRingRef = useRef<THREE.Mesh>(null);
  const downPos = useRef<{ x: number; y: number } | null>(null);
  const lastHoverTs = useRef(0);

  const active = import.meta.env.DEV && pickMode && phase === 'play';

  // Reusable small geometries/materials for 3D pins
  const assets = useMemo(() => {
    const stemGeo = new THREE.CylinderGeometry(0.025, 0.025, 0.72, 10);
    stemGeo.translate(0, 0.36, 0);
    const headGeo = new THREE.SphereGeometry(0.14, 16, 12);
    headGeo.translate(0, 0.76, 0);
    const ringGeo = new THREE.RingGeometry(0.14, 0.23, 28);
    const pinMat = new THREE.MeshBasicMaterial({ color: '#ff5247', depthTest: true });
    const pinMatActive = new THREE.MeshBasicMaterial({ color: '#ffd166', depthTest: true });
    const stemMat = new THREE.MeshBasicMaterial({ color: '#fff4e0', depthTest: true });
    const hoverMat = new THREE.MeshBasicMaterial({ color: '#ffd166', side: THREE.DoubleSide, transparent: true, opacity: 0.9, depthTest: false });
    return { stemGeo, headGeo, ringGeo, pinMat, pinMatActive, stemMat, hoverMat };
  }, []);

  useEffect(() => () => {
    assets.stemGeo.dispose();
    assets.headGeo.dispose();
    assets.ringGeo.dispose();
    assets.pinMat.dispose();
    assets.pinMatActive.dispose();
    assets.stemMat.dispose();
    assets.hoverMat.dispose();
  }, [assets]);

  const raycastAt = (clientX: number, clientY: number) => {
    const rect = gl.domElement.getBoundingClientRect();
    const nx = (clientX - rect.left) / rect.width;
    const ny = (clientY - rect.top) / rect.height;
    _ndc.set(nx * 2 - 1, -(ny * 2 - 1));
    _ray.setFromCamera(_ndc, camera);
    const hits = _ray.intersectObjects(scene.children, true);
    for (const h of hits) {
      if (!h.object.visible || isIgnored(h.object)) continue;
      if (h.distance > 260) continue;
      const area = findArea(h.object);
      const meshName = h.object.name || '(senza nome)';
      const matName = meshName.split('__')[0] || meshName;
      const normal = h.face ? h.face.normal.clone().transformDirection(h.object.matrixWorld).normalize() : upAt(h.point, new THREE.Vector3());
      return { hit: h, area, meshName, matName, normal, nx, ny };
    }
    return null;
  };

  useEffect(() => {
    const el = gl.domElement;
    if (!active) {
      el.style.cursor = '';
      useFeedback.getState().setHover(null);
      return;
    }
    el.style.cursor = 'crosshair';

    const onMove = (e: PointerEvent) => {
      const now = performance.now();
      if (now - lastHoverTs.current < 40) return;
      lastHoverTs.current = now;
      const res = raycastAt(e.clientX, e.clientY);
      if (!res) {
        useFeedback.getState().setHover(null);
        return;
      }
      const p = res.hit.point;
      useFeedback.getState().setHover({
        area: res.area,
        mesh: res.meshName,
        material: res.matName,
        instanceId: res.hit.instanceId ?? null,
        world: [+p.x.toFixed(3), +p.y.toFixed(3), +p.z.toFixed(3)],
        normal: [+res.normal.x.toFixed(3), +res.normal.y.toFixed(3), +res.normal.z.toFixed(3)],
        corralejo: worldToCorralejo(p),
      });
    };

    const onDown = (e: PointerEvent) => {
      if (e.button === 0) downPos.current = { x: e.clientX, y: e.clientY };
    };

    const onUp = (e: PointerEvent) => {
      if (e.button !== 0 || !downPos.current) return;
      const moved = Math.hypot(e.clientX - downPos.current.x, e.clientY - downPos.current.y);
      downPos.current = null;
      if (moved > 6) return;
      const res = raycastAt(e.clientX, e.clientY);
      if (!res) return;
      const p = res.hit.point;
      const fb = useFeedback.getState();
      const id = fb.addPin({
        area: res.area,
        mesh: res.meshName,
        material: res.matName,
        instanceId: res.hit.instanceId ?? null,
        world: [+p.x.toFixed(3), +p.y.toFixed(3), +p.z.toFixed(3)],
        pole: worldToPoleTuple(p),
        corralejo: worldToCorralejo(p),
        camera: [+camera.position.x.toFixed(3), +camera.position.y.toFixed(3), +camera.position.z.toFixed(3)],
      });
      const pin = useFeedback.getState().pins.find((x) => x.id === id);
      pendingShot.current = { id, num: pin?.num ?? 1, nx: res.nx, ny: res.ny };
    };

    el.addEventListener('pointermove', onMove);
    el.addEventListener('pointerdown', onDown);
    el.addEventListener('pointerup', onUp);
    return () => {
      el.style.cursor = '';
      el.removeEventListener('pointermove', onMove);
      el.removeEventListener('pointerdown', onDown);
      el.removeEventListener('pointerup', onUp);
      useFeedback.getState().setHover(null);
    };
  }, [active, gl, scene, camera]);

  // Update hover ring orientation + capture post-processed screenshot immediately after PostChain (priority 1 -> 2)
  useFrame(() => {
    if (hoverRingRef.current) {
      if (active && hover) {
        hoverRingRef.current.visible = true;
        _n.set(hover.normal[0], hover.normal[1], hover.normal[2]).normalize();
        hoverRingRef.current.position.set(hover.world[0], hover.world[1], hover.world[2]).addScaledVector(_n, 0.03);
        _q.setFromUnitVectors(_Z, _n);
        hoverRingRef.current.quaternion.copy(_q);
      } else {
        hoverRingRef.current.visible = false;
      }
    }

    const req = pendingShot.current;
    if (req) {
      pendingShot.current = null;
      try {
        const src = gl.domElement;
        const w = 960;
        const h = Math.max(1, Math.round((src.height / Math.max(1, src.width)) * w));
        const cv = document.createElement('canvas');
        cv.width = w;
        cv.height = h;
        const ctx = cv.getContext('2d');
        if (ctx) {
          ctx.drawImage(src, 0, 0, w, h);
          const px = req.nx * w;
          const py = req.ny * h;
          // Crisp annotated crosshair + pin number directly on the clicked pixel
          ctx.strokeStyle = '#ff4d42';
          ctx.lineWidth = 3;
          ctx.beginPath();
          ctx.arc(px, py, 20, 0, Math.PI * 2);
          ctx.stroke();
          ctx.beginPath();
          ctx.moveTo(px - 30, py);
          ctx.lineTo(px - 8, py);
          ctx.moveTo(px + 8, py);
          ctx.lineTo(px + 30, py);
          ctx.moveTo(px, py - 30);
          ctx.lineTo(px, py - 8);
          ctx.moveTo(px, py + 8);
          ctx.lineTo(px, py + 30);
          ctx.stroke();
          ctx.fillStyle = '#ff4d42';
          ctx.beginPath();
          ctx.arc(px + 22, py - 22, 13, 0, Math.PI * 2);
          ctx.fill();
          ctx.fillStyle = '#ffffff';
          ctx.font = 'bold 14px sans-serif';
          ctx.textAlign = 'center';
          ctx.textBaseline = 'middle';
          ctx.fillText(`#${req.num}`, px + 22, py - 21);
          const dataUrl = cv.toDataURL('image/jpeg', 0.84);
          useFeedback.getState().setPinShot(req.id, dataUrl);
        }
      } catch {
        // Ignore capture failure
      }
    }
  }, 2);

  if (!active) return null;

  return (
    <group name="OLW_INSPECTOR_PINS">
      <mesh ref={hoverRingRef} geometry={assets.ringGeo} material={assets.hoverMat} renderOrder={20} visible={false} />
      {pins.map((p) => {
        const pos = new THREE.Vector3(p.world[0], p.world[1], p.world[2]);
        upAt(pos, _up);
        const q = new THREE.Quaternion().setFromUnitVectors(_Y, _up);
        const isSel = p.id === activeId;
        return (
          <group key={p.id} position={pos} quaternion={q}>
            <mesh geometry={assets.stemGeo} material={assets.stemMat} renderOrder={19} />
            <mesh geometry={assets.headGeo} material={isSel ? assets.pinMatActive : assets.pinMat} renderOrder={19} />
          </group>
        );
      })}
    </group>
  );
}
