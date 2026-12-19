/** The packed files: what arrives is the original, the piazza asks for all its textures, every place knows its files. */
import { readFileSync, readdirSync } from 'node:fs';
// @ts-expect-error three ships ktx-parse without types
import { read as readAny } from 'three/examples/jsm/libs/ktx-parse.module.js';
import { describe, expect, test } from 'vitest';
import { WORLD_PLACES } from '../../src/story/corralejo';
import { texturesOf } from '../../src/world/materials';
import { inDue, inGzip, mezzaTexture, tagliata, taglio } from '../../src/world/pacchetti';
import { PIAZZA_KEYS } from '../../src/world/piazza';
import { arrivata, zonaDi } from '../../src/world/zone';
import table from '../../blender/materials/materials.json';

interface Ktx { pixelWidth: number; pixelHeight: number; levels: { levelData: Uint8Array }[] }
const read = readAny as (b: Uint8Array) => Ktx;

const nodes = (f: string, part: 0 | 1): string[] => {
  const b = readFileSync(`public/world/${f}`);
  const j = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString()) as { nodes: { name?: string; mesh?: number }[] };
  return j.nodes.filter((n) => n.mesh !== undefined).map((n) => n.name!.split('__')[part]!);
};

test('which files travel packed', () => {
  expect(inGzip('/world/piazza.glb') && inGzip('/world/details/x_inst.bin') && inGzip('/models/gioia.glb')).toBe(true);
  expect(inGzip('/world/planet.json') || inGzip('/avatar_prove/ra5e.glb') || inGzip('/intro/te/bimbi/frames.bin')).toBe(false);
  expect(inDue('/textures/brick_c.ktx2')).toBe(true);
  expect(inDue('/textures/brick_c.jpg')).toBe(false);
});

describe('textures in two parts', () => {
  const names = readdirSync('public/textures').filter((f) => f.endsWith('.ktx2'));
  test.each(names)('%s', (name) => {
    const whole = new Uint8Array(readFileSync(`public/textures/${name}`));
    const at = taglio(whole);
    expect(at).toBeLessThan(whole.length * 0.5);
    const first = whole.slice(0, at);
    expect(tagliata(first)).toBe(true);
    expect(tagliata(whole)).toBe(false);
    const big = read(whole), half = read(mezzaTexture(first));
    expect([half.pixelWidth, half.pixelHeight, half.levels.length]).toEqual([big.pixelWidth >> 1, big.pixelHeight >> 1, big.levels.length - 1]);
    half.levels.forEach((l, i) => expect(Buffer.from(l.levelData).equals(Buffer.from(big.levels[i + 1]!.levelData))).toBe(true));
  });
});

test('the textures of the piazza are asked for together with its geometry', () => {
  const used = new Set([...['piazza.glb', 'piazza_trans.glb', 'planet.glb', 'sea.glb'].flatMap((f) => nodes(f, 0)), ...nodes('piazza_inst.glb', 1)]);
  expect([...used].sort()).toEqual([...PIAZZA_KEYS].sort());
  for (const k of used) expect(Object.keys(table)).toContain(k);
  expect(texturesOf('PLASTER')).toEqual(expect.arrayContaining(['plaster_c.jpg', 'grunge.png', 'brick_n.png']));
});

/** Destination -> the files it needs and the mark of its colliders (a rebuilt planet once lost two of them). */
const PLACES: Record<string, [file: string, colliders: string]> = {
  roma: ['roma_mangiatoia', '_roma_'],
  juvenia: ['roma_juvenia', '_juv_'],
  porta_di_roma: ['roma_porta_di_roma', '_pdr_'],
  campo_di_mare: ['roma_campo_di_mare', '_cdm_'],
  campo_di_mare_mare: ['roma_campo_di_mare', '_cdm_'],
  carmen: ['corralejo_p6', '_p6_'],
  maritima: ['corralejo_p4', '_p4_'],
  tapas: ['corralejo_p5', '_p5_'],
  dune: ['corralejo_p2', '_p2_'],
};

test('every far file has a place, and every destination waits for its own', () => {
  const files = (JSON.parse(readFileSync('public/world/planet.json', 'utf8')) as { files: { areas: { name: string }[] } }).files.areas.map((f) => f.name);
  expect(files.filter((f) => !zonaDi(f))).toEqual(['p0_layout']);
  const missing = Object.fromEntries(files.map((f) => [zonaDi(f), 1]));
  expect(WORLD_PLACES.filter((p) => arrivata(missing, p.id)).map((p) => p.id)).toEqual(['piazza']);
  expect(WORLD_PLACES.every((p) => arrivata({}, p.id))).toBe(true);
});

test('every destination of the flight menu is in the world, with its ground and walls', () => {
  const files = (JSON.parse(readFileSync('public/world/planet.json', 'utf8')) as { files: { areas: { name: string }[] } }).files.areas.map((f) => f.name);
  const b = readFileSync('public/world/colliders.glb');
  const names = (JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString()) as { nodes: { name: string }[] }).nodes.map((n) => n.name);
  expect(WORLD_PLACES.map((p) => p.id).filter((id) => id !== 'piazza').sort()).toEqual(Object.keys(PLACES).sort());
  expect(Object.entries(PLACES).filter(([, [f, c]]) => !files.includes(f) || !names.some((n) => n.includes(c))).map(([id]) => id)).toEqual([]);
});
