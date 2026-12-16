import { useThree } from '@react-three/fiber';
import { useEffect } from 'react';
import { PerspectiveCamera, Vector3 } from 'three';
import { fetchJson, loadGltf } from '../components/assets';
import { setDone, setProgress } from '../components/loading';
import { ORDER, engine } from '../physics/loop';
import { game, useGame } from '../store/game';
import { QUALITY } from '../store/quality';
import { runtime } from '../store/runtime';
import { globeFlight } from '../story/globeFlight';
import { vespa } from '../story/vespa';
import { parseAnimMeta } from './clips';
import { LOOKS, WARDROBE, lookAt, type LookName } from './looks';
import { GioiaRig } from './rig';

/**
 * Avatar under trial: ?avatar=<name> loads public/avatar_prove/<name>.glb + <name>_anim.json (local files, kept out of
 * git) and keeps it everywhere: no outfit changes.
 */
const TRIAL = new URLSearchParams(globalThis.location?.search ?? '').get('avatar');
const AVATAR = TRIAL && /^[a-z0-9_-]{1,40}$/i.test(TRIAL) ? TRIAL : null;
export const MODEL_URL = AVATAR ? `/avatar_prove/${AVATAR}.glb` : LOOKS.v2.model;
export const FALLBACK_URL = '/models/gioia_fallback.glb';
export const META_URL = AVATAR ? `/avatar_prove/${AVATAR}_anim.json` : LOOKS.v2.meta;

/** Seconds of the dotted dissolve when she changes outfit in sight. */
export const SWAP_TIME = 0.5;
/** A move longer than this in one frame is a teleport: the camera cuts, so the outfit changes at once. */
const CUT = 3;

/** The one Gioia of the game, for the director, the dev hooks and the tests. */
export const gioia = {
  rig: null as GioiaRig | null,
  /** Which file was loaded. */
  source: '',
  /** Which outfit she wears now (one per place, see looks.ts). */
  look: 'v2' as LookName,
  /** True during the dotted dissolve of an outfit change. */
  swapping: false,
  /** Outfits loaded and ready to wear. */
  loaded: [] as LookName[],
};

interface Worn {
  rig: GioiaRig;
  source: string;
}

export function Gioia() {
  const scene = useThree((s) => s.scene);
  const camera = useThree((s) => s.camera);
  const gl = useThree((s) => s.gl);

  useEffect(() => {
    let dead = false;
    let off: (() => void) | null = null;
    const worn: Partial<Record<LookName, Worn>> = {};
    let active: LookName = 'v2';
    let going: GioiaRig | null = null;
    let swapT = 0;
    let wardrobe = !!AVATAR;
    const last = new Vector3();
    let lastSet = false;
    const cam = camera as PerspectiveCamera;
    const hairShadow = () => QUALITY[useGame.getState().quality].hairShadow;

    /** The other outfits, in the background once the game is on: the loading screen does not get longer. */
    async function loadWardrobe() {
      for (const look of WARDROBE) await loadLook(look);
    }

    async function loadLook(look: LookName) {
      if (dead) return;
      const l = LOOKS[look];
      const gltf = await loadGltf(l.model).catch(() => null);
      if (!gltf || dead) return;
      const meta = parseAnimMeta(await fetchJson(l.meta));
      if (dead) return;
      const rig = new GioiaRig(gltf, meta, { hairShadow: hairShadow(), eyes: l.eyes });
      // Compile her shaders now, off screen, instead of hitching when she first appears.
      await gl.compileAsync(rig.root, cam, scene).catch(() => undefined);
      if (dead) {
        rig.dispose();
        return;
      }
      worn[look] = { rig, source: l.model };
      gioia.loaded.push(look);
    }

    function wear(look: LookName, hidden: boolean) {
      const from = worn[active]!.rig;
      const next = worn[look]!;
      next.rig.copyStateFrom(from);
      scene.add(next.rig.root);
      active = look;
      gioia.rig = next.rig;
      gioia.source = next.source;
      gioia.look = look;
      if (hidden) {
        scene.remove(from.root);
        return;
      }
      going = from;
      from.muted = true;
      swapT = 0;
      next.rig.setSwap(1, 0);
      from.setSwap(-1, 0);
      gioia.swapping = true;
    }

    function frame(dt: number) {
      if (!wardrobe && game().phase !== 'loading') {
        wardrobe = true;
        void loadWardrobe();
      }
      const cur = worn[active]!.rig;
      const pos = runtime.player.pos;
      const cut = lastSet && pos.distanceTo(last) > CUT;
      last.copy(pos);
      lastSet = true;
      if (!AVATAR && !going) {
        const want = lookAt(runtime.player.pos, active);
        if (want !== active && worn[want]) {
          // In the plane she is hidden, and a teleport (a skipped flight, a landing) cuts the camera: change at once.
          // In sight: never while seated, riding or in a gesture.
          const hidden = globeFlight.active || cut;
          const free =
            game().phase !== 'memory' && cur.animator.sitting === 'no' && cur.animator.playing === null && !vespa.riding;
          if (hidden || free) wear(want, hidden);
        }
      }
      worn[active]!.rig.update(dt, cam);
      if (going) {
        going.update(dt, cam);
        swapT = Math.min(1, swapT + dt / SWAP_TIME);
        worn[active]!.rig.setSwap(1, swapT);
        going.setSwap(-1, swapT);
        if (swapT >= 1) {
          worn[active]!.rig.setSwap(0, 0);
          going.setSwap(0, 0);
          going.muted = false;
          scene.remove(going.root);
          going = null;
          gioia.swapping = false;
        }
      }
    }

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
      const rig = new GioiaRig(gltf, meta, { hairShadow: hairShadow() });
      scene.add(rig.root);
      worn.v2 = { rig, source };
      gioia.loaded = ['v2'];
      gioia.rig = rig;
      gioia.source = source;
      gioia.look = 'v2';
      off = engine.onFrame(ORDER.character, frame);
      setDone('gioia');
    })();
    const unsub = useGame.subscribe(
      (s) => s.quality,
      (q) => {
        for (const w of Object.values(worn)) w?.rig.setHairShadow(QUALITY[q].hairShadow);
      },
    );
    return () => {
      dead = true;
      unsub();
      off?.();
      for (const w of Object.values(worn)) {
        if (!w) continue;
        scene.remove(w.rig.root);
        w.rig.dispose();
      }
      gioia.rig = null;
      gioia.swapping = false;
    };
  }, [scene, camera, gl]);
  return null;
}
