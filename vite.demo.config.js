import { resolve } from 'node:path'
import { defineConfig } from 'vite'

// The demo serves the models from assets/ at its root (machines/*.glb, cups/*.glb), in dev and in the build.
export default defineConfig({
  root: resolve(import.meta.dirname, 'demo'),
  base: './',
  publicDir: resolve(import.meta.dirname, 'assets'),
  build: { outDir: resolve(import.meta.dirname, 'demo-dist'), emptyOutDir: true, target: 'es2020' },
})
