# ByteStorm · litha-coffee-loading-3d

*Français · [English](README.md)*

La version **3D** temps réel de [litha-coffee-loading](https://github.com/XERELE-MDK/litha-coffee-loading) :
une machine Litha Espresso moderne, **modélisée dans Blender**, verse deux filets dans un verre double paroi en **WebGL** (three.js).
Réalisé pour la Nuit de l'Info 2026, défi Litha Espresso Chartres.

![Rendu Blender de la machine Litha Espresso anthracite versant un café dans un verre double paroi](renders/hero.webp)

- Même API, même fenêtre accessible, mêmes textes et mêmes événements que le paquet 2D (il en hérite)
- Scène temps réel : la boisson monte couche par couche dans le verre, filets qui coulent, vapeur pendant le versement et à la fin, dernières gouttes, flaque en cas d'erreur, pourcentage en direct sur l'écran de la machine, ombres et reflets
- **Progressif** : la fenêtre s'ouvre instantanément avec la machine 2D en SVG ; three.js et le modèle 3D se chargent en arrière-plan la première fois, puis la scène 3D prend le relais
- **Repli automatique en 2D** sans WebGL, si le modèle ne se charge pas, ou avec `render3d: false`
- Animations réduites respectées : pas de mouvement de caméra, vapeur figée, pas de gouttes
- Le modèle est une création originale générée par un script Blender de ce dépôt : aucun fichier téléchargé

## Installation

```bash
npm install bytestorm-litha-coffee-loading-3d three
```

`three` est partagé avec le bundle de votre application ; [litha-coffee-loading](https://www.npmjs.com/package/litha-coffee-loading) (2D) est installé avec.

## Utilisation

```js
import { CoffeeLoader3D } from 'bytestorm-litha-coffee-loading-3d'

const loader = new CoffeeLoader3D({ drink: 'cappuccino' })
loader.start()           // indéterminé
loader.setProgress(42)   // vraie progression, 0 à 100
await loader.done()      // verre plein, puis la fenêtre se ferme

const data = await CoffeeLoader3D.wrap(fetch('/api').then((r) => r.json()))
```

Toutes les options, méthodes et événements du [chargeur 2D](https://github.com/XERELE-MDK/litha-coffee-loading/blob/main/README.fr.md#options) fonctionnent de la même façon. Options en plus :

| Option | Défaut | Description |
|---|---|---|
| `modelUrl` | le `litha-machine.glb` fourni | D'où charger le modèle glTF (par exemple une URL produite par votre bundler : `new URL('bytestorm-litha-coffee-loading-3d/litha-machine.glb', import.meta.url)`) |
| `render3d` | `true` | `false` garde la machine 2D |

`loader.is3D` indique si la scène 3D est affichée. `webglSupported()` est aussi exporté.

## Poids

| Partie | Taille | Quand elle est téléchargée |
|---|---|---|
| Point d'entrée du paquet | 1,2 Ko gzip | avec votre application |
| Code de la scène 3D | 3,5 Ko gzip | à la première ouverture d'un chargeur |
| three.js (partagé avec votre application si vous l'utilisez déjà) | environ 170 Ko gzip | à la première ouverture d'un chargeur |
| `litha-machine.glb` | 278 Ko | à la première ouverture d'un chargeur |

Pour un chargeur léger, utilisez le paquet 2D (environ 12 Ko gzip, sans dépendance).

## Le modèle Blender

Tout est généré par script, rien n'est modélisé à la main ni téléchargé :

```bash
npm run model    # blender -b --python blender/build_scene.py → assets/litha-machine.glb + blender/litha-machine.blend
npm run render   # Cycles sur la carte graphique (OptiX/CUDA, repli processeur) → renders/hero.png
blender -b blender/litha-machine.blend --python blender/render.py -- pour renders/frames 64 100   # animation du versement
```

- `build_scene.py` construit la machine (corps, panneau de commande, écran, boutons, bec, grille d'égouttage), le verre double paroi et des repères (`AnchorLiquid`, `AnchorSpout0/1`, `AnchorScreen`) dont la scène web lit les positions et tailles dans les « extras » du glTF.
- La boisson, les filets, la vapeur, les gouttes et la flaque ne sont pas dans le modèle : la scène web les dessine pour pouvoir les animer.
- L'éclairage studio utilise l'HDRI fourni avec Blender. Le rendu utilise un shader « verre de studio » (transparent, avec reflets Fresnel sur les faces avant) pour le verre double paroi fin.

## Développement

```bash
npm install
npm run dev      # page de démo
npm test         # vérifications du modèle + tests du chargeur (jsdom, chemin de repli 2D)
npm run build
npm run build:demo
```

La démo accepte `?shot=60&drink=latte&state=ready` pour ouvrir le chargeur dans un état fixe, pour les captures.

## Licence

MIT pour le code, le modèle et les rendus.
