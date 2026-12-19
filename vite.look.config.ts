import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';
import { leggero } from './tools/leggero';
export default defineConfig({ root: 'look', publicDir: '../public', plugins: [react(), leggero()], server: { port: 5215, strictPort: true, host: '127.0.0.1', hmr: false, watch: null, fs: { allow: ['..'] } } });
