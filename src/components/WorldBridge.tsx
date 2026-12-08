/**
 * The lead's visual world (WorldVisual + PostChain) wired to the game: time of day, shadow focus, loading, quality,
 * cinema bars, and the light of the world handed to Gioia's material.
 */
import { useThree } from '@react-three/fiber';
import { useCallback, useMemo, useRef } from 'react';
import { Color } from 'three';
import { gioiaLight } from '../characters/gioiaMaterial';
import { director } from '../story/director';
import { useGame } from '../store/game';
import { QUALITY } from '../store/quality';
import { runtime } from '../store/runtime';
import { GOLDEN, U, type Atmo } from '../world/atmosphere';
import type { Area } from '../world/piazza';
import { ProbeField, type ProbeColours } from '../characters/probes';
import { PostChain } from '../world/PostChain';
import { globeFlight } from '../story/globeFlight';
import { WorldVisual } from '../world/WorldVisual';
import { setDone, setProgress } from './loading';

/** How the light of the world becomes Gioia's light (tuned against the approved portrait in golden light). */
const LIGHT = {
  sun: 1 / Math.PI,
  sky: 0.95,
  lobe: 0.32,
  bounce: 0.3,
  lamp: 0.11,
  ground: 0.42,
};

const _c = new Color();
const _fallbackUp = new Color();
const _fallbackDown = new Color();
const _fallbackSide = new Color();
const sampled = [0, 1, 2, 3, 4, 5].map(() => new Color());
const colours: ProbeColours = { sky: new Color(), lobe: new Color(), bounce: new Color(), lamp: new Color() };
let field: ProbeField | null = null;
let last = -1;
let lastCover = 0;
/** Height of her chest above the feet, where the probes are read. */
const CHEST = 1.1;

/** Light without probes (outside the baked area): from the colours of the atmosphere only. */
function fallback(a: Atmo): void {
  const up = _fallbackUp;
  up.setRGB(a.sky[0]!, a.sky[1]!, a.sky[2]!).multiplyScalar(a.skyI * LIGHT.sky);
  up.add(_c.setRGB(a.lobe[0]!, a.lobe[1]!, a.lobe[2]!).multiplyScalar(a.lobeI * LIGHT.lobe));
  up.add(_c.setRGB(a.lamp[0]!, a.lamp[1]!, a.lamp[2]!).multiplyScalar(a.lampI * LIGHT.lamp));
  const down = _fallbackDown;
  // Light bounced by the warm ground: sun, sky and lamps seen through the ground's colour.
  down.setRGB(a.sun[0]!, a.sun[1]!, a.sun[2]!).multiplyScalar(a.sunI * a.bounceI * LIGHT.bounce * LIGHT.sun);
  down.add(_c.copy(up).multiplyScalar(LIGHT.ground));
  down.add(_c.setRGB(a.lamp[0]!, a.lamp[1]!, a.lamp[2]!).multiplyScalar(a.lampI * LIGHT.lamp * 0.8));
  down.multiply(_c.setRGB(1.0, 0.82, 0.7));
  _fallbackSide.copy(up).add(down).multiplyScalar(0.5);
}

function lightGioia(a: Atmo): void {
  const L = gioiaLight;
  L.uSunDir.value.copy(U.uSunDir.value);
  L.uSunColor.value.setRGB(a.sun[0]!, a.sun[1]!, a.sun[2]!).multiplyScalar(a.sunI * LIGHT.sun);
  L.uSunIntensity.value = 1;
  L.uSkyZenith.value.setRGB(a.zenith[0]!, a.zenith[1]!, a.zenith[2]!);
  L.uSkyHorizon.value.setRGB(a.horizon[0]!, a.horizon[1]!, a.horizon[2]!);

  fallback(a);
  // The baked probes, lit by the same uniforms as the walls (olwIrr in the world shader).
  let cover = 0;
  if (field) {
    colours.sky.copy(U.uSkyC.value);
    colours.lobe.copy(U.uLobeC.value);
    colours.bounce.copy(U.uBounceC.value);
    colours.lamp.copy(U.uLampC.value);
    cover = field.sample(runtime.player.pos, CHEST, colours, sampled);
    lastCover = cover;
    L.uAxisEast.value.copy(field.frame.east);
    L.uAxisNorth.value.copy(field.frame.north);
  }
  // order of the probes: +x east, -x west, +y north, -y south, +z up, -z down
  const now = performance.now() / 1000;
  const dt = last < 0 ? 1 : Math.min(0.5, now - last);
  last = now;
  const k = 1 - Math.exp(-dt / 0.2);
  const targets: [Color, Color, Color][] = [
    [L.uAmbientEast.value, sampled[0]!, _fallbackSide],
    [L.uAmbientWest.value, sampled[1]!, _fallbackSide],
    [L.uAmbientNorth.value, sampled[2]!, _fallbackSide],
    [L.uAmbientSouth.value, sampled[3]!, _fallbackSide],
    [L.uAmbientUp.value, sampled[4]!, _fallbackUp],
    [L.uAmbientDown.value, sampled[5]!, _fallbackDown],
  ];
  for (const [u, probe, fb] of targets) {
    _c.copy(fb).lerp(probe, cover);
    u.lerp(_c, k);
  }
}

/** For the dev hooks: what the probes say at her chest. */
export function probeState(): { cover: number; up: number[]; down: number[] } {
  const L = gioiaLight;
  return {
    cover: lastCover,
    up: L.uAmbientUp.value.toArray().map((x) => +x.toFixed(3)),
    down: L.uAmbientDown.value.toArray().map((x) => +x.toFixed(3)),
  };
}

export function WorldBridge() {
  const quality = useGame((s) => s.quality);
  const preset = QUALITY[quality];
  const atmo = useRef<Atmo>({ ...GOLDEN });
  const gl = useThree((s) => s.gl);
  // The shadow map size is chosen once: changing it means rebuilding the light.
  const shadowSize = useMemo(() => QUALITY[useGame.getState().quality].shadowMapSize, []);

  // Keep the player's chosen time untouched. At altitude the towns take on their evening lights.
  const time = useCallback(() => runtime.timeOfDay + Math.max(0, 1 - runtime.timeOfDay) * globeFlight.space, []);
  const space = useCallback(() => globeFlight.active && globeFlight.mode === 'free' ? globeFlight.space : -1, []);
  const focus = useCallback(() => runtime.player.pos, []);
  const onAtmo = useCallback((a: Atmo) => {
    atmo.current = a;
    lightGioia(a);
  }, []);
  const onReady = useCallback((area: Area) => {
    try {
      field = new ProbeField(area.meta.probes, area.probes);
    } catch (e) {
      console.warn('[olw] light probes not usable, Gioia uses the sky only', e);
      field = null;
    }
    setDone('world');
    director.worldIsReady();
  }, []);
  const onProgress = useCallback((f: number) => setProgress('world', f), []);
  const getAtmo = useCallback(() => atmo.current, []);
  const bars = useCallback(() => runtime.letterbox, []);
  const settings = useMemo(
    () => ({ ao: preset.ambientOcclusion, aoHalf: quality !== 'cinematic', msaa: preset.msaa, bloom: preset.bloom, bars }),
    [preset, quality, bars],
  );
  void gl;
  return (
    <>
      <WorldVisual time={time} space={space} focus={focus} shadowSize={shadowSize} onAtmo={onAtmo} onReady={onReady} onProgress={onProgress} />
      <PostChain atmo={getAtmo} settings={settings} />
    </>
  );
}
