import { useEffect, useMemo } from 'react';
import * as THREE from 'three';

function usePaintedSurface(text: string) {
  const texture = useMemo(() => {
    const c = document.createElement('canvas');
    c.width = 512;
    c.height = text ? 116 : 512;
    const g = c.getContext('2d')!;
    if (text) {
      g.fillStyle = '#efede3';
      g.fillRect(0,0,512,116);
      g.fillStyle = '#163c83';
      for (const x of [0,463]) g.fillRect(x,0,49,116);
      g.textAlign = 'center';
      g.fillStyle = '#121821';
      g.font = 'bold 80px Arial';
      g.fillText(text,256,88,378);
      g.fillStyle = '#ffffff';
      g.font = 'bold 38px Arial';
      g.fillText('I',25,88);
      g.fillStyle = '#ffcf3b';
      for (let i=0;i<12;i++) {
        const a=i*Math.PI/6;
        g.fillRect(23+14*Math.cos(a),23+14*Math.sin(a),3,3);
      }
    } else {
      const falloff = g.createRadialGradient(256,256,0,256,256,254);
      falloff.addColorStop(0,'rgba(22,12,10,0.76)');
      falloff.addColorStop(.63,'rgba(22,12,10,0.51)');
      falloff.addColorStop(1,'rgba(22,12,10,0)');
      g.fillStyle = falloff;
      g.fillRect(0,0,512,512);
    }
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 4;
    return tex;
  },[text]);
  useEffect(()=>()=>texture.dispose(),[texture]);
  return texture;
}

export function VehicleShadow({width,length}:{width:number;length:number}) {
  const map = usePaintedSurface('');
  return <mesh rotation={[-Math.PI/2,0,0]} position={[0,.014,0]}>
    <planeGeometry args={[width,length]} />
    <meshBasicMaterial map={map} transparent depthWrite={false} polygonOffset polygonOffsetFactor={-1} />
  </mesh>;
}

export function NumberPlate({text,scooter=false}:{text:string;scooter?:boolean}) {
  const map = usePaintedSurface(text);
  if (scooter) return <mesh position={[0,.314,.834]} rotation={[Math.PI/10,0,0]}>
    <planeGeometry args={[.155,.052]} />
    <meshStandardMaterial map={map} roughness={.48} />
  </mesh>;
  return <>{[-1,1].map(side=><mesh key={side} position={[0,side < 0 ? .355 : .523, side < 0 ? -1.954 : 1.855]}
      rotation={[0,side<0?Math.PI:0,0]}>
    <planeGeometry args={[.462,.107]} />
    <meshStandardMaterial map={map} roughness={.48} />
  </mesh>)}</>;
}
