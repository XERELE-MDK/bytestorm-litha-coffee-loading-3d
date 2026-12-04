# ByteStorm · litha-coffee-loading-3d

*Français · [English](README.md)*

**Faites d'un temps de chargement une pause café.** Une fenêtre de chargement où une machine à café Litha Espresso, **modélisée dans Blender** et affichée en **3D temps réel** (WebGL, three.js), remplit un verre pendant que votre application travaille.
Réalisé par l'équipe ByteStorm pour la Nuit de l'Info 2026, défi Litha Espresso Chartres.

**[▶ Démo en ligne](https://defi-sec2-bytestorm.nuit2026.com/)** · [Mode d'emploi](docs/GUIDE.fr.md) · [Dossier du défi](docs/CHALLENGE.fr.md) · [npm](https://www.npmjs.com/package/bytestorm-litha-coffee-loading-3d)

![Rendu Blender de la machine Litha Espresso anthracite versant un café dans un verre double paroi](renders/hero.webp)

- Fenêtre accessible : `<dialog>` natif, `role="progressbar"`, annonces pour lecteurs d'écran, clavier, `prefers-reduced-motion`
- Chargement **indéterminé** ou **vraie progression de 0 à 100 %**, avec le temps restant (« 62 % · ≈ 4 s ») et le pourcentage sur l'écran de la machine
- Filets de café, couches qui montent dans la tasse (café, crema, lait, mousse), vapeur, dernières gouttes, flaque en cas d'erreur, ombres et reflets
- **3 machines × 6 récipients**, dont une machine verte et crème aux couleurs Litha et un gobelet en carton vert Litha, chacun dans un fichier glTF séparé, réutilisable partout
- API JavaScript et composant web `<litha-coffee-loading-3d>` pour React, Vue, Angular, Svelte ou HTML pur
- Modes clair et sombre, français et anglais, messages drôles ou faits sur Litha Espresso, son optionnel (coupé par défaut)
- Ne bloque jamais : sans WebGL ou si un modèle ne se charge pas, la même machine et la même tasse sont dessinées en 2D, avec la même API

## Installation

```bash
npm install bytestorm-litha-coffee-loading-3d three
```

`three` est une dépendance partagée avec votre application si vous l'utilisez déjà.

## Démarrage rapide

```js
import { CoffeeLoader3D } from 'bytestorm-litha-coffee-loading-3d'

const loader = new CoffeeLoader3D({ machine: 'silver', cup: 'mug', drink: 'cappuccino' })
loader.start()           // indéterminé
loader.setProgress(42)   // vraie progression, 0 à 100 (affiche le temps restant)
await loader.done()      // tasse pleine, puis la fenêtre se ferme
```

Autour d'une promesse, en une ligne :

```js
const data = await CoffeeLoader3D.wrap(fetch('/api/data').then((r) => r.json()), { cup: 'latte' })
```

Un téléchargement avec vraie progression (utilise l'en-tête `Content-Length`) :

```js
const response = await loader.fetch('/gros-fichier.zip')
```

Toutes les requêtes lentes de votre application, en une ligne (seules celles de plus de 400 ms affichent le chargeur) :

```js
const unwatch = CoffeeLoader3D.watchFetch({ delay: 400, messages: 'litha' })
```

S'ouvrir directement en 3D : téléchargez three.js et les modèles pendant que le visiteur lit la page.

```js
CoffeeLoader3D.preload({ machine: 'silver', cup: 'mug' })
```

## Les styles

![Rendus Blender de plusieurs combinaisons de machines et de récipients](renders/combos.webp)

| `machine` | Modèle |
|---|---|
| `'modern'` (défaut) | Machine anthracite, panneau de commande avec écran, bec central, grille inox |
| `'litha'` | Machine verte et crème Litha : carrosserie laquée verte, panneau crème avec écran et manomètre, barres chauffe-tasses chromées, groupe avec porte-filtre (dessinée en 2D verte sans WebGL) |
| `'silver'` | Machine argent brossé, écran tactile noir, molette latérale, haute colonne de bec chromée avec anneau lumineux, grille noire |

| `cup` | Modèle |
|---|---|
| `'glass'` (défaut) | Verre double paroi avec anse |
| `'ribbed'` | Verre strié |
| `'mug'` | Mug droit en porcelaine avec un badge noir « Litha » |
| `'cup'` | Tasse évasée en porcelaine sur soucoupe |
| `'latte'` | Tasse latte conique en porcelaine |
| `'paper'` | Gobelet à emporter en carton vert, bord roulé blanc et « Litha » en blanc, dans la police de Litha (Poppins) (dessiné en mug sans WebGL) |

Un style par page :

```js
CoffeeLoader3D.setDefaults({ machine: 'silver', cup: 'mug' })   // page d'accueil
CoffeeLoader3D.setDefaults({ machine: 'modern', cup: 'cup' })   // page de paiement
```

## Options

| Option | Type | Défaut | Description |
|---|---|---|---|
| `machine` | `'modern' \| 'silver' \| 'litha'` | `'modern'` | Modèle de machine ; `'litha'` pour les couleurs Litha Espresso |
| `cup` | `'glass' \| 'ribbed' \| 'mug' \| 'cup' \| 'latte' \| 'paper'` | `'glass'` | Modèle de récipient |
| `drink` | `'espresso' \| 'lungo' \| 'cappuccino' \| 'latte'` | `'espresso'` | Couches et couleurs de la boisson |
| `locale` | `'fr' \| 'en'` | selon `<html lang>` | Langue des textes intégrés |
| `messages` | `string[] \| 'litha' \| false` | messages drôles | Affichés à tour de rôle pendant le chargement ; `'litha'` pour des faits publiés par Litha Espresso (torréfaction maison, torréfacteur à granulés de bois, café transporté à la voile…) ; `false` pour aucun |
| `messageInterval` | nombre (ms) | `2600` | Temps entre deux messages |
| `timeLeft` | booléen | `true` | Avec une vraie progression, affiche une estimation du temps restant |
| `labels` | objet | — | Remplace n'importe quel texte (`title`, `ready`, `readyHint`, `failed`, `drink`, `close`, `cancel`, `progress`, `percent`, `timeLeft`, `started`, `milestone`, `drinks`) |
| `title` | chaîne | — | Remplace le titre par défaut |
| `colorScheme` | `'auto' \| 'light' \| 'dark'` | `'auto'` | `'auto'` suit le réglage du système ; les autres l'imposent |
| `theme` | objet | couleurs Litha | Couleurs de la fenêtre : `accent`, `accentLight`, `onAccent`, `background`, `text`, `muted`, `focus`, `font`… |
| `sound` | booléen | `false` | Son d'écoulement synthétisé et petite sonnerie quand c'est prêt |
| `autoClose` | booléen | `true` | Se ferme tout seul après `done()` |
| `closeDelay` | nombre (ms) | `1600` | Durée d'affichage de la tasse pleine |
| `cancelable` | booléen | `false` | Bouton Annuler, et Échap annule |
| `reducedMotion` | `'auto' \| true` | `'auto'` | `'auto'` suit le réglage du système ; `true` réduit toujours les animations |
| `container` | HTMLElement | `document.body` | Où le composant est ajouté |
| `assetsUrl` | chaîne | le dossier `assets/` du paquet | Dossier qui contient `machines/<machine>.glb` et `cups/<cup>.glb` ; à régler si votre bundler ou votre CDN les sert ailleurs |
| `render3d` | booléen | `true` | `false` garde le dessin 2D |

## Méthodes et événements

| Méthode | Description |
|---|---|
| `start({ progress?, message? })` | Ouvre la fenêtre et commence à verser |
| `setProgress(0-100)` | Vraie progression (démarre le chargement si besoin) |
| `done(message?)` | Tasse pleine et état « prêt » ; renvoie une promesse résolue à la fermeture |
| `fail(message?)` | État « café renversé » avec un bouton Fermer |
| `stop()` | Ferme immédiatement |
| `close()` | Ferme après `done()` ou `fail()` |
| `update(options)` | Change les options à tout moment (machine, tasse, boisson, thème…) |
| `track(promise)` | Affiche le chargement pendant la promesse |
| `fetch(input, init?)` | `fetch()` avec progression du téléchargement |
| `on(event, callback)` | Renvoie une fonction de désabonnement |
| `destroy()` | Retire tout de la page |
| `CoffeeLoader3D.wrap(promiseOrFn, options?)` | Chargement ponctuel autour d'une promesse, nettoyé ensuite |
| `CoffeeLoader3D.watchFetch({ delay?, filter?, ...options })` | Un chargeur partagé pour chaque `fetch()` plus long que `delay` ms ; renvoie une fonction qui arrête la surveillance |
| `CoffeeLoader3D.setDefaults(options?)` | Valeurs par défaut pour tous les chargeurs créés ensuite sur la page |
| `CoffeeLoader3D.preload({ machine?, cup?, assetsUrl? })` | Télécharge three.js et les modèles à l'avance |

En lecture seule : `state` (`'idle' | 'loading' | 'ready' | 'error'`), `progress` (0-100 ou `null`), `timeLeft` (secondes ou `null`), `isOpen`, `is3D`.

Événements : `start`, `progress` (valeur), `done`, `error` (message), `cancel`, `stop`, `close`, `destroy`.

Aussi exportés : `MACHINES_3D`, `CUPS_3D`, `webglSupported()`.

## Composant web (React, Vue, Angular, Svelte, HTML pur)

```js
import { defineCoffeeLoader3DElement } from 'bytestorm-litha-coffee-loading-3d'
defineCoffeeLoader3DElement() // enregistre <litha-coffee-loading-3d>
```

```html
<litha-coffee-loading-3d open machine="silver" cup="mug" progress="40" messages="litha"></litha-coffee-loading-3d>
```

Attributs : `open`, `ready`, `progress` (à retirer pour l'indéterminé), `machine`, `cup`, `drink`, `locale`, `messages`, `color-scheme`, `cancelable`, `sound`, `assets-url`, `render3d="false"`.
Événements : `coffee-start`, `coffee-progress`, `coffee-done`, `coffee-error`, `coffee-cancel`, `coffee-stop`, `coffee-close`. L'instance est `element.loader`.

Les exemples React, Vue, Angular et Svelte sont dans le [mode d'emploi](docs/GUIDE.fr.md#3-dans-votre-framework).

## Accessibilité

- Fenêtre modale native `<dialog>` : le focus reste à l'intérieur, puis revient sur l'élément d'origine.
- `role="progressbar"` avec valeur et texte, ou `aria-busy` en mode indéterminé ; la scène 3D est cachée aux lecteurs d'écran.
- Une zone d'annonce polie signale le début, 25 / 50 / 75 % et la fin, pas chaque pourcentage ni les messages qui défilent.
- Quand c'est prêt, le focus va sur le bouton « Déguster » ; Échap ferme.
- `prefers-reduced-motion` : caméra fixe, vapeur figée, pas de gouttes.
- Boutons de 44 px, contrastes AA en clair comme en sombre, compréhensible sans le son.

## Poids

| Partie | Taille (gzip) | Quand elle est téléchargée |
|---|---|---|
| Point d'entrée + dessin 2D | environ 20 Ko | avec votre application |
| Code de la scène 3D | environ 4 Ko | à la première ouverture (ou avec `preload()`) |
| three.js (partagé avec votre application si vous l'utilisez déjà) | environ 170 Ko | à la première ouverture |
| une machine + une tasse | 210-290 Ko + 20-270 Ko | la première fois ; ensuite gardées en mémoire pour tous les chargeurs de la page |

La scène 3D ne calcule d'images que lorsque la fenêtre est ouverte, et libère son contexte WebGL quand le chargeur est détruit.

## Réutiliser les modèles seuls

Machines et récipients sont des **fichiers séparés** : utilisez-les dans n'importe quel outil 3D (three.js, Babylon.js, Blender, moteurs de jeu) :

```
assets/machines/modern.glb   assets/machines/silver.glb   assets/machines/litha.glb
assets/cups/glass.glb  ribbed.glb  mug.glb  cup.glb  latte.glb  paper.glb
```

Unités en mètres, axe Y vers le haut. Chaque fichier porte des **repères** (nœuds vides) avec des « extras » glTF :

| Repère | Dans | Signification |
|---|---|---|
| `AnchorCup` | machines | où poser la base d'une tasse (sur la grille, sous les becs) |
| `AnchorSpout0`, `AnchorSpout1` | machines | les deux sorties de bec |
| `AnchorScreen` | machines | centre de l'écran ; extras `width`, `height` |
| `AnchorLiquid` | tasses | centre du fond intérieur ; extras `radiusBottom`, `radiusTop`, `height`, `opaque` |

Pour assembler une machine et une tasse : placez la racine de la tasse à la position de `AnchorCup` de la machine. Les matériaux nommés `Glass` doivent être rendus transparents.

## Les scripts Blender

Tout est généré par script, rien n'est modélisé à la main ; le seul fichier extérieur est la police du site de Litha, Poppins (licence SIL Open Font, `blender/fonts/`), qui donne leur forme aux lettres :

![Animation Blender : la machine verse le café dans le verre pendant que la barre de l'écran se remplit](renders/pour.webp)

```bash
npm run model    # blender/build_machines.py + blender/build_cups.py → assets/machines/*.glb, assets/cups/*.glb
blender -b --python blender/render_combo.py -- silver mug 0.6 renders/silver-mug.png 128 100 cappuccino
```

- `common.py` : matériaux, formes de base (dont les récipients coniques et striés), repères, export glTF.
- `render_combo.py` : importe n'importe quelle machine et n'importe quelle tasse depuis les `.glb` exportés, ajoute la boisson, les filets et un studio, puis rend avec Cycles : les rendus correspondent toujours aux modèles web.
- `build_scene.py` et `render.py` : la première scène tout-en-un, conservée pour l'image principale et la vidéo du versement.

## Développement

```bash
npm install
npm run dev      # page de démo (sert les modèles)
npm test         # vérifications des modèles + tests du chargeur (jsdom)
npm run build
npm run build:demo
```

La démo accepte `?shot=60&machine=silver&cup=mug&drink=latte&state=ready` pour ouvrir le chargeur dans un état fixe, pour les captures.

## Licence

MIT pour le code, les modèles et les rendus.

<sub>Besoin de plus léger, sans 3D du tout ? Le dessin 2D qui sert de repli à ce paquet est aussi publié seul : [litha-coffee-loading](https://www.npmjs.com/package/litha-coffee-loading).</sub>
