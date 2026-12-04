import { CoffeeLoader3D } from './index.js'

const OPTION_ATTRIBUTES = ['drink', 'locale', 'machine', 'cup', 'messages', 'color-scheme', 'assets-url', 'cancelable', 'sound', 'render3d']

/**
 * Registers <litha-coffee-loading-3d>, usable from any framework (React, Vue, Angular, Svelte…) or plain HTML.
 *
 *   <litha-coffee-loading-3d open machine="silver" cup="mug" progress="40"></litha-coffee-loading-3d>
 *
 * Attributes: open, ready, progress (0-100, remove it for indeterminate), machine, cup, drink, locale,
 * messages ("litha"), color-scheme, assets-url, cancelable, sound, render3d="false".
 * Events: coffee-start, coffee-progress, coffee-done, coffee-error, coffee-cancel, coffee-stop, coffee-close.
 */
export function defineCoffeeLoader3DElement(tagName = 'litha-coffee-loading-3d') {
  if (typeof customElements === 'undefined') return undefined
  if (customElements.get(tagName)) return customElements.get(tagName)

  class CoffeeLoader3DElement extends HTMLElement {
    static observedAttributes = ['open', 'ready', 'progress', ...OPTION_ATTRIBUTES]

    get loader() {
      if (!this._loader) {
        this._loader = new CoffeeLoader3D({ ...this._options(), container: this })
        for (const type of ['start', 'progress', 'done', 'error', 'cancel', 'stop', 'close']) {
          this._loader.on(type, (detail) => this.dispatchEvent(new CustomEvent(`coffee-${type}`, { detail, bubbles: true })))
        }
        // Keep the `open` attribute true to the real state (e.g. after Escape or auto-close).
        this._loader.on('close', () => {
          this._syncing = true
          this.removeAttribute('open')
          this.removeAttribute('ready')
          this._syncing = false
        })
      }
      return this._loader
    }

    connectedCallback() {
      if (this.hasAttribute('open')) this._sync()
    }

    disconnectedCallback() {
      this._loader?.destroy()
      this._loader = null
    }

    attributeChangedCallback(name) {
      if (this._syncing || !this.isConnected) return
      // assets-url and render3d are read once, when the loader is created.
      if (OPTION_ATTRIBUTES.includes(name) && name !== 'assets-url' && name !== 'render3d') this.loader.update(this._options())
      this._sync()
    }

    _options() {
      const opts = {}
      for (const k of ['drink', 'locale', 'machine', 'cup']) if (this.hasAttribute(k)) opts[k] = this.getAttribute(k)
      if (this.getAttribute('messages') === 'litha') opts.messages = 'litha'
      if (this.hasAttribute('color-scheme')) opts.colorScheme = this.getAttribute('color-scheme')
      if (this.hasAttribute('assets-url')) opts.assetsUrl = this.getAttribute('assets-url')
      if (this.getAttribute('render3d') === 'false') opts.render3d = false
      opts.cancelable = this.hasAttribute('cancelable')
      opts.sound = this.hasAttribute('sound')
      return opts
    }

    _sync() {
      const loader = this.loader
      if (!this.hasAttribute('open')) {
        if (loader.isOpen) loader.stop()
        return
      }
      if (this.hasAttribute('ready')) {
        if (loader.state !== 'ready') {
          if (!loader.isOpen) loader.start()
          loader.done()
        }
        return
      }
      const progress = this.getAttribute('progress')
      const determinate = progress !== null && progress !== ''
      // No (or empty) progress attribute: back to indeterminate.
      if (loader.state !== 'loading' || (!determinate && loader.progress !== null)) loader.start()
      if (determinate) loader.setProgress(Number(progress))
    }
  }

  customElements.define(tagName, CoffeeLoader3DElement)
  return CoffeeLoader3DElement
}
