import { existsSync, mkdirSync, readdirSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import react from '@vitejs/plugin-react';
import type { Plugin } from 'vite';
import { defineConfig } from 'vitest/config';
import { leggero } from './tools/leggero';

/** Dev-only endpoint: saves Daniele's clicked 3D feedback pins + annotated screenshots to reports/feedback_pins.json. */
function feedbackPlugin(): Plugin {
  return {
    name: 'olw-feedback',
    configureServer(server) {
      server.middlewares.use('/__olw_feedback', (req, res, next) => {
        if (req.method !== 'POST') return next();
        const chunks: Buffer[] = [];
        req.on('data', (c: Buffer) => chunks.push(c));
        req.on('end', () => {
          try {
            const body = JSON.parse(Buffer.concat(chunks).toString('utf8')) as {
              savedAt?: string;
              pins?: Array<Record<string, unknown>>;
            };
            const outDir = resolve(process.cwd(), 'reports');
            const shotsDir = join(outDir, 'feedback_shots');
            mkdirSync(shotsDir, { recursive: true });
            const cleanPins = (body.pins ?? []).map((p, idx) => {
              const copy = { ...p };
              const dataUrl = typeof copy.shotDataUrl === 'string' ? copy.shotDataUrl : '';
              delete copy.shotDataUrl;
              const num = Number(copy.num ?? idx + 1);
              if (dataUrl.startsWith('data:image/jpeg;base64,')) {
                const file = `pin_${String(num).padStart(2, '0')}.jpg`;
                writeFileSync(join(shotsDir, file), Buffer.from(dataUrl.slice('data:image/jpeg;base64,'.length), 'base64'));
                copy.shotFile = `reports/feedback_shots/${file}`;
              }
              return copy;
            });
            const jsonPath = join(outDir, 'feedback_pins.json');
            writeFileSync(jsonPath, JSON.stringify({ savedAt: body.savedAt ?? new Date().toISOString(), pins: cleanPins }, null, 2));
            res.setHeader('Content-Type', 'application/json');
            res.end(JSON.stringify({ ok: true, count: cleanPins.length, file: 'reports/feedback_pins.json' }));
          } catch (err) {
            res.statusCode = 400;
            res.end(JSON.stringify({ ok: false, error: String(err) }));
          }
        });
      });
    },
  };
}

/** Every file under public/, as URLs. Baked into the build so that optional assets are never requested in vain. */
function publicFiles(dir = 'public', base = ''): string[] {
  if (!existsSync(dir)) return [];
  return readdirSync(dir, { withFileTypes: true }).filter((e) => e.name !== 'avatar_prove').flatMap((e) =>
    e.isDirectory() ? publicFiles(join(dir, e.name), `${base}/${e.name}`) : [`${base}/${e.name}`],
  );
}

/**
 * OLW_TEST=1 (set by playwright.config.ts) turns file watching and HMR off, so that other people editing
 * the world or the models while the tests run cannot reload the page under test.
 */
const testing = process.env.OLW_TEST === '1';

export default defineConfig(({ command }) => ({
  plugins: [react(), leggero(), ...(command === 'serve' ? [feedbackPlugin()] : [])],
  define: { __OLW_FILES__: command === 'build' ? JSON.stringify(publicFiles()) : 'null' },
  server: {
    port: 5210,
    strictPort: true,
    host: '127.0.0.1',
    hmr: testing ? false : undefined,
    watch: testing
      ? null
      : {
          ignored: [
            '**/references/**',
            '**/assets/**',
            '**/blender/**',
            '**/renders/**',
            '**/reports/**',
            '**/screenshots/**',
            '**/tools/**',
            '**/test-results/**',
            '**/public/**',
          ],
        },
  },
  optimizeDeps: {
    entries: ['index.html', 'tests/harness/*.html'],
    include: [
      'react',
      'react-dom/client',
      'three',
      'three/examples/jsm/loaders/GLTFLoader.js',
      'three/examples/jsm/utils/BufferGeometryUtils.js',
      'three/examples/jsm/geometries/RoundedBoxGeometry.js',
      'three/examples/jsm/libs/meshopt_decoder.module.js',
      '@react-three/fiber',
      '@react-three/rapier',
      '@dimforge/rapier3d-compat',
      'gsap',
      'zustand',
    ],
  },
  build: {
    target: 'es2022',
    chunkSizeWarningLimit: 4500,
    sourcemap: false,
  },
  test: {
    include: ['tests/unit/**/*.test.ts'],
    environment: 'node',
  },
}));
