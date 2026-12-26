import { defineConfig } from 'vite'
export default defineConfig({ base: './', server: { hmr: false }, build: { rollupOptions: { input: ['index.html', 'energy.html'] }, target: 'es2022', chunkSizeWarningLimit: 2500 } })
