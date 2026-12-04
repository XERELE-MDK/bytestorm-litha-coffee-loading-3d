# User guide and choosing guide

*English · [Français](GUIDE.fr.md)*

This guide goes with the [README](../README.md) (the full option reference): it explains **how** to use the 3D loader in a real project and **what to choose** for your situation.

## 1. Install

```bash
npm install bytestorm-litha-coffee-loading-3d three
```

The models ship in the package (`assets/machines/*.glb`, `assets/cups/*.glb`) and are found on their own with Vite, webpack 5, Parcel or esbuild. If your setup serves them from somewhere else (a CDN, a `public/` folder), copy the `assets/` folder there and pass its URL:

```js
new CoffeeLoader3D({ assetsUrl: '/static/coffee/' })
```

## 2. Three ways to use it

**a. Around a promise (simplest).** The loader opens, then closes by itself, whether the promise succeeds or fails.

```js
import { CoffeeLoader3D } from 'bytestorm-litha-coffee-loading-3d'
const user = await CoffeeLoader3D.wrap(fetch('/api/user').then((r) => r.json()))
```

**b. With real progress.** For an upload, a long computation or several steps. The time left is shown by itself.

```js
const loader = new CoffeeLoader3D({ drink: 'lungo', cup: 'mug' })
loader.start({ progress: 0 })
for (const [i, step] of steps.entries()) {
  await step()
  loader.setProgress(((i + 1) / steps.length) * 100)
}
await loader.done()
```

**c. A download.** `loader.fetch()` reads the `Content-Length` header and fills the cup at the real pace.

```js
const response = await loader.fetch('/exports/report.pdf')
```

**And for a whole app:** `CoffeeLoader3D.watchFetch()` once at startup shows the loader for every request slower than 400 ms, never for fast ones.

```js
const unwatch = CoffeeLoader3D.watchFetch({ delay: 400, filter: (url) => url.startsWith('/api/') })
```

On an error, call `loader.fail('Message')`: the coffee spills and a Close button appears.

## 3. In your framework

The `<litha-coffee-loading-3d>` web component works everywhere. Register it once:

```js
import { defineCoffeeLoader3DElement } from 'bytestorm-litha-coffee-loading-3d'
defineCoffeeLoader3DElement()
```

**React**

```jsx
export function Saving({ busy, percent }) {
  return <litha-coffee-loading-3d open={busy ? '' : undefined} progress={percent} machine="silver" cup="mug" />
}
```

**Vue**

```vue
<litha-coffee-loading-3d :open="busy || null" :progress="percent" cup="latte" @coffee-close="busy = false" />
```

In `vite.config.js`: `vue({ template: { compilerOptions: { isCustomElement: (t) => t === 'litha-coffee-loading-3d' } } })`.

**Angular**

```ts
// in the (standalone) component or the module
schemas: [CUSTOM_ELEMENTS_SCHEMA]
```

```html
<litha-coffee-loading-3d [attr.open]="busy ? '' : null" [attr.progress]="percent" machine="silver"></litha-coffee-loading-3d>
```

**Svelte**

```svelte
<litha-coffee-loading-3d open={busy || undefined} progress={percent} cup="cup" />
```

Prefer the JavaScript API? Create a `CoffeeLoader3D` in an effect (`useEffect`, `onMounted`, `ngOnInit`) and call `destroy()` on unmount: it also frees the WebGL context.

## 4. Customise

```js
new CoffeeLoader3D({
  machine: 'litha',              // 'modern' | 'silver' | 'litha'
  cup: 'paper',                  // 'glass' | 'ribbed' | 'mug' | 'cup' | 'latte' | 'paper'
  drink: 'cappuccino',           // 'espresso' | 'lungo' | 'cappuccino' | 'latte'
  locale: 'en',
  title: 'Sending your order',
  messages: 'litha',             // or your own: ['Grinding the beans…', 'Tamping…']
  colorScheme: 'auto',           // 'light' | 'dark' to match your site
  theme: { accent: '#006638' },
})
```

**One look per page:**

```js
// home.js
CoffeeLoader3D.setDefaults({ machine: 'silver', cup: 'mug' })
// checkout.js
CoffeeLoader3D.setDefaults({ machine: 'modern', cup: 'cup', drink: 'espresso' })
```

## 5. Choosing well

### Which machine?

| Context | `machine` |
|---|---|
| Litha Espresso website, partner demo, the brand first | `'litha'` (green and cream) |
| Dark website, professional app, dashboard | `'modern'` (default, anthracite) |
| Light website, corporate, premium e-commerce | `'silver'` |

### Which container?

| To… | `cup` |
|---|---|
| Show progress most clearly (visible layers) | `'glass'` or `'ribbed'` |
| Feature the brand | `'paper'` (green Litha paper cup) or `'mug'` ("Litha" badge) |
| Match the drink | espresso → `'cup'` or `'ribbed'`, lungo → `'mug'`, latte and cappuccino → `'latte'` or `'glass'` |

### Which drink?

A nod to the waiting time: **espresso** for a short wait, **lungo** for a long one, **cappuccino / latte** for several steps (the layers visibly rise).

### Which messages?

Funny ones (default) for a general audience; `messages: 'litha'` on a Litha Espresso site or to present the partner; your own list for your product's tone.

### Behaviour

| Question | Recommendation |
|---|---|
| Known duration? | Yes → `setProgress()` (the time left shows by itself; `timeLeft: false` hides it); no → keep indeterminate (the cup never looks finished too early) |
| Many requests across the app? | `CoffeeLoader3D.watchFetch()` once at startup instead of a loader per call |
| Under 400 ms of waiting? | Show nothing: a flashing loader hurts more than it helps |
| First opening must be in 3D at once? | Call `CoffeeLoader3D.preload({ machine, cup })` on page load |
| Users on old phones or slow connections? | Keep the default: if the 3D takes more than 5 s, the same machine is drawn in 2D meanwhile; or `render3d: false` for 2D only |
| Should users be able to cancel? | `cancelable: true` and listen to the `cancel` event to abort your request |
| Auto-close? | Keep `autoClose: true`; `false` only if the result must be read before going on |
| Sound? | Keep it off (default); turn it on only after a user gesture, never on page load |
| Motion? | Never force motion: `reducedMotion: 'auto'` follows the system setting |

### Accessibility: what is left to you

- Give a `title` that says **what** is loading ("Sending your order"), not just "Loading".
- On errors, give `fail()` a useful message ("The server is not answering, try again").
- Don't run two loaders at once: reuse the same instance, or use `watchFetch()`.

## 6. Performance

- three.js and the models are downloaded only the first time a loader opens (or on `preload()`), then kept in memory: every later loader of the page opens at once.
- The scene renders only while the modal is open; `destroy()` frees the WebGL context.
- Each machine weighs 210-290 KB and each cup 20-270 KB: load only the pair you use.

## 7. Troubleshooting

| Problem | Fix |
|---|---|
| Nothing shows | Call `start()` once `document.body` exists (not in the `<head>` without `defer`) |
| Server-side rendering | Create the loader on the client only; the constructor does not touch the DOM, `start()` does |
| Stays in 2D | No WebGL in this browser, or the models were not found: check `assetsUrl` and the console (a warning says why) |
| Models not found after a build | Copy `node_modules/bytestorm-litha-coffee-loading-3d/assets/` to your static folder and set `assetsUrl` |
| Your CSP blocks it | Allow `style-src 'unsafe-inline'` (Shadow DOM styles) and `connect-src` for the folder that serves the `.glb` files |
