import { useThree } from '@react-three/fiber';
import { useEffect } from 'react';
import { PerspectiveCamera } from 'three';
import { gioia } from '../characters/Gioia';
import { allDone } from '../components/loading';
import { input } from '../interactions/input';
import { ORDER, engine } from '../physics/loop';
import { player } from '../physics/player';
import { game } from '../store/game';
import { director } from './director';

/** Mounts the director in the frame loop and compiles every shader before the title appears. */
export function Director() {
  const scene = useThree((s) => s.scene);
  const camera = useThree((s) => s.camera);
  const gl = useThree((s) => s.gl);

  useEffect(() => director.attach(scene), [scene]);

  useEffect(() => {
    let compiling = false;
    const off = engine.onFrame(ORDER.director, (dt, real) => {
      if (!director.compiled && !compiling && allDone() && gioia.rig && player.controller) {
        compiling = true;
        // Compile everything now, while the loading screen is up, instead of hitching on the first frames.
        void gl
          .compileAsync(scene, camera)
          .catch(() => undefined)
          .then(() => {
            director.compiled = true;
          });
      }
      // Walking cancels the free cameras and gets her up from a seat.
      if (game().phase === 'play' && (input.move.x !== 0 || input.move.y !== 0)) {
        director.backToThird();
        director.standUp();
      }
      director.update(dt, real, camera as PerspectiveCamera, gl.domElement.height);
    });
    return off;
  }, [scene, camera, gl]);
  return null;
}
