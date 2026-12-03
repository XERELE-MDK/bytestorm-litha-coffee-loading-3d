import { CoffeeLoader3D } from '../src/index.js'

const form = document.getElementById('options')
const log = document.getElementById('log')
const say = (t) => (log.textContent = t)
const wait = (ms) => new Promise((r) => setTimeout(r, ms))

const options = () => {
  const d = new FormData(form)
  return {
    assetsUrl: new URL(import.meta.env.BASE_URL, location.href).href,
    machine: d.get('machine'),
    cup: d.get('cup'),
    drink: d.get('drink'),
    locale: d.get('locale'),
    reducedMotion: d.has('reducedMotion') ? true : 'auto',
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
