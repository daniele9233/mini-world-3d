// Free flight through real browser key events, with deterministic simulation time.
import assert from 'node:assert/strict';
import { mkdirSync } from 'node:fs';
import { ensureServer, launch, openGame, sleep, arg } from './lib.mjs';
const base = arg('--base','http://127.0.0.1:5236');
const out = arg('--out','screenshots/flight');
mkdirSync(out,{recursive:true});
const stop = await ensureServer(base);
const {browser,page} = await launch({width:1440,height:810});
const errors = [];
page.on('pageerror', e=>errors.push(e.message));
page.on('console', e=>{if(e.type()==='error') errors.push(e.text().slice(0,250));});
const advance = t=>page.evaluate(t=>window.__olw.advance(t),t);
const snap = async name=>{
  await sleep(480);
  const s=await page.evaluate(()=>window.__olw.getState());
  console.log(name,s.flightAltitude,s.flightSpace,s.flightCamera,s.timeNow,s.flying,s.player.altitude);
  await page.screenshot({path:out+'/'+name+'.jpg',quality:93});
  return s;
};
const hold = async (key,seconds)=>{
  await page.keyboard.down(key);
  await advance(seconds);
  await page.keyboard.up(key);
};
try{
  console.log(await openGame(page,base,'auto=1&hud=1&q=high'));
  await sleep(1200);
  await page.evaluate(()=>{const g=window.__olw; g.setTime(0);g.setRealtime(false)});
  await page.getByRole('button',{name:/Pilota aereo/}).click();
  await advance(1.45);
  const start=await snap('01-decollo');
  await hold('Space',4);
  const mid=await snap('02-salita');
  await hold('Space',7);
  const top=await snap('03-spazio');
  assert(start.flightAltitude<mid.flightAltitude && mid.flightAltitude<top.flightAltitude && top.flightSpace===1);
  await hold('c',1.8);
  await snap('04-globo');
  await hold('c',1.8);
  // A lingering ascent key must not block a requested descent.
  await page.keyboard.down('Space');
  await hold('q',2.3);
  await page.keyboard.up('Space');
  const down=await snap('05-q');
  assert(down.flightAltitude<top.flightAltitude);
  await hold('ShiftRight',1.5);
  const right=await snap('06-shift-dx');
  assert(right.flightAltitude<down.flightAltitude);
  await hold('ShiftLeft',5);
  const low=await snap('07-shift-sx');
  assert(low.flightAltitude<right.flightAltitude && low.flightSpace===0);
  await hold('Space',11);
  await page.getByRole('button',{name:/Atterra qui/}).click();
  await advance(1.9);
  assert((await snap('08-atterraggio')).landing);
  await advance(2.5);
  const land=await snap('09-terra');
  assert(land.player.altitude > -1.6 && !land.flying && land.flightSpace===0 && land.timeNow===start.timeNow);
  // Low pass over a full great circle, then keyboard landing from dusk.
  await page.evaluate(()=>window.__olw.setTime(1));
  await page.getByRole('button',{name:/Pilota aereo/}).click();
  await advance(1.6);
  await page.keyboard.down('ShiftLeft');
  const heights=[];
  for(let i=0;i<36;i++){
    await advance(1);
    heights.push(await page.evaluate(()=>window.__olw.getState().flightAltitude));
  }
  await page.keyboard.up('ShiftLeft');
  console.log('Low pass',Math.min(...heights),Math.max(...heights));
  assert(Math.min(...heights)>=6.49 && Math.min(...heights)<7 && Math.max(...heights)>7);
  await page.keyboard.press('e');
  await advance(3);
  const dusk=await snap('10-rientro');
  assert(!dusk.flying && dusk.player.altitude>-1.6 && dusk.timeNow===1);
  assert.deepEqual(errors,[]);
}finally{await browser.close();stop()}
