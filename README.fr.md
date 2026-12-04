# ByteStorm · litha-coffee-loading-3d

*Français · [English](README.md)*

La version **3D** temps réel de [litha-coffee-loading](https://github.com/XERELE-MDK/litha-coffee-loading) :
des machines et des tasses Litha Espresso **modélisées dans Blender**, assemblées et animées en **WebGL** (three.js).
Réalisé pour la Nuit de l'Info 2026, défi Litha Espresso Chartres.

![Rendu Blender de la machine Litha Espresso anthracite versant un café dans un verre double paroi](renders/hero.webp)

- Même API, même fenêtre accessible, mêmes textes et événements que le paquet 2D (il en hérite)
- **2 machines × 5 récipients**, chacun dans un fichier glTF séparé, réutilisable partout
- Scène temps réel : la boisson monte en couches qui épousent la forme du récipient (droit ou conique), filets qui coulent, vapeur, dernières gouttes, flaque en cas d'erreur, pourcentage en direct sur l'écran de la machine, ombres et reflets
- **Progressif** : la fenêtre s'ouvre instantanément avec la machine 2D ; three.js et les deux modèles se chargent en arrière-plan la première fois, puis la scène 3D prend le relais
- **Repli automatique en 2D** (même machine, même tasse) sans WebGL, si un modèle ne se charge pas, ou avec `render3d: false`
- Animations réduites respectées : pas de mouvement de caméra, vapeur figée, pas de gouttes
- Les modèles sont des créations originales générées par des scripts Blender de ce dépôt : aucun fichier téléchargé

**[Démo 3D en ligne](https://xerele-mdk.github.io/bytestorm-litha-coffee-loading-3d/)** · Pour aller plus loin : [mode d'emploi et guide des choix](https://github.com/XERELE-MDK/litha-coffee-loading/blob/main/docs/GUIDE.fr.md) · [dossier du défi](https://github.com/XERELE-MDK/litha-coffee-loading/blob/main/docs/CHALLENGE.fr.md)

## Installation

```bash
npm install bytestorm-litha-coffee-loading-3d three
```

`three` est partagé avec votre application ; [litha-coffee-loading](https://www.npmjs.com/package/litha-coffee-loading) (2D) est installé avec.

## Utilisation

```js
import { CoffeeLoader3D } from 'bytestorm-litha-coffee-loading-3d'

const loader = new CoffeeLoader3D({ machine: 'silver', cup: 'mug', drink: 'cappuccino' })
loader.start()           // indéterminé
loader.setProgress(42)   // vraie progression, 0 à 100
await loader.done()      // tasse pleine, puis la fenêtre se ferme

const data = await CoffeeLoader3D.wrap(fetch('/api').then((r) => r.json()), { cup: 'latte' })
```

Toutes les options, méthodes et événements du [chargeur 2D](https://github.com/XERELE-MDK/litha-coffee-loading/blob/main/README.fr.md#options) fonctionnent de la même façon, y compris `CoffeeLoader.setDefaults()` pour un style par page.

## Les styles en 3D

![Rendus Blender de plusieurs combinaisons de machines et de récipients](renders/combos.webp)

| `machine` | Modèle 3D |
|---|---|
| `'modern'` (défaut) | Machine anthracite, panneau de commande avec écran, bec central, grille inox |
| `'silver'` | Machine argent brossé, écran tactile noir, molette latérale, haute colonne de bec chromée avec anneau lumineux, grille noire |
| `'classic'` | 2D uniquement : le chargeur 3D affiche alors la machine classique en 2D |

| `cup` | Modèle 3D |
|---|---|
| `'glass'` (défaut) | Verre double paroi avec anse |
| `'ribbed'` | Verre strié |
| `'mug'` | Mug droit en porcelaine avec un badge noir « Litha » |
| `'cup'` | Tasse évasée en porcelaine sur soucoupe |
| `'latte'` | Tasse latte conique en porcelaine |

Options en plus :

| Option | Défaut | Description |
|---|---|---|
| `assetsUrl` | le dossier `assets/` du paquet | Dossier qui contient `machines/<machine>.glb` et `cups/<cup>.glb`. À régler si votre bundler ou votre CDN les sert ailleurs |
| `render3d` | `true` | `false` garde la machine 2D |

`loader.is3D` indique si la scène 3D est affichée. `webglSupported()`, `MACHINES_3D` et `CUPS_3D` sont aussi exportés.

## Réutiliser les modèles seuls

Machines et récipients sont des **fichiers séparés** : utilisez-les dans n'importe quel outil 3D (three.js, Babylon.js, Blender, moteurs de jeu) :

```
assets/machines/modern.glb   assets/machines/silver.glb
assets/cups/glass.glb  ribbed.glb  mug.glb  cup.glb  latte.glb
```

Unités en mètres, axe Y vers le haut. Chaque fichier porte des **repères** (nœuds vides) avec des « extras » glTF :

| Repère | Dans | Signification |
|---|---|---|
| `AnchorCup` | machines | où poser la base d'une tasse (sur la grille, sous les becs) |
| `AnchorSpout0`, `AnchorSpout1` | machines | les deux sorties de bec |
| `AnchorScreen` | machines | centre de l'écran ; extras `width`, `height` |
| `AnchorLiquid` | tasses | centre du fond intérieur ; extras `radiusBottom`, `radiusTop`, `height`, `opaque` |

Pour assembler une machine et une tasse : placez la racine de la tasse à la position de `AnchorCup` de la machine. Les matériaux nommés `Glass` doivent être rendus transparents.

## Poids

| Partie | Taille | Quand elle est téléchargée |
|---|---|---|
| Point d'entrée du paquet | 1,4 Ko gzip | avec votre application |
| Code de la scène 3D | environ 4 Ko gzip | à la première ouverture d'un chargeur |
| three.js (partagé avec votre application si vous l'utilisez déjà) | environ 170 Ko gzip | à la première ouverture d'un chargeur |
| une machine + une tasse | 220-230 Ko + 20-135 Ko | à la première ouverture d'un chargeur |

Pour un chargeur léger, utilisez le paquet 2D (environ 17 Ko gzip, sans dépendance).

## Les scripts Blender

![Animation Blender : la machine verse le café dans le verre pendant que la barre de l'écran se remplit](renders/pour.webp)

Tout est généré par script, rien n'est modélisé à la main ni téléchargé :

```bash
npm run model    # blender/build_machines.py + blender/build_cups.py → assets/machines/*.glb, assets/cups/*.glb
blender -b --python blender/render_combo.py -- silver mug 0.6 renders/silver-mug.png 128 100 cappuccino
```

- `common.py` : matériaux, formes de base (dont les récipients coniques et striés), repères, export glTF.
- `render_combo.py` : importe n'importe quelle machine et n'importe quelle tasse depuis les `.glb` exportés, ajoute la boisson, les filets et un studio sombre, puis rend avec Cycles (carte graphique, repli sur le processeur) : les rendus correspondent toujours aux modèles web.
- `build_scene.py` et `render.py` : la première scène tout-en-un, conservée pour l'image principale et la vidéo du versement.

## Développement

```bash
npm install
npm run dev      # page de démo (sert les modèles)
npm test         # vérifications des modèles + tests du chargeur (jsdom, chemin de repli 2D)
npm run build
npm run build:demo
```

La démo accepte `?shot=60&machine=silver&cup=mug&drink=latte&state=ready` pour ouvrir le chargeur dans un état fixe, pour les captures.

## Licence

MIT pour le code, les modèles et les rendus.
