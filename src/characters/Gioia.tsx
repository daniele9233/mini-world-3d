import { useThree } from '@react-three/fiber';
import { useEffect } from 'react';
import { PerspectiveCamera } from 'three';
import { fetchJson, loadGltf } from '../components/assets';
import { setDone, setProgress } from '../components/loading';
import { ORDER, engine } from '../physics/loop';
import { useGame } from '../store/game';
import { QUALITY } from '../store/quality';
import { parseAnimMeta } from './clips';
import { GioiaRig } from './rig';

export const MODEL_URL = '/models/gioia.glb';
export const FALLBACK_URL = '/models/gioia_fallback.glb';
export const META_URL = '/models/gioia_anim.json';

/** The one Gioia of the game, for the director, the dev hooks and the tests. */
export const gioia = {
  rig: null as GioiaRig | null,
  /** Which file was loaded. */
  source: '',
};

export function Gioia() {
  const scene = useThree((s) => s.scene);
  const camera = useThree((s) => s.camera);

  useEffect(() => {
    let dead = false;
    let rig: GioiaRig | null = null;
    let off: (() => void) | null = null;
    void (async () => {
      const progress = (f: number) => setProgress('gioia', f * 0.9);
      let source = MODEL_URL;
      let gltf = await loadGltf(MODEL_URL, progress).catch((e: unknown) => {
        console.warn('[olw] gioia.glb could not be read, using the approved fallback', e);
        return null;
      });
      if (!gltf) {
        source = FALLBACK_URL;
        gltf = await loadGltf(FALLBACK_URL, progress);
      }
      const meta = parseAnimMeta(await fetchJson(META_URL));
      if (dead || !gltf) {
        if (!gltf) console.error('[olw] no character model found');
        setDone('gioia');
        return;
      }
      rig = new GioiaRig(gltf, meta, { hairShadow: QUALITY[useGame.getState().quality].hairShadow });
      scene.add(rig.root);
      gioia.rig = rig;
      gioia.source = source;
      const cam = camera as PerspectiveCamera;
      off = engine.onFrame(ORDER.character, (dt) => rig!.update(dt, cam));
      setDone('gioia');
    })();
    const unsub = useGame.subscribe(
      (s) => s.quality,
      (q) => gioia.rig?.setHairShadow(QUALITY[q].hairShadow),
    );
    return () => {
      dead = true;
      unsub();
      off?.();
      if (rig) {
        scene.remove(rig.root);
        rig.dispose();
      }
      gioia.rig = null;
    };
  }, [scene, camera]);
  return null;
}
