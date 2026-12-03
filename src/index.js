import { CoffeeLoader } from 'litha-coffee-loading'
import { webglSupported } from './webgl.js'

// Built at runtime (not a string literal) so bundlers don't inline the 270 KB model into the JavaScript:
// it stays a separate file, fetched only when the loader first opens.
const defaultModelUrl = () => new URL(['..', 'assets', 'litha-machine.glb'].join('/'), import.meta.url).href

const EXTRA_CSS = `.lcl[data-scene='machine-3d'] { width: min(92vw, 380px); }
.lcl[data-scene='machine-3d'] .lcl-visual { margin: 2px 0 6px; animation: lcl-3d-in .5s ease-out; }
@keyframes lcl-3d-in { from { opacity: 0; } }
@media (prefers-reduced-motion: reduce) { .lcl[data-scene='machine-3d'] .lcl-visual { animation: none; } }`

/**
 * Same API and accessible modal as litha-coffee-loading, upgraded to a real-time 3D machine (WebGL).
 *
 * Progressive: the modal opens at once with the 2D SVG machine; three.js and the Blender model are loaded
 * in the background the first time, then the 3D scene takes over. Without WebGL, if the model can't load,
 * with { render3d: false } or with the close-up scene, it simply stays 2D.
 */
export class CoffeeLoader3D extends CoffeeLoader {
  constructor(options = {}) {
    const { modelUrl, render3d, ...rest } = options
    super(rest)
    this._modelUrl = modelUrl ? String(modelUrl) : defaultModelUrl()
    this._render3d = render3d !== false
    this._fallback = false
  }

  /** true once the 3D scene is shown. */
  get is3D() {
    return !!this._three
  }

  start(options) {
    const result = super.start(options)
    this._three?.play()
    return result
  }

  close() {
    this._three?.pause()
    return super.close()
  }

  destroy() {
    this._teardown3D()
    super.destroy()
  }

  // -------------------------------------------------- overrides of the 2D loader's internals

  _renderMachine() {
    if (this._three && this._wants3D()) {
      this._three.setDrink(this._opts.drink)
      this._dialog.dataset.scene = 'machine-3d'
      this._svg = null
      this._drawLevel()
      return
    }
    this._teardown3D()
    super._renderMachine() // instant 2D, then upgrade
    if (this._wants3D() && !this._pending3D) this._upgradeTo3D()
  }

  _drawLevel() {
    if (this._three) this._three.setLevel(this._level, this._state, this._progress)
    else super._drawLevel()
  }

  async _upgradeTo3D() {
    this._pending3D = true
    let three
    try {
      const { createScene } = await import('./scene3d.js')
      if (!this._root || !this._wants3D()) return
      const holder = document.createElement('div')
      three = createScene(holder, {
        modelUrl: this._modelUrl,
        drink: this._opts.drink,
        reducedMotion: () => this._reducedMotion(),
      })
      await three.ready
      if (!this._root || !this._wants3D()) {
        three.dispose()
        return
      }
      if (!this._root.querySelector('style[data-3d]')) {
        const style = document.createElement('style')
        style.setAttribute('data-3d', '')
        style.textContent = EXTRA_CSS
        this._root.appendChild(style)
      }
      const visual = this._root.querySelector('.lcl-visual')
      visual.textContent = ''
      visual.appendChild(three.canvas)
      this._three = three
      this._renderMachine()
      if (this.isOpen) three.play()
    } catch (err) {
      three?.dispose()
      this._fallback = true
      console.warn('[bytestorm-litha-coffee-loading-3d] 3D unavailable, staying in 2D.', err)
    } finally {
      this._pending3D = false
    }
  }

  _wants3D() {
    return this._render3d && !this._fallback && this._opts.scene !== 'closeup' && webglSupported()
  }

  _teardown3D() {
    if (!this._three) return
    this._three.dispose()
    this._three = null
  }
}

/** One-liner, like CoffeeLoader.wrap(): shows the 3D loader while a promise runs. */
CoffeeLoader3D.wrap = function wrap(task, options) {
  const loader = new CoffeeLoader3D(options)
  loader.on('close', () => queueMicrotask(() => loader.destroy()))
  return loader.track(typeof task === 'function' ? task(loader) : task)
}

export { webglSupported } from './webgl.js'
export { CoffeeLoader } from 'litha-coffee-loading'
export default CoffeeLoader3D
