import { useThree } from '@react-three/fiber';
import { useEffect } from 'react';
import { PerspectiveCamera } from 'three';
import { ORDER, engine } from '../physics/loop';
import { rig } from './rig';

/** Drives the default camera. No React state: everything happens in the frame loop. */
export function CameraRig() {
  const camera = useThree((s) => s.camera);
  useEffect(() => {
    void rig.cinematic.load();
  }, []);
  useEffect(() => {
    if (!(camera instanceof PerspectiveCamera)) return;
    return engine.onFrame(ORDER.camera, (dt, real) => rig.update(dt > 0 ? dt : Math.min(real, 0) , camera));
  }, [camera]);
  return null;
}
