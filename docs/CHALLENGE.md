# "Litha Coffee Loading" challenge — submission file

*English · [Français](CHALLENGE.fr.md)*

**Team ByteStorm** · Nuit de l'Info 2026 · Challenge set by Litha Espresso Chartres

| | Link |
|---|---|
| Live demo (with a jury section) | https://defi-sec2-bytestorm.nuit2026.com/ |
| npm package | https://www.npmjs.com/package/bytestorm-litha-coffee-loading-3d |
| Source | https://github.com/XERELE-MDK/bytestorm-litha-coffee-loading-3d |
| User guide and choosing guide | [GUIDE.md](GUIDE.md) |

## What the challenge asks

Turn a loading time into a coffee break: a loading indicator in a modal, where a Litha Espresso coffee machine gradually fills a glass, shipped as a **reusable JavaScript component on npm**, with documentation and an online demo.

## Mandatory requirements

| Requirement | Our answer | How to check |
|---|---|---|
| Modal with a coffee machine in Litha Espresso colours | Native `<dialog>`; machines **modelled in Blender** and drawn in real-time 3D, including `machine: 'litha'`: a green lacquered body and a cream panel in Litha's colours (`#165c2e`, `#fef6ec`), with a pressure gauge and a portafilter, and `cup: 'paper'`: a green Litha paper cup with "Litha" in white in Litha's font (Poppins); Litha green on the screens, LEDs and progress, Litha cream for the window, a "Litha" badge on the porcelain cups | Demo, jury section, first row |
| Coffee pouring animation and a glass filling up | Two coffee streams stopping at the surface, layers rising in the cup and following its shape (coffee, crema, milk, foam), steam, last drops | Demo, "See the coffee pour" |
| Start and stop the loader from JavaScript | `start()`, `stop()`, `done()`, `fail()`, `close()`, plus `track(promise)`, `fetch()`, `CoffeeLoader3D.wrap()` and `CoffeeLoader3D.watchFetch()` | Demo, "`start()` then `stop()`"; README, *Methods* |
| Indeterminate loading **and** real 0-100 % progress | Without `setProgress()` the cup rises slowly and never looks finished too early; with it, it follows the real value, shows the time left and the percentage on the machine's screen | Demo, "Indeterminate" and "0 → 100 %" |
| Standalone, framework-free JavaScript component | Plain JavaScript class, styles isolated in a Shadow DOM, plus a standard `<litha-coffee-loading-3d>` web component; only `three` as a (shared) peer dependency | README |
| Installable npm package, published | `npm install bytestorm-litha-coffee-loading-3d three`; ES module, TypeScript types, models included | `npm view bytestorm-litha-coffee-loading-3d` |
| Documentation: install, use, customise | README in English and French, user guide and choosing guide | Links above |
| Online demo page | Demo page with every option, sample code, light and dark modes, and a jury section that proves each requirement in one click | "Live demo" link |
| Responsive and accessible UI, `prefers-reduced-motion` | Modal down to 320 px wide; see Accessibility; reduced motion: fixed camera, frozen steam, no drops | Demo, "Reduced motion"; shrink the window |

## "Going further" ideas

| Idea from the brief | Done |
|---|---|
| Several drinks | ✅ espresso, lungo, cappuccino, latte, each with its own layers |
| Custom colours and messages | ✅ `theme`, `colorScheme` (light / dark), `labels`, `messages`, `title`; 3 machines × 6 containers, one look per page (`setDefaults`) |
| Visual effects: steam, foam, beans | ✅ steam while and after pouring, crema, milk foam, drops, a spill on error, shadows and reflections |
| Funny messages | ✅ ten rotating messages in French and English ("Grinding the bytes…"), or `messages: 'litha'`: facts published by Litha Espresso (in-house roasting, wood-pellet roaster, coffee shipped by sail), in our own words |
| Optional sound, off by default | ✅ `sound: true`; synthesised (no audio file) |
| React, Vue.js, Angular integration… | ✅ `<litha-coffee-loading-3d>` web component; React, Vue, Angular and Svelte examples in the user guide |
| Automated tests | ✅ 20 tests (models, layers, loader, fallback, web component), run before every publish |
| Smaller weight, lower resource use | ✅ three.js and the models are loaded only when a loader first opens, then kept in memory; rendering only while the modal is open; WebGL context freed on `destroy()` |

Beyond the brief:
- **Models made in Blender by script** (no downloaded model; the lettering uses Litha's website font, Poppins, under the SIL Open Font License), shipped as separate glTF files with anchors so anyone can reuse them.
- **Time left** estimated from the real speed ("62 % · ≈ 4 s").
- **`watchFetch()`**: one line shows the loader for every slow request of an app, never for fast ones.
- **`preload()`**: the first loader opens straight in 3D.
- **Never blocks**: without WebGL, or if a model can't load, the same machine and cup are drawn in 2D with the same API.

## Accessibility

- Native modal: focus stays inside, then returns to where it was. Escape closes when allowed.
- `role="progressbar"` with value and text; screen readers hear the start, 25 / 50 / 75 % and the end, not every percent nor the rotating messages. The 3D canvas is hidden from them.
- When the coffee is ready, focus moves to "Enjoy".
- `prefers-reduced-motion` respected; `reducedMotion: true` forces it.
- Text contrast AA or better in light and dark. 44 px buttons.
- Nothing relies on sound.

## Eco-design

- Nothing 3D is downloaded until a loader opens (or `preload()` is called); models are kept in memory and shared by every loader of the page.
- The scene renders only while the modal is open, and stops at once when it closes.
- Machines 210-290 KB, cups 20-270 KB: only the chosen pair is loaded.
- A lighter 2D drawing takes over when 3D is not possible.

## How relevant is our work to the brief

**Strengths.** Every mandatory feature and every "going further" idea is covered, and the core of the challenge, a reusable published component, is done in depth: full API, web component, types, tests, checked accessibility, a live demo built for the jury.

**Points of attention, openly:**
1. **"In Litha Espresso colours".** The `litha` machine wears Litha's green and cream, taken from its website; the default machine stays anthracite (`modern`), as many sites prefer a neutral look, so pass `machine: 'litha'` for the brand colours. The jury section of the demo uses it.
2. **The logo.** We did not copy Litha's registered logo: the word "Litha" is written in their website's font (Poppins), on the paper cup, the porcelain cups and the machines.
3. **"Exact" machine.** We had no official Litha machine model: ours are original designs inspired by photos of professional machines, copying no brand.
4. **Weight.** 3D costs more than a drawing (three.js and the models, loaded only when needed); for a very light site, the 2D-only package exists.

## Try it in 2 minutes

```bash
npm install bytestorm-litha-coffee-loading-3d three
```

```js
import { CoffeeLoader3D } from 'bytestorm-litha-coffee-loading-3d'
const loader = new CoffeeLoader3D({ machine: 'silver', cup: 'mug', drink: 'cappuccino', messages: 'litha' })
loader.start({ progress: 0 })
let p = 0
const timer = setInterval(() => {
  loader.setProgress((p += 5))
  if (p >= 100) clearInterval(timer), loader.done()
}, 200)
```

<sub>The 2D drawing used as a fallback is also published on its own: [litha-coffee-loading](https://www.npmjs.com/package/litha-coffee-loading).</sub>
