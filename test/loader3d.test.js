import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { afterEach, describe, expect, it } from 'vitest'
import { CoffeeLoader3D, webglSupported } from '../src/index.js'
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

describe('Blender model (assets/litha-machine.glb)', () => {
  const buf = readFileSync(join(process.cwd(), 'assets', 'litha-machine.glb'))
  const jsonLength = buf.readUInt32LE(12)
  const gltf = JSON.parse(buf.subarray(20, 20 + jsonLength).toString('utf8'))
  const names = gltf.nodes.map((n) => n.name)

  it('is a binary glTF 2.0 file', () => {
    expect(buf.subarray(0, 4).toString('ascii')).toBe('glTF')
    expect(buf.readUInt32LE(4)).toBe(2)
  })
  it('contains the anchors the web scene needs, with their sizes', () => {
    for (const a of ['AnchorLiquid', 'AnchorSpout0', 'AnchorSpout1', 'AnchorScreen']) expect(names).toContain(a)
    const liquid = gltf.nodes.find((n) => n.name === 'AnchorLiquid')
    expect(liquid.extras.radius).toBeGreaterThan(0.02)
    expect(liquid.extras.height).toBeGreaterThan(0.05)
  })
  it('has the machine parts and a Glass material, but no render-only drink', () => {
    for (const part of ['BodyTop', 'Panel', 'Spout', 'Tray', 'GlassOuter', 'GlassInner']) expect(names).toContain(part)
    expect(gltf.materials.map((m) => m.name)).toContain('Glass')
    expect(names).not.toContain('CoffeeLiquid')
    expect(names).not.toContain('Floor')
  })
  it('stays light enough for the web', () => {
    expect(buf.length).toBeLessThan(400 * 1024)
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
})
