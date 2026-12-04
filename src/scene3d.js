import * as THREE from 'three'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'

// Real-time scene: the machine and the cup come from the Blender models (assets/machines/*.glb and
// assets/cups/*.glb); the drink, the streams, the steam, the drops and the spill are drawn here so they can move.

export const DRINK_LAYERS = {
  espresso: [{ color: 'coffee', share: 0.82 }, { color: 'crema', share: 0.18, float: true }],
  lungo: [{ color: 'coffee', share: 0.88 }, { color: 'crema', share: 0.12, float: true }],
  cappuccino: [{ color: 'coffee', share: 0.4 }, { color: 'milk', share: 0.3 }, { color: 'foam', share: 0.3 }],
  latte: [{ color: 'milk', share: 0.5 }, { color: 'coffee', share: 0.3 }, { color: 'foam', share: 0.2 }],
}

const ORIGIN = new THREE.Vector3()
const COLORS = { coffee: 0x2a140a, crema: 0xb8783d, milk: 0xefe4d4, foam: 0xfffaf2, stream: 0xb8783d }

/** Same rule as the 2D loader: layers fill bottom to top, the crema floats on top. */
export function layerHeights(layers, level, totalHeight) {
  const filled = Math.min(1, Math.max(0, level)) * totalHeight
  const floatSize = layers.filter((l) => l.float).reduce((s, l) => s + l.share * totalHeight, 0)
  const floatHeight = Math.min(floatSize, filled * 0.35, filled)
  const liquid = filled - floatHeight
  const liquidShare = layers.filter((l) => !l.float).reduce((s, l) => s + l.share, 0)
  let offset = 0
  return layers.map((layer) => {
    if (layer.float) return floatSize ? floatHeight * ((layer.share * totalHeight) / floatSize) : 0
    const size = (layer.share / liquidShare) * (totalHeight - floatSize)
    const h = Math.min(size, Math.max(0, liquid - offset))
    offset += size
    return h
  })
}

function softDotTexture() {
  const c = document.createElement('canvas')
  c.width = c.height = 64
  const g = c.getContext('2d')
  const grad = g.createRadialGradient(32, 32, 0, 32, 32, 32)
  grad.addColorStop(0, 'rgba(255,255,255,0.9)')
  grad.addColorStop(0.4, 'rgba(255,255,255,0.35)')
  grad.addColorStop(1, 'rgba(255,255,255,0)')
  g.fillStyle = grad
  g.fillRect(0, 0, 64, 64)
  return new THREE.CanvasTexture(c)
}

function stripesTexture() {
  const c = document.createElement('canvas')
  c.width = 4
  c.height = 64
  const g = c.getContext('2d')
  for (let y = 0; y < 64; y++) {
    const v = 150 + Math.round(60 * Math.sin((y / 64) * Math.PI * 4))
    g.fillStyle = `rgb(${v},${v},${v})`
    g.fillRect(0, y, 4, 1)
  }
  const t = new THREE.CanvasTexture(c)
  t.wrapS = t.wrapT = THREE.RepeatWrapping
  return t
}

// Parsed models, shared by every scene of the page: a loader opened again (or another loader with the
// same machine or cup) gets a clone at once instead of downloading and parsing the file again.
const modelCache = new Map()
export function loadModel(url) {
  if (!modelCache.has(url)) {
    const promise = new GLTFLoader().loadAsync(url).catch((err) => {
      modelCache.delete(url) // let a later loader try again
      throw err
    })
    modelCache.set(url, promise)
  }
  return modelCache.get(url).then((gltf) => gltf.scene.clone(true))
}

/**
 * Creates the 3D scene inside `container`. Returns a controller; `ready` rejects if the model can't load.
 * Options: machineUrl, cupUrl (glTF models), drink, reducedMotion (() => boolean).
 */
export function createScene(container, { machineUrl, cupUrl, drink = 'espresso', reducedMotion = () => false } = {}) {
  const canvas = document.createElement('canvas')
  canvas.className = 'lcl-3d'
  canvas.setAttribute('aria-hidden', 'true')
  canvas.style.cssText = 'display:block;width:100%;aspect-ratio:4/5;border-radius:14px;background:var(--lcl-3d-bg)'
  container.appendChild(canvas)

  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'low-power' })
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2))
  renderer.outputColorSpace = THREE.SRGBColorSpace
  renderer.toneMapping = THREE.AgXToneMapping
  renderer.toneMappingExposure = 0.78
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = THREE.PCFSoftShadowMap

  const scene = new THREE.Scene()
  const pmrem = new THREE.PMREMGenerator(renderer)
  const envTexture = pmrem.fromScene(new RoomEnvironment(), 0.04).texture
  scene.environment = envTexture
  scene.environmentIntensity = 0.32

  const camera = new THREE.PerspectiveCamera(28, 4 / 5, 0.05, 10)
  const target = new THREE.Vector3(0, 0.205, 0)

  const key = new THREE.DirectionalLight(0xfff1e0, 2.2)
  key.position.set(-0.6, 0.9, 0.8)
  key.castShadow = true
  key.shadow.mapSize.set(1024, 1024)
  Object.assign(key.shadow.camera, { left: -0.4, right: 0.4, top: 0.6, bottom: -0.1, near: 0.1, far: 3 })
  key.shadow.bias = -0.0005
  scene.add(key)
  const rim = new THREE.DirectionalLight(0xd9ecff, 1.4)
  rim.position.set(0.7, 0.6, -0.6)
  scene.add(rim)

  const floor = new THREE.Mesh(new THREE.CircleGeometry(0.8, 48), new THREE.ShadowMaterial({ opacity: 0.45 }))
  floor.rotation.x = -Math.PI / 2
  floor.receiveShadow = true
  scene.add(floor)

  const state = { level: 0, shownLevel: 0, phase: 'idle', progress: null, drink, liquid: null, layers: [], time: 0 }
  const dot = softDotTexture()
  const stripes = stripesTexture()
  const groups = { drink: new THREE.Group(), streams: new THREE.Group(), steam: new THREE.Group(), drops: new THREE.Group() }
  Object.values(groups).forEach((g) => scene.add(g))
  let screen = null
  let spill = null
  let anchors = {}

  function buildDrink() {
    groups.drink.clear()
    state.layers = DRINK_LAYERS[state.drink].map((l) => {
      const mat = new THREE.MeshPhysicalMaterial({ color: COLORS[l.color], roughness: l.color === 'coffee' ? 0.08 : 0.55, clearcoat: l.color === 'coffee' ? 0.6 : 0 })
      const mesh = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 48), mat)
      mesh.visible = false
      groups.drink.add(mesh)
      return { ...l, mesh }
    })
  }

  function drawScreen() {
    if (!screen) return
    const { ctx, texture } = screen
    const text = state.phase === 'ready' ? '✓' : state.phase === 'error' ? '!' : state.progress == null ? '☕' : `${Math.round(state.progress)} %`
    const bar = Math.round(Math.min(1, state.shownLevel) * 200)
    // Redraw and re-upload the texture only when what the screen shows changes.
    const key = `${text}|${bar}`
    if (screen.key === key) return
    screen.key = key
    const w = ctx.canvas.width
    const h = ctx.canvas.height
    ctx.fillStyle = '#04140a'
    ctx.fillRect(0, 0, w, h)
    ctx.fillStyle = '#9ff0bf'
    ctx.textAlign = 'center'
    ctx.font = `700 ${Math.round(h * 0.38)}px system-ui, sans-serif`
    ctx.fillText(text, w / 2, h * 0.55)
    ctx.fillStyle = 'rgba(255,255,255,0.15)'
    ctx.fillRect(w * 0.15, h * 0.74, w * 0.7, h * 0.07)
    ctx.fillStyle = '#7fd6a2'
    ctx.fillRect(w * 0.15, h * 0.74, w * 0.7 * (bar / 200), h * 0.07)
    texture.needsUpdate = true
  }

  // Prepares a loaded model: shadows, see-through glass, collects the anchors.
  function prepare(root) {
    root.traverse((o) => {
      if (o.name.startsWith('Anchor')) anchors[o.name] = o
      if (!o.isMesh) return
      o.userData.shared = true // geometry and material belong to the model cache: never disposed here
      o.castShadow = true
      o.receiveShadow = true
      const name = o.material?.name ?? ''
      if (name === 'Glass') {
        o.material = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.04, metalness: 0, transparent: true, opacity: 0.16, clearcoat: 1, clearcoatRoughness: 0.05, envMapIntensity: 2.2, depthWrite: false })
        o.userData.ownMaterial = true
        o.castShadow = false
        o.renderOrder = 2
      }
      if (name === 'Screen') o.visible = false // replaced by a canvas texture below
    })
    scene.add(root)
  }

  const ready = Promise.all([loadModel(machineUrl), loadModel(cupUrl)]).then(([machine, cup]) => {
    prepare(machine)
    machine.updateMatrixWorld(true)
    // The cup stands on the machine's grate, under the nozzles.
    const cupAnchor = anchors.AnchorCup
    if (cupAnchor) cup.position.copy(cupAnchor.getWorldPosition(new THREE.Vector3()))
    prepare(cup)
    cup.updateMatrixWorld(true)

    const sa = anchors.AnchorScreen
    if (sa) {
      const c = document.createElement('canvas')
      c.width = 256
      c.height = 176
      const texture = new THREE.CanvasTexture(c)
      texture.colorSpace = THREE.SRGBColorSpace
      const plane = new THREE.Mesh(
        new THREE.PlaneGeometry(sa.userData.width ?? 0.072, sa.userData.height ?? 0.05),
        new THREE.MeshBasicMaterial({ map: texture, toneMapped: false }),
      )
      plane.position.copy(sa.getWorldPosition(new THREE.Vector3()))
      scene.add(plane)
      screen = { ctx: c.getContext('2d'), texture }
    }
    const la = anchors.AnchorLiquid
    const d = la.userData
    state.liquid = {
      base: la.getWorldPosition(new THREE.Vector3()),
      radiusBottom: d.radiusBottom ?? d.radius ?? 0.0285,
      radiusTop: d.radiusTop ?? d.radius ?? 0.0285,
      height: d.height ?? 0.074,
      opaque: !!d.opaque,
    }
    for (const name of ['AnchorSpout0', 'AnchorSpout1']) {
      const a = anchors[name]
      if (!a) continue
      const mat = new THREE.MeshStandardMaterial({ color: COLORS.stream, roughness: 0.2, emissive: 0x3a1a05, map: stripes.clone() })
      mat.map.repeat.set(1, 3)
      mat.map.needsUpdate = true
      const s = new THREE.Mesh(new THREE.CylinderGeometry(0.0016, 0.0013, 1, 12, 1, true), mat)
      s.userData.top = a.getWorldPosition(new THREE.Vector3())
      groups.streams.add(s)
      const drop = new THREE.Mesh(new THREE.SphereGeometry(0.0022, 12, 8), new THREE.MeshStandardMaterial({ color: COLORS.stream, roughness: 0.2 }))
      drop.userData.top = s.userData.top
      drop.visible = false
      groups.drops.add(drop)
    }
    for (let i = 0; i < 22; i++) {
      const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: dot, color: 0xeef3f0, transparent: true, opacity: 0, depthWrite: false }))
      sp.userData.seed = Math.random()
      groups.steam.add(sp)
    }
    spill = new THREE.Mesh(new THREE.CircleGeometry(0.06, 40), new THREE.MeshPhysicalMaterial({ color: COLORS.coffee, roughness: 0.05, clearcoat: 1 }))
    spill.rotation.x = -Math.PI / 2
    spill.scale.set(1.3, 0.7, 1)
    spill.position.set(state.liquid.base.x, (cupAnchor ? cupAnchor.getWorldPosition(new THREE.Vector3()).y : state.liquid.base.y) + 0.001, state.liquid.base.z)
    spill.visible = false
    scene.add(spill)
    buildDrink()
  })

  // The drink is made of frustum layers that follow the shape of the container (straight or tapered).
  const radiusAt = (z) => {
    const { radiusBottom, radiusTop, height } = state.liquid
    return radiusBottom + (radiusTop - radiusBottom) * (z / height) - 0.0008
  }

  function updateDrink(level) {
    if (!state.liquid) return 0
    const { base, height } = state.liquid
    const heights = layerHeights(DRINK_LAYERS[state.drink], level, height)
    let z = 0
    state.layers.forEach((l, i) => {
      const h = heights[i]
      l.mesh.visible = h > 0.0003
      if (l.mesh.visible) {
        // Rebuilt only when it changes by a quarter of a millimetre, not on every frame of the animation.
        const key = `${Math.round(z / 0.00025)}:${Math.round(h / 0.00025)}`
        if (l.mesh.userData.key !== key) {
          l.mesh.geometry.dispose()
          l.mesh.geometry = new THREE.CylinderGeometry(radiusAt(z + h), radiusAt(z), h, 40)
          l.mesh.userData.key = key
        }
        l.mesh.position.set(base.x, base.y + z + h / 2, base.z)
      }
      z += h
    })
    return base.y + z
  }

  function frame(dt) {
    state.time += dt
    const reduced = reducedMotion()
    state.shownLevel = reduced ? state.level : state.shownLevel + (state.level - state.shownLevel) * Math.min(1, dt * 5)
    const surface = updateDrink(state.shownLevel)
    const pouring = state.phase === 'loading'

    groups.streams.children.forEach((s) => {
      const top = s.userData.top
      const len = Math.max(0.001, top.y - surface)
      s.visible = pouring && !!state.liquid
      s.scale.set(1, len, 1)
      s.position.set(top.x, top.y - len / 2, top.z)
      if (!reduced) s.material.map.offset.y += dt * 2.2
    })

    // Drops fall once when the coffee is ready.
    groups.drops.children.forEach((d, i) => {
      if (state.phase !== 'ready' || reduced) {
        d.visible = false
        return
      }
      const t = Math.max(0, (state.readyTime ?? 0) - i * 0.3)
      const fall = 1.6 * t * t
      d.visible = t > 0 && t < 0.9 && d.userData.top.y - fall > surface
      d.position.set(d.userData.top.x, d.userData.top.y - fall, d.userData.top.z)
    })
    if (state.phase === 'ready') state.readyTime = (state.readyTime ?? 0) + dt

    // Steam: lighter while pouring, denser when ready; frozen in place under reduced motion.
    const strength = state.phase === 'ready' ? 0.32 : pouring ? 0.18 : 0
    groups.steam.children.forEach((sp, i) => {
      const seed = sp.userData.seed
      const life = reduced ? 0.45 + 0.4 * seed : (state.time * 0.35 + seed) % 1
      const base = state.liquid?.base ?? ORIGIN
      const rise = 0.015 + life * 0.09
      sp.position.set(base.x + Math.sin(seed * 20 + life * 6) * 0.012 * (0.5 + life), surface + rise, base.z + Math.cos(seed * 13) * 0.008)
      const size = 0.018 + life * 0.045
      sp.scale.set(size, size, size)
      sp.material.opacity = strength * Math.sin(Math.PI * life) * (i % 2 ? 0.8 : 1)
    })

    if (spill) spill.visible = state.phase === 'error'
    drawScreen()

    // A slow sway of the camera around the machine; still under reduced motion.
    const angle = reduced ? 0.32 : 0.32 + Math.sin(state.time * 0.25) * 0.12
    const dist = 1.28
    camera.position.set(Math.sin(angle) * dist, 0.46, Math.cos(angle) * dist)
    camera.lookAt(target)
    renderer.render(scene, camera)
  }

  let raf = 0
  let last = 0
  const loop = (now) => {
    const dt = last ? Math.min(0.05, (now - last) / 1000) : 0.016
    last = now
    frame(dt)
    raf = requestAnimationFrame(loop)
  }

  function resize() {
    const w = canvas.clientWidth || 300
    const h = canvas.clientHeight || 375
    renderer.setSize(w, h, false)
    camera.aspect = w / h
    camera.updateProjectionMatrix()
  }
  const ro = typeof ResizeObserver === 'function' ? new ResizeObserver(resize) : null
  ro?.observe(canvas)

  return {
    canvas,
    ready,
    setLevel(level, phase, progress) {
      state.level = Math.min(1, Math.max(0, level))
      if (phase !== state.phase) {
        state.phase = phase
        state.readyTime = 0
      }
      state.progress = progress
    },
    setDrink(name) {
      if (!DRINK_LAYERS[name] || name === state.drink) return
      state.drink = name
      buildDrink()
    },
    play() {
      if (raf) return
      resize()
      last = 0
      raf = requestAnimationFrame(loop)
    },
    pause() {
      cancelAnimationFrame(raf)
      raf = 0
    },
    dispose() {
      this.pause()
      ro?.disconnect()
      scene.traverse((o) => {
        if (!o.userData.shared) o.geometry?.dispose()
        if (o.userData.shared && !o.userData.ownMaterial) return
        const mats = Array.isArray(o.material) ? o.material : o.material ? [o.material] : []
        mats.forEach((m) => {
          m.map?.dispose()
          m.dispose()
        })
      })
      dot.dispose()
      stripes.dispose()
      envTexture.dispose()
      pmrem.dispose()
      renderer.dispose()
      renderer.forceContextLoss() // browsers allow only a few live WebGL contexts per page
      canvas.remove()
    },
  }
}
