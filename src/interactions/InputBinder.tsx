import { useThree } from '@react-three/fiber';
import { useEffect } from 'react';
import { input } from './input';

/** Attaches keyboard, mouse and wheel to the canvas. */
export function InputBinder() {
  const el = useThree((s) => s.gl.domElement);
  useEffect(() => input.attach(el), [el]);
  return null;
}
