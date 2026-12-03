import { resolve } from 'node:path'
import { defineConfig } from 'vite'

export default defineConfig({
  build: {
    lib: { entry: resolve(import.meta.dirname, 'src/index.js'), fileName: 'bytestorm-litha-coffee-loading-3d', formats: ['es'] },
    target: 'es2020',
    minify: true,
    // three and the 2D loader stay dependencies: the app's bundler shares and tree-shakes them.
    rollupOptions: { external: [/^three/, 'litha-coffee-loading'], output: { minify: true } },
  },
  test: { environment: 'jsdom' },
})
