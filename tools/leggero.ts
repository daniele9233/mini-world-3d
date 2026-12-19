/**
 * Vite plugin: the heavy files of public/ travel packed (see src/world/pacchetti.ts). The originals stay as they are, so
 * the Blender pipeline does not change and nothing has to be prepared by hand.
 *  - development: packets are made on request and kept in node_modules/.cache/olw (about 20 s the first time, in the background);
 *  - build: in dist/ the packets replace the originals, and the trial avatars of public/avatar_prove never get there.
 */
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readdirSync, rmSync, statSync } from 'node:fs';
import { readFile, writeFile } from 'node:fs/promises';
import { join, resolve } from 'node:path';
import { promisify } from 'node:util';
import { constants, gzip } from 'node:zlib';
import type { Plugin } from 'vite';
import { inDue, inGzip, taglio } from '../src/world/pacchetti';

const comprimi = promisify(gzip);
const CACHE = resolve('node_modules/.cache/olw');

function elenco(dir: string, base = ''): string[] {
  if (!existsSync(dir)) return [];
  return readdirSync(dir, { withFileTypes: true }).flatMap((e) =>
    e.isDirectory() ? elenco(join(dir, e.name), `${base}/${e.name}`) : [`${base}/${e.name}`],
  );
}

const inCorso = new Map<string, Promise<Buffer>>();
/** The gzip of a file, from the cache when the file has not changed. */
function pacchetto(file: string): Promise<Buffer> {
  const s = statSync(file);
  const id = createHash('sha1').update(`${file}|${s.size}|${s.mtimeMs}`).digest('hex').slice(0, 20);
  const in_cache = join(CACHE, `${id}.gz`);
  let p = inCorso.get(id);
  if (!p) {
    p = (async () => {
      if (existsSync(in_cache)) return readFile(in_cache);
      const out = await comprimi(await readFile(file), { level: constants.Z_BEST_COMPRESSION });
      mkdirSync(CACHE, { recursive: true });
      await writeFile(in_cache, out);
      return out;
    })().finally(() => inCorso.delete(id));
    inCorso.set(id, p);
  }
  return p;
}

/** The packet behind a URL, or null when the URL is not one of ours. */
async function prepara(radice: string, url: string): Promise<{ dati: Buffer; etag: string } | null> {
  const fine = url.slice(-1), originale = url.slice(0, -1);
  const gz = fine === 'z' && inGzip(originale), due = (fine === 'a' || fine === 'b') && inDue(originale);
  if (!gz && !due) return null;
  const file = resolve(radice, `.${originale}`);
  if (!file.startsWith(radice) || !existsSync(file)) return { dati: Buffer.alloc(0), etag: '' };
  const s = statSync(file), etag = `"${s.size.toString(16)}-${Math.round(s.mtimeMs).toString(16)}-${fine}"`;
  if (gz) return { dati: await pacchetto(file), etag };
  const tutto = await readFile(file), dove = taglio(tutto);
  return { dati: fine === 'a' ? tutto.subarray(0, dove) : tutto.subarray(dove), etag };
}

async function tutti<T>(cose: T[], insieme: number, fai: (c: T) => Promise<unknown>): Promise<void> {
  const coda = [...cose];
  await Promise.all(Array.from({ length: insieme }, async () => {
    for (let c = coda.shift(); c !== undefined; c = coda.shift()) await fai(c);
  }));
}

export function leggero(): Plugin {
  let radice = '', dist = '', build = false;
  return {
    name: 'olw-leggero',
    configResolved(c) {
      radice = resolve(c.publicDir);
      dist = resolve(c.root, c.build.outDir);
      build = c.command === 'build';
    },
    configureServer(server) {
      server.middlewares.use((req, res, next) => {
        const url = decodeURIComponent((req.url ?? '').split('?')[0]!);
        prepara(radice, url).then((p) => {
          if (!p) return next();
          if (!p.etag) {
            res.statusCode = 404;
            return res.end();
          }
          res.setHeader('ETag', p.etag);
          res.setHeader('Cache-Control', 'no-cache');
          if (req.headers['if-none-match'] === p.etag) {
            res.statusCode = 304;
            return res.end();
          }
          res.setHeader('Content-Type', 'application/octet-stream');
          res.setHeader('Content-Length', p.dati.length);
          return res.end(p.dati);
        }, next);
      });
      server.httpServer?.once('listening', () => {
        void tutti(elenco(radice).filter(inGzip), 2, (u) => pacchetto(join(radice, u)).catch(() => undefined));
      });
    },
    async closeBundle() {
      if (!build || !existsSync(dist)) return;
      rmSync(join(dist, 'avatar_prove'), { recursive: true, force: true });
      await tutti(elenco(dist).filter((u) => inGzip(u) || inDue(u)), 3, async (u) => {
        for (const f of inGzip(u) ? 'z' : 'ab') await writeFile(join(dist, u + f), (await prepara(radice, u + f))!.dati);
        rmSync(join(dist, u));
      });
    },
  };
}
