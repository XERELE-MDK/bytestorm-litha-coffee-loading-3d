import { CoffeeLoader3D } from '../src/index.js'

const form = document.getElementById('options')
const log = document.getElementById('log')
const say = (t) => (log.textContent = t)
const wait = (ms) => new Promise((r) => setTimeout(r, ms))

// ---------------------------------------------------------------- page theme (auto / light / dark)
const pageScheme = () => {
  const t = document.documentElement.dataset.theme
  return t === 'light' || t === 'dark' ? t : 'auto'
}
const themeButtons = document.querySelectorAll('[data-theme-choice]')
const showTheme = () => themeButtons.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.themeChoice === (document.documentElement.dataset.theme || 'auto'))))
themeButtons.forEach((b) =>
  b.addEventListener('click', () => {
    document.documentElement.dataset.theme = b.dataset.themeChoice
    localStorage.setItem('lcl-demo-theme', b.dataset.themeChoice)
    showTheme()
    loader.update({ colorScheme: pageScheme() })
    jury?.update({ colorScheme: pageScheme() })
  }),
)
showTheme()

const options = () => {
  const d = new FormData(form)
  return {
    assetsUrl: new URL(import.meta.env.BASE_URL, location.href).href,
    machine: d.get('machine'),
    cup: d.get('cup'),
    drink: d.get('drink'),
    locale: d.get('locale'),
    messages: d.get('messages') === 'litha' ? 'litha' : undefined,
    reducedMotion: d.has('reducedMotion') ? true : 'auto',
    colorScheme: pageScheme(),
    render3d: !d.has('force2d'),
  }
}

let loader = new CoffeeLoader3D(options())
form.addEventListener('change', () => {
  loader.destroy()
  loader = new CoffeeLoader3D(options())
})

const demos = {
  async progress() {
    loader.start({ progress: 0 })
    say(loader.is3D ? 'Rendu 3D (WebGL).' : 'Rendu 2D (repli).')
    for (let p = 0; p <= 100 && loader.state === 'loading'; p += 2) {
      loader.setProgress(p)
      await wait(120)
    }
    if (loader.state === 'loading') await loader.done()
  },
  async indeterminate() {
    loader.start()
    await wait(5000)
    if (loader.state === 'loading') await loader.done()
  },
  async fail() {
    loader.start({ progress: 35 })
    await wait(1800)
    loader.fail()
  },
}
document.querySelectorAll('[data-demo]').forEach((b) => b.addEventListener('click', () => demos[b.dataset.demo]()))

// Capture mode for screenshots: ?shot=60&drink=latte&state=ready opens the loader at a fixed level, without auto-close.
const params = new URLSearchParams(location.search)
if (params.has('shot')) {
  loader.destroy()
  loader = new CoffeeLoader3D({ ...options(), drink: params.get('drink') ?? 'espresso', machine: params.get('machine') ?? 'modern', cup: params.get('cup') ?? 'glass', autoClose: false })
  loader.start({ progress: Number(params.get('shot')) || 60 })
  if (params.get('state') === 'ready') loader.done()
  if (params.get('state') === 'error') loader.fail()
}

// ---------------------------------------------------------------- jury section
const juryLog = document.getElementById('jury-log')
const jurySay = (t) => (juryLog.textContent = t)
const assetsUrl = new URL(import.meta.env.BASE_URL, location.href).href
const litha = { assetsUrl, machine: 'litha', cup: 'glass', drink: 'espresso', messages: 'litha', locale: 'fr', closeDelay: 1400 }
let jury = null
// A new loader per proof, so every option (including the 2D fallback) applies cleanly.
const fresh = (opts = {}) => {
  jury?.destroy()
  jury = new CoffeeLoader3D({ ...litha, colorScheme: pageScheme(), ...opts })
  return jury
}
const fill = async (l, step = 2, delay = 120) => {
  l.start({ progress: 0 })
  for (let p = 0; p <= 100 && l.state === 'loading'; p += step) {
    l.setProgress(p)
    await wait(delay)
  }
  if (l.state === 'loading') await l.done()
}
const mode = (l) => (l.is3D ? '3D (WebGL)' : '2D')

const juryDemos = {
  async colors() {
    const l = fresh({ drink: 'lungo', cup: 'paper' })
    jurySay('La machine verte et crème aux couleurs Litha Espresso, modélisée dans Blender, avec des messages tirés du site de Litha.')
    await fill(l, 2, 130)
  },
  async pour() {
    const l = fresh({ machine: 'silver', cup: 'glass', drink: 'cappuccino' })
    await fill(l, 2, 110)
  },
  async startstop() {
    const l = fresh()
    jurySay('loader.start()… puis loader.stop() 3 s plus tard.')
    l.start()
    await wait(3000)
    l.stop()
    jurySay('loader.stop() : fermé.')
  },
  async indeterminate() {
    const l = fresh({ drink: 'latte' })
    jurySay('Sans progression connue, le verre monte lentement sans jamais paraître fini trop tôt.')
    l.start()
    await wait(5500)
    if (l.state === 'loading') await l.done()
  },
  async progress() {
    const l = fresh({ machine: 'silver', cup: 'mug' })
    jurySay('setProgress() à vitesse réelle : le temps restant est estimé (« 40 % · ≈ 3 s »), le pourcentage s’affiche aussi sur l’écran de la machine.')
    await fill(l, 2, 120)
  },
  async reduced() {
    const l = fresh({ reducedMotion: true })
    jurySay('Animations réduites : caméra fixe, vapeur figée, pas de gouttes.')
    await fill(l, 5, 200)
  },
  async styles() {
    const combos = [['litha', 'paper'], ['litha', 'glass'], ['modern', 'cup'], ['modern', 'latte'], ['silver', 'mug'], ['silver', 'ribbed']]
    for (const [machine, cup] of combos) {
      const l = fresh({ machine, cup, autoClose: false })
      l.start({ progress: 65 })
      jurySay(`machine: '${machine}', cup: '${cup}' (chargement des modèles…)`)
      for (let i = 0; i < 30 && !l.is3D; i++) await wait(100)
      jurySay(`machine: '${machine}', cup: '${cup}' : ${mode(l)}`)
      await wait(1800)
      if (jury !== l || l.state !== 'loading') return
    }
    jury.close()
  },
  async drinks() {
    for (const drink of ['espresso', 'lungo', 'cappuccino', 'latte']) {
      const l = fresh({ drink, autoClose: false })
      jurySay(`Boisson : ${drink}`)
      await fill(l, 5, 70)
      await wait(900)
      if (jury !== l) return
      l.close()
    }
  },
  async fallback() {
    const l = fresh({ render3d: false, machine: 'silver', cup: 'mug' })
    jurySay('render3d: false (ou pas de WebGL) : même machine et même tasse, dessinées en 2D, même API.')
    await fill(l, 3, 110)
  },
  async watch() {
    jury?.destroy()
    jurySay('CoffeeLoader3D.watchFetch() : la requête rapide ne montre rien, la lente ouvre le chargeur.')
    const realFetch = window.fetch
    // Only the fake /api/ calls are slowed down and watched; the 3D models still load normally.
    window.fetch = (url, init) =>
      String(url).includes('/api/')
        ? wait(String(url).includes('slow') ? 4000 : 100).then(() => new Response('{}'))
        : realFetch(url, init)
    const unwatch = CoffeeLoader3D.watchFetch({ ...litha, delay: 400, filter: (url) => url.includes('/api/') })
    try {
      await fetch('/api/fast')
      jurySay('Requête rapide (100 ms) : aucun chargeur. Requête lente (4 s) en cours…')
      await fetch('/api/slow')
      jurySay('Requête lente terminée : chargeur fermé automatiquement.')
      await wait(1600)
    } finally {
      unwatch()
      window.fetch = realFetch
    }
  },
  async fail() {
    const l = fresh()
    l.start({ progress: 40 })
    await wait(1800)
    l.fail('Le serveur ne répond pas, réessayez.')
  },
}

document.querySelectorAll('[data-jury]').forEach((b) =>
  b.addEventListener('click', () => {
    jurySay('')
    juryDemos[b.dataset.jury]().catch((err) => jurySay(`Erreur : ${err.message}`))
  }),
)

// Warm the model cache while the visitor reads the page: the first loader then opens straight in 3D.
const base = new URL(import.meta.env.BASE_URL, location.href).href
const warm = () =>
  CoffeeLoader3D.preload({ assetsUrl: base, machine: 'litha', cup: 'paper' })
    .then(() => CoffeeLoader3D.preload({ assetsUrl: base, machine: 'litha', cup: 'glass' })).then(() => CoffeeLoader3D.preload({ assetsUrl: base, machine: 'silver', cup: 'mug' }))
;(window.requestIdleCallback ?? ((cb) => setTimeout(cb, 300)))(warm)
