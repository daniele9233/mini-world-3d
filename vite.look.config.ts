import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';
export default defineConfig({ root: 'look', publicDir: '../public', plugins: [react()], server: { port: 5215, strictPort: true, host: '127.0.0.1', hmr: false, watch: null, fs: { allow: ['..'] } } });
