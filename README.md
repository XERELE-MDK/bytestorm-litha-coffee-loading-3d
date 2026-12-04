# ByteStorm · litha-coffee-loading-3d

*English · [Français](README.fr.md)*

**Turn a loading time into a coffee break.** A loading modal where a Litha Espresso coffee machine, **modelled in Blender** and drawn in **real-time 3D** (WebGL, three.js), fills a glass while your app works.
Built by team ByteStorm for the Nuit de l'Info 2026, Litha Espresso Chartres challenge.

**[▶ Live demo](https://defi-sec2-bytestorm.nuit2026.com/)** · [User guide](docs/GUIDE.md) · [Challenge file](docs/CHALLENGE.md) · [npm](https://www.npmjs.com/package/bytestorm-litha-coffee-loading-3d)

![Blender render of the anthracite Litha Espresso machine pouring coffee into a double-wall glass](renders/hero.webp)

- Accessible modal: native `<dialog>`, `role="progressbar"`, screen-reader announcements, keyboard, `prefers-reduced-motion`
- **Indeterminate** loading or **real progress 0-100 %**, with the time left ("62 % · ≈ 4 s") and the percentage on the machine's screen
- Coffee streams, layers that rise in the cup (coffee, crema, milk, foam), steam, last drops, a spill on error, shadows and reflections
- **3 machines × 6 containers**, including a Litha green and cream machine and a green Litha paper cup, each a separate glTF model you can reuse anywhere
- Plain JavaScript API and a `<litha-coffee-loading-3d>` web component for React, Vue, Angular, Svelte or plain HTML
- Light and dark modes, French and English, funny messages or facts about Litha Espresso, optional sound (off by default)
- Never blocks: if WebGL is missing or a model can't load, the same machine and cup are drawn in 2D with the same API

## Install

```bash
npm install bytestorm-litha-coffee-loading-3d three
```

`three` is a peer dependency, shared with your app if you already use it.

## Quick start

```js
import { CoffeeLoader3D } from 'bytestorm-litha-coffee-loading-3d'

const loader = new CoffeeLoader3D({ machine: 'silver', cup: 'mug', drink: 'cappuccino' })
loader.start()           // indeterminate
loader.setProgress(42)   // real progress, 0-100 (shows the time left)
await loader.done()      // full cup, then the modal closes
```

Around a promise, in one line:

```js
const data = await CoffeeLoader3D.wrap(fetch('/api/data').then((r) => r.json()), { cup: 'latte' })
```

A download with real progress (uses the `Content-Length` header):

```js
const response = await loader.fetch('/big-file.zip')
```

Every slow request of your app, in one line (only requests slower than 400 ms show the loader):

```js
const unwatch = CoffeeLoader3D.watchFetch({ delay: 400, messages: 'litha' })
```

Open straight in 3D: download three.js and the models while the visitor reads the page.

```js
CoffeeLoader3D.preload({ machine: 'silver', cup: 'mug' })
```

## Styles

![Blender renders of several machine and container combinations](renders/combos.webp)

| `machine` | Model |
|---|---|
| `'modern'` (default) | Anthracite machine, control panel with screen, central spout, steel grate |
| `'litha'` | Litha green and cream machine: lacquered green body, cream front panel with a screen and a pressure gauge, chrome cup-warmer rails, group head with a portafilter (shown as the green 2D machine without WebGL) |
| `'silver'` | Brushed-silver machine, black touch screen, side dial, tall chrome spout column with a lit ring, black grille |

| `cup` | Model |
|---|---|
| `'glass'` (default) | Double-wall glass with handle |
| `'ribbed'` | Ribbed tumbler |
| `'mug'` | Straight porcelain mug with a black "Litha" badge |
| `'cup'` | Flared porcelain cup on a saucer |
| `'latte'` | Tapered porcelain latte cup |
| `'paper'` | Green take-away paper cup with a white rolled rim and "Litha" in white, in Litha's font (Poppins) (shown as the mug without WebGL) |

One look per page:

```js
CoffeeLoader3D.setDefaults({ machine: 'silver', cup: 'mug' })   // home page
CoffeeLoader3D.setDefaults({ machine: 'modern', cup: 'cup' })   // checkout page
```

## Options

| Option | Type | Default | Description |
|---|---|---|---|
| `machine` | `'modern' \| 'silver' \| 'litha'` | `'modern'` | Machine model; `'litha'` for the Litha Espresso colours |
| `cup` | `'glass' \| 'ribbed' \| 'mug' \| 'cup' \| 'latte' \| 'paper'` | `'glass'` | Container model |
| `drink` | `'espresso' \| 'lungo' \| 'cappuccino' \| 'latte'` | `'espresso'` | Layers and colours of the drink |
| `locale` | `'fr' \| 'en'` | from `<html lang>` | Language of the built-in texts |
| `messages` | `string[] \| 'litha' \| false` | funny messages | Shown in turn while loading; `'litha'` for facts published by Litha Espresso (in-house roasting, wood-pellet roaster, coffee shipped by sail…); `false` for none |
| `messageInterval` | number (ms) | `2600` | Time between messages |
| `timeLeft` | boolean | `true` | With real progress, shows an estimate of the time left |
| `labels` | object | — | Override any text (`title`, `ready`, `readyHint`, `failed`, `drink`, `close`, `cancel`, `progress`, `percent`, `timeLeft`, `started`, `milestone`, `drinks`) |
| `title` | string | — | Replaces the default title |
| `colorScheme` | `'auto' \| 'light' \| 'dark'` | `'auto'` | `'auto'` follows the system setting; the others force it |
| `theme` | object | Litha colours | Colours of the window: `accent`, `accentLight`, `onAccent`, `background`, `text`, `muted`, `focus`, `font`… |
| `sound` | boolean | `false` | Synthesised pouring sound and a ding when ready |
| `autoClose` | boolean | `true` | Close by itself after `done()` |
| `closeDelay` | number (ms) | `1600` | How long the full cup stays on screen |
| `cancelable` | boolean | `false` | Cancel button, and Escape cancels |
| `reducedMotion` | `'auto' \| true` | `'auto'` | `'auto'` follows the system setting; `true` always reduces motion |
| `container` | HTMLElement | `document.body` | Where the component is attached |
| `assetsUrl` | string | the package's `assets/` folder | Folder that holds `machines/<machine>.glb` and `cups/<cup>.glb`; set it if your bundler or CDN serves them elsewhere |
| `render3d` | boolean | `true` | `false` keeps the 2D drawing |

## Methods and events

| Method | Description |
|---|---|
| `start({ progress?, message? })` | Opens the modal and starts pouring |
| `setProgress(0-100)` | Real progress (starts the loader if needed) |
| `done(message?)` | Full cup and ready state; returns a promise resolved once closed |
| `fail(message?)` | Spilled-coffee state with a Close button |
| `stop()` | Closes straight away |
| `close()` | Closes after `done()` or `fail()` |
| `update(options)` | Changes options at any time (machine, cup, drink, theme…) |
| `track(promise)` | Shows the loader while the promise runs |
| `fetch(input, init?)` | `fetch()` with download progress |
| `on(event, callback)` | Returns an unsubscribe function |
| `destroy()` | Removes everything from the page |
| `CoffeeLoader3D.wrap(promiseOrFn, options?)` | One-off loader around a promise, cleaned up afterwards |
| `CoffeeLoader3D.watchFetch({ delay?, filter?, ...options })` | One shared loader for every `fetch()` slower than `delay` ms; returns a function that stops watching |
| `CoffeeLoader3D.setDefaults(options?)` | Defaults for every loader created afterwards on the page |
| `CoffeeLoader3D.preload({ machine?, cup?, assetsUrl? })` | Downloads three.js and the models ahead of time |

Read-only: `state` (`'idle' | 'loading' | 'ready' | 'error'`), `progress` (0-100 or `null`), `timeLeft` (seconds or `null`), `isOpen`, `is3D`.

Events: `start`, `progress` (value), `done`, `error` (message), `cancel`, `stop`, `close`, `destroy`.

Also exported: `MACHINES_3D`, `CUPS_3D`, `webglSupported()`.

## Web component (React, Vue, Angular, Svelte, plain HTML)

```js
import { defineCoffeeLoader3DElement } from 'bytestorm-litha-coffee-loading-3d'
defineCoffeeLoader3DElement() // registers <litha-coffee-loading-3d>
```

```html
<litha-coffee-loading-3d open machine="silver" cup="mug" progress="40" messages="litha"></litha-coffee-loading-3d>
```

Attributes: `open`, `ready`, `progress` (remove it for indeterminate), `machine`, `cup`, `drink`, `locale`, `messages`, `color-scheme`, `cancelable`, `sound`, `assets-url`, `render3d="false"`.
Events: `coffee-start`, `coffee-progress`, `coffee-done`, `coffee-error`, `coffee-cancel`, `coffee-stop`, `coffee-close`. The instance is `element.loader`.

React, Vue, Angular and Svelte examples are in the [user guide](docs/GUIDE.md#3-in-your-framework).

## Accessibility

- Native modal `<dialog>`: focus stays inside, then returns to the element that was focused before.
- `role="progressbar"` with value and text, or `aria-busy` while indeterminate; the 3D canvas is hidden from screen readers.
- A polite live region announces the start, 25 / 50 / 75 % and the end, not every percent nor the rotating messages.
- When ready, focus moves to the "Enjoy" button; Escape closes it.
- `prefers-reduced-motion`: fixed camera, frozen steam, no drops.
- 44 px buttons, AA contrast in light and dark, understandable without sound.

## Weight

| Part | Size (gzip) | When it is downloaded |
|---|---|---|
| Package entry + 2D drawing | about 20 KB | with your app |
| 3D scene code | about 4 KB | the first time a loader opens (or on `preload()`) |
| three.js (shared with your app if you already use it) | about 170 KB | the first time a loader opens |
| one machine + one cup | 210-290 KB + 20-270 KB | the first time; then kept in memory for every loader of the page |

The 3D scene renders only while the modal is open and releases its WebGL context when the loader is destroyed.

## Reusing the models on their own

Machines and containers are **separate files**, so you can use them in any 3D tool (three.js, Babylon.js, Blender, game engines):

```
assets/machines/modern.glb   assets/machines/silver.glb   assets/machines/litha.glb
assets/cups/glass.glb  ribbed.glb  mug.glb  cup.glb  latte.glb  paper.glb
```

Units are metres, Y up. Each file carries **anchors** (empty nodes) with glTF extras:

| Anchor | In | Meaning |
|---|---|---|
| `AnchorCup` | machines | where a cup's base goes (top of the grate, under the nozzles) |
| `AnchorSpout0`, `AnchorSpout1` | machines | the two nozzle outlets |
| `AnchorScreen` | machines | centre of the screen; extras `width`, `height` |
| `AnchorLiquid` | cups | bottom centre of the inside; extras `radiusBottom`, `radiusTop`, `height`, `opaque` |

To assemble a machine and a cup: place the cup's root at the machine's `AnchorCup` position. The materials named `Glass` should be rendered see-through.

## The Blender scripts

Everything is generated by script, nothing is modelled by hand; the only outside file is Litha's website font, Poppins (SIL Open Font License, `blender/fonts/`), used to shape the lettering:

![Blender animation: the machine pours coffee into the glass while the screen bar fills](renders/pour.webp)

```bash
npm run model    # blender/build_machines.py + blender/build_cups.py → assets/machines/*.glb, assets/cups/*.glb
blender -b --python blender/render_combo.py -- silver mug 0.6 renders/silver-mug.png 128 100 cappuccino
```

- `common.py`: materials, primitives (including tapered and ribbed containers), anchors, glTF export.
- `render_combo.py`: imports any machine and cup from the exported `.glb` files, adds the drink, streams and a studio, then renders with Cycles, so renders always match the web models.
- `build_scene.py` and `render.py`: the first all-in-one scene, kept for the hero image and the pouring video.

## Development

```bash
npm install
npm run dev      # demo page (serves the models)
npm test         # model checks + loader tests (jsdom)
npm run build
npm run build:demo
```

The demo accepts `?shot=60&machine=silver&cup=mug&drink=latte&state=ready` to open the loader at a fixed state, for screenshots.

## License

MIT for the code, the models and the renders.

<sub>Need something lighter with no 3D at all? The 2D drawing used as this package's fallback is also published on its own: [litha-coffee-loading](https://www.npmjs.com/package/litha-coffee-loading).</sub>
