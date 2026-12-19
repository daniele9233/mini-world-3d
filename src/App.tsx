import { Canvas } from '@react-three/fiber';
import { Suspense } from 'react';
import { BasicShadowMap } from 'three';
import { AudioSystem } from './audio/AudioSystem';
import { CameraRig } from './camera/CameraRig';
import { Gioia } from './characters/Gioia';
import { useAdaptiveDpr } from './components/AdaptiveDpr';
import { DevHooks } from './components/DevHooks';
import { DrivableVespa } from './components/DrivableVespa';
import { FlightPlane } from './components/FlightPlane';
import { JuveniaEntranceDoor } from './components/JuveniaEntranceDoor';
import { JuveniaTraffic } from './components/JuveniaTraffic';
import { PortaDiRomaDoors } from './components/PortaDiRomaDoors';
import { RomaEntranceDoor } from './components/RomaEntranceDoor';
import { RomaTraffic } from './components/RomaTraffic';
import { setDone } from './components/loading';
import { WorldBridge } from './components/WorldBridge';
import { WorldInspector3D } from './components/WorldInspector3D';
import { InputBinder } from './interactions/InputBinder';
import { PhysicsWorld } from './physics/PhysicsWorld';
import { installSoftShadows } from './shaders/olw';
import { Director } from './story/DirectorSystem';
import { useCopertura } from './store/copertura';
import { useGame } from './store/game';
import { Hints, Prompt, AreaName, MuteMark, ViewBar, FlightOverlay } from './ui/Hud';
import { InspectorPanel } from './ui/InspectorPanel';
import { MemoryCard } from './ui/MemoryCard';
import { Pause } from './ui/Pause';
import { Perf } from './ui/Perf';
import { FlyInHint, Loading, Title } from './ui/Screens';
import { GioiaLanding } from './ui/GioiaLanding';
import { Touch } from './ui/Touch';

// Soft shadows of the world (PCSS on the basic depth map): before the first shader is compiled.
installSoftShadows(1);

const SHADOWS = { type: BasicShadowMap } as const;
const GL = { antialias: false, powerPreference: 'high-performance', stencil: false, alpha: false } as const;
const CAMERA = { fov: 46, near: 0.08, far: 1200, position: [0, 380, 0] as [number, number, number] };

export function App() {
  useAdaptiveDpr();
  const dpr = useGame((s) => s.dpr);
  const ferma = useCopertura((s) => s.ferma);
  return (
    <>
      <Canvas shadows={SHADOWS} dpr={dpr} gl={GL} camera={CAMERA} frameloop={ferma ? 'never' : 'always'} tabIndex={0} aria-label="Il nostro piccolo mondo">
        <Suspense fallback={null}>
          <PhysicsWorld onReady={() => setDone('physics')}>
            <Gioia />
          </PhysicsWorld>
        </Suspense>
        <WorldBridge />
        <DrivableVespa />
        <FlightPlane />
        <RomaTraffic />
        <RomaEntranceDoor />
        <JuveniaTraffic />
        <JuveniaEntranceDoor />
        <PortaDiRomaDoors />
        <CameraRig />
        <Director />
        <AudioSystem />
        <InputBinder />
        <DevHooks />
        {import.meta.env.DEV && <WorldInspector3D />}
      </Canvas>
      <div className="ui">
        <Title />
        <FlyInHint />
        <Hints />
        <ViewBar />
        <FlightOverlay />
        <Prompt />
        <AreaName />
        <MuteMark />
        <Touch />
        {import.meta.env.DEV && <InspectorPanel />}
      </div>
      <MemoryCard />
      <Pause />
      <Perf />
      <Loading />
      <GioiaLanding />
    </>
  );
}
