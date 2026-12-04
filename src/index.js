import { CoffeeLoader } from 'litha-coffee-loading'
import { webglSupported } from './webgl.js'

// The models ship in the package's assets/ folder. The URL is built at runtime (not a string literal)
// so bundlers don't inline the models into the JavaScript: they are fetched only when a loader first opens.
const defaultAssetsUrl = () => new URL(['..', 'assets', ''].join('/'), import.meta.url).href

/** Machines and containers available in 3D ('classic' exists in 2D only and falls back to it). */
export const MACHINES_3D = ['modern', 'silver']
export const CUPS_3D = ['glass', 'ribbed', 'mug', 'cup', 'latte']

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
    const { assetsUrl, render3d, ...rest } = options
    super(rest)
    const base = String(assetsUrl ?? defaultAssetsUrl())
    this._assetsUrl = base.endsWith('/') ? base : `${base}/`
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

  _modelKey() {
    return `${this._opts.machine}/${this._opts.cup}`
  }

  _renderMachine() {
    // A different machine or cup needs other models: drop the current scene and load the new pair.
    if (this._three && this._threeKey !== this._modelKey()) this._teardown3D()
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
      const key = this._modelKey()
      three = createScene(holder, {
        machineUrl: `${this._assetsUrl}machines/${this._opts.machine}.glb`,
        cupUrl: `${this._assetsUrl}cups/${this._opts.cup}.glb`,
        drink: this._opts.drink,
        reducedMotion: () => this._reducedMotion(),
      })
      await three.ready
      if (!this._root || !this._wants3D() || key !== this._modelKey()) {
        three.dispose()
        if (this._root && this._wants3D()) queueMicrotask(() => this._upgradeTo3D()) // the style changed while loading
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
      this._threeKey = key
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
    const { scene, machine, cup } = this._opts
    return (
      this._render3d && !this._fallback && scene !== 'closeup' &&
      MACHINES_3D.includes(machine) && CUPS_3D.includes(cup) && webglSupported()
    )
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

/**
 * Like CoffeeLoader.watchFetch(), with the 3D loader: one shared loader for every fetch() slower than
 * `delay` ms (default 400), closed when they have all finished. Returns a function that stops watching.
 */
CoffeeLoader3D.watchFetch = function watchFetch({ delay = 400, filter, ...options } = {}) {
  if (typeof globalThis.fetch !== 'function') return () => {}
  const original = globalThis.fetch
  const loader = new CoffeeLoader3D(options)
  let pending = 0
  let timer = null
  const settle = () => {
    if (--pending > 0) return
    clearTimeout(timer)
    timer = null
    if (loader.state === 'loading') loader.done()
  }
  const watched = function (input, init) {
    const url = typeof input === 'string' ? input : input?.url ?? String(input)
    if (filter && !filter(url, init)) return original.call(this, input, init)
    if (++pending === 1 && loader.state !== 'loading') timer ??= setTimeout(() => pending > 0 && loader.start(), delay)
    return original.call(this, input, init).finally(settle)
  }
  globalThis.fetch = watched
  return () => {
    if (globalThis.fetch === watched) globalThis.fetch = original
    clearTimeout(timer)
    loader.destroy()
  }
}

export { webglSupported } from './webgl.js'
export { CoffeeLoader } from 'litha-coffee-loading'
export default CoffeeLoader3D
