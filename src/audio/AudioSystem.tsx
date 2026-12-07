/** Wires the sound to the game: unlock on first gesture, listener = camera, events, volume, time of day. */
import { useThree } from '@react-three/fiber';
import { useEffect } from 'react';
import { Vector3 } from 'three';
import { CAFE, FOUNTAIN } from '../physics/blockout';
import { ORDER, engine } from '../physics/loop';
import { R, localToWorld } from '../physics/planet';
import { on } from '../store/events';
import { game, useGame } from '../store/game';
import { runtime } from '../store/runtime';
import { corralejoAudioWeights } from '../story/corralejo';
import { Ambience } from './ambience';
import { audio } from './engine';
import { chime, footstep, jumpSound, landing } from './foley';
import { Music } from './music';

const _f = new Vector3();
const _u = new Vector3();

export function AudioSystem() {
  const camera = useThree((s) => s.camera);
  useEffect(() => {
    const ambience = new Ambience();
    const music = new Music();
    audio.whenReady(() => {
      ambience.start(localToWorld(FOUNTAIN.x, FOUNTAIN.y, 0.9), localToWorld(CAFE.x, CAFE.y, 1.2));
      music.start();
      const s = game();
      audio.setVolume(s.volume, s.muted);
    });
    const gesture = () => audio.unlock();
    window.addEventListener('pointerdown', gesture, true);
    window.addEventListener('keydown', gesture, true);
    const subs = [
      useGame.subscribe(
        (s) => [s.volume, s.muted] as const,
        ([v, m]) => audio.setVolume(v, m),
        { equalityFn: (a, b) => a[0] === b[0] && a[1] === b[1] },
      ),
      useGame.subscribe((s) => s.phase, (p) => audio.duck(p === 'pause')),
      on('step', (e) => footstep(e.surface, e.strength, e.foot)),
      on('land', (e) => landing(e.surface, e.strength)),
      on('jump', (e) => jumpSound(e.surface)),
      on('chime', (e) => chime(e.kind)),
    ];
    const off = engine.onFrame(ORDER.audio, (dt) => {
      if (!audio.ctx) return;
      camera.getWorldDirection(_f);
      _u.set(0, 1, 0).applyQuaternion(camera.quaternion);
      audio.listen(camera.position, _f, _u);
      ambience.update(dt === 0, runtime.timeOfDay, camera.position.length() - R, corralejoAudioWeights(camera.position));
      music.update(runtime.timeOfDay);
    });
    return () => {
      window.removeEventListener('pointerdown', gesture, true);
      window.removeEventListener('keydown', gesture, true);
      subs.forEach((u) => u());
      off();
    };
  }, [camera]);
  return null;
}
