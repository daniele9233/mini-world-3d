import { juveniaToWorld } from '../story/juvenia';
import { StreetTraffic, type CarSpec } from './RomaTraffic';

const CARS: readonly CarSpec[] = [
  { id: 'juv_car_white', color: '#edeae2', lane: 5.25, dir: 1,  speed: 4.1, phase: 0.14, scale: [1.0, 1.0, 1.0] },
  { id: 'juv_car_red',   color: '#9c1c26', lane: 2.55, dir: -1, speed: 3.7, phase: 0.58, scale: [0.98, 0.99, 0.96] },
];

export function JuveniaTraffic() {
  return <StreetTraffic name="juvenia_street_traffic" cars={CARS} span={48} height={.03}
    road={(along,lane,h,out)=>juveniaToWorld(lane,along,h,out)} />;
}
