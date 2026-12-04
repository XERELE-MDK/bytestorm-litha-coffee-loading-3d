import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { afterEach, describe, expect, it } from 'vitest'
import { CoffeeLoader3D, CUPS_3D, defineCoffeeLoader3DElement, MACHINES_3D, webglSupported } from '../src/index.js'
import { DRINK_LAYERS, layerHeights } from '../src/scene3d.js'

const loaders = []
const make = (opts) => {
  const l = new CoffeeLoader3D({ locale: 'fr', closeDelay: 5, ...opts })
  loaders.push(l)
  return l
}
const root = (l) => document.querySelector('[data-litha-coffee-loading]').shadowRoot

afterEach(() => {
  loaders.splice(0).forEach((l) => l.destroy())
  document.body.innerHTML = ''
})

const readGlb = (...parts) => {
  const buf = readFileSync(join(process.cwd(), 'assets', ...parts))
  const json = JSON.parse(buf.subarray(20, 20 + buf.readUInt32LE(12)).toString('utf8'))
  return { buf, json, names: json.nodes.map((n) => n.name) }
}

describe('Blender models: machines (assets/machines/*.glb)', () => {
  for (const machine of MACHINES_3D) {
    it(`${machine} is a light glTF 2.0 file with the anchors the web scene needs`, () => {
      const { buf, json, names } = readGlb('machines', `${machine}.glb`)
      expect(buf.subarray(0, 4).toString('ascii')).toBe('glTF')
      expect(buf.readUInt32LE(4)).toBe(2)
      for (const a of ['AnchorCup', 'AnchorSpout0', 'AnchorSpout1', 'AnchorScreen']) expect(names).toContain(a)
      expect(json.nodes.find((n) => n.name === 'AnchorScreen').extras.width).toBeGreaterThan(0.05)
      expect(names).not.toContain('CoffeeLiquid')
      expect(buf.length).toBeLessThan(300 * 1024)
    })
  }
})

describe('Blender models: containers (assets/cups/*.glb)', () => {
  for (const cup of CUPS_3D) {
    it(`${cup} describes its inside for the drink`, () => {
      const { buf, json, names } = readGlb('cups', `${cup}.glb`)
      expect(buf.subarray(0, 4).toString('ascii')).toBe('glTF')
      expect(names).toContain('AnchorLiquid')
      const { radiusBottom, radiusTop, height, opaque } = json.nodes.find((n) => n.name === 'AnchorLiquid').extras
      expect(radiusBottom).toBeGreaterThan(0.015)
      expect(radiusTop).toBeGreaterThanOrEqual(radiusBottom)
      expect(height).toBeGreaterThan(0.03)
      expect(opaque).toBe(cup !== 'glass' && cup !== 'ribbed') // only glasses show the drink through their wall
      expect(buf.length).toBeLessThan(300 * 1024)
    })
  }
  it('glasses use the Glass material, porcelain the Porcelain material', () => {
    expect(readGlb('cups', 'glass.glb').json.materials.map((m) => m.name)).toContain('Glass')
    expect(readGlb('cups', 'mug.glb').json.materials.map((m) => m.name)).toContain('Porcelain')
  })
})

describe('drink layers', () => {
  it('match the 2D loader: crema floats on top of an espresso', () => {
    const [coffee, crema] = layerHeights(DRINK_LAYERS.espresso, 0.5, 100)
    expect(crema).toBeCloseTo(17.5)
    expect(coffee + crema).toBeCloseTo(50)
  })
  it('every drink adds up to a full glass', () => {
    for (const layers of Object.values(DRINK_LAYERS)) {
      expect(layerHeights(layers, 1, 10).reduce((a, b) => a + b)).toBeCloseTo(10)
    }
  })
})

describe('CoffeeLoader3D without WebGL (jsdom)', () => {
  it('detects that WebGL is missing', () => {
    expect(webglSupported()).toBe(false)
  })

  it('falls back to the 2D machine with the same API and accessible modal', async () => {
    const l = make({ drink: 'lungo' })
    l.start({ progress: 30 })
    expect(l.is3D).toBe(false)
    const r = root(l)
    expect(r.querySelector('svg.lcl-machine')).not.toBeNull()
    expect(r.querySelector('[role="progressbar"]').getAttribute('aria-valuenow')).toBe('30')
    expect(r.querySelector('.lcl-title').textContent).toContain('Café long')
    await l.done()
    expect(l.state).toBe('idle')
  })

  it('keeps the 2D close-up scene', () => {
    const l = make({ scene: 'closeup' })
    l.start()
    expect(root(l).querySelector('.lcl-closeup')).not.toBeNull()
  })

  it('keeps the chosen machine and cup in the 2D fallback', () => {
    const l = make({ machine: 'silver', cup: 'mug' })
    l.start()
    const svg = root(l).querySelector('svg')
    expect(svg.dataset.machine).toBe('silver')
    expect(svg.dataset.cup).toBe('mug')
  })

  it('treats the 2D-only classic machine as 2D', () => {
    const l = make({ machine: 'classic' })
    l.start()
    expect(l._wants3D()).toBe(false)
    expect(root(l).querySelector('[data-needle]')).not.toBeNull()
  })

  it('can be told not to use 3D', () => {
    const l = make({ render3d: false })
    l.start()
    expect(l.is3D).toBe(false)
    expect(root(l).querySelector('svg')).not.toBeNull()
  })

  it('wrap() resolves with the value and cleans up', async () => {
    const v = await CoffeeLoader3D.wrap(Promise.resolve('ok'), { closeDelay: 5, locale: 'en' })
    expect(v).toBe('ok')
    await new Promise((r) => setTimeout(r, 30))
    expect(document.querySelector('[data-litha-coffee-loading]')).toBeNull()
  })

  it('inherits the Litha messages and the time-left estimate', () => {
    const l = make({ messages: 'litha', locale: 'en' })
    l.start({ progress: 0 })
    expect(root(l).querySelector('.lcl-message').textContent).toMatch(/Litha/)
    expect(l.timeLeft).toBeNull()
  })

  it('watchFetch() uses a 3D loader for slow requests, then restores fetch', async () => {
    const wait = (ms) => new Promise((r) => setTimeout(r, ms))
    const original = (url) => wait(url === '/slow' ? 60 : 1).then(() => new Response('ok'))
    const before = globalThis.fetch
    globalThis.fetch = original
    try {
      const unwatch = CoffeeLoader3D.watchFetch({ delay: 20, closeDelay: 5, locale: 'en' })
      await fetch('/fast')
      expect(document.querySelector('[data-litha-coffee-loading]')).toBeNull()
      const slow = fetch('/slow')
      await wait(35)
      expect(root().querySelector('dialog').dataset.state).toBe('loading')
      await slow
      expect(root().querySelector('dialog').dataset.state).toBe('ready')
      unwatch()
      expect(globalThis.fetch).toBe(original)
    } finally {
      globalThis.fetch = before
    }
  })

  it('<litha-coffee-loading-3d> opens from attributes and reports progress', () => {
    defineCoffeeLoader3DElement()
    const el = document.createElement('litha-coffee-loading-3d')
    el.setAttribute('machine', 'silver')
    el.setAttribute('cup', 'mug')
    el.setAttribute('messages', 'litha')
    el.setAttribute('locale', 'en')
    document.body.appendChild(el)
    const seen = []
    el.addEventListener('coffee-progress', (e) => seen.push(e.detail))
    el.setAttribute('open', '')
    el.setAttribute('progress', '40')
    const shadow = el.querySelector('[data-litha-coffee-loading]').shadowRoot
    expect(shadow.querySelector('dialog').dataset.state).toBe('loading')
    expect(shadow.querySelector('.lcl-message').textContent).toMatch(/Litha/)
    expect(seen).toContain(40)
    el.removeAttribute('open')
    expect(shadow.querySelector('dialog').dataset.state).toBe('idle')
    el.remove()
  })

  it("machine: 'litha' falls back to a green 2D machine with a gauge, keeping the cup and its choice", () => {
    const l = make({ machine: 'litha', cup: 'paper' })
    l.start({ progress: 50 })
    expect(l.is3D).toBe(false)
    const svg = () => root(l).querySelector('svg.lcl-machine')
    expect(svg().dataset.machine).toBe('modern')
    expect(svg().dataset.cup).toBe('mug')
    expect(svg().hasAttribute('data-litha2d')).toBe(true)
    expect(svg().hasAttribute('data-paper2d')).toBe(true)
    expect(svg().querySelectorAll('.lcl-litha-gauge')).toHaveLength(1)
    l.update({ drink: 'latte' })
    expect(l._opts.machine).toBe('litha')
    expect(svg().querySelectorAll('.lcl-litha-gauge')).toHaveLength(1)
    l.update({ machine: 'silver' })
    expect(svg().hasAttribute('data-litha2d')).toBe(false)
  })

  it("cup: 'paper' falls back to the 2D mug and keeps its choice", () => {
    const l = make({ machine: 'modern', cup: 'paper' })
    l.start({ progress: 30 })
    expect(l._opts.cup).toBe('paper')
    expect(root(l).querySelector('svg')).not.toBeNull()
    l.update({ drink: 'lungo' })
    expect(l._opts.cup).toBe('paper')
  })
})
