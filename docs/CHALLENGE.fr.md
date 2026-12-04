# Défi « Litha Coffee Loading » — dossier de rendu

*Français · [English](CHALLENGE.md)*

**Équipe ByteStorm** · Nuit de l'Info 2026 · Défi proposé par Litha Espresso Chartres

| | Lien |
|---|---|
| Démo en ligne (avec une section jury) | https://defi-sec2-bytestorm.nuit2026.com/ |
| Paquet npm | https://www.npmjs.com/package/bytestorm-litha-coffee-loading-3d |
| Code source | https://github.com/XERELE-MDK/bytestorm-litha-coffee-loading-3d |
| Mode d'emploi et guide des choix | [GUIDE.fr.md](GUIDE.fr.md) |

## Ce que demande le défi

Transformer un temps de chargement en pause café : un indicateur de chargement dans une fenêtre modale, où une machine à café Litha Espresso remplit progressivement un verre, livré comme **composant JavaScript réutilisable publié sur npm**, avec une documentation et une démo en ligne.

## Exigences obligatoires

| Exigence | Notre réponse | Comment vérifier |
|---|---|---|
| Fenêtre modale avec une machine à café aux couleurs Litha Espresso | `<dialog>` natif ; machines **modélisées dans Blender** et affichées en 3D temps réel, dont `machine: 'litha'` : carrosserie laquée verte et panneau crème aux couleurs de Litha (`#165c2e`, `#fef6ec`), avec manomètre et porte-filtre, et `cup: 'paper'` : un gobelet en carton vert Litha avec « Litha » en blanc dans la police de Litha (Poppins) ; vert Litha sur les écrans, les LED et la progression, crème Litha pour la fenêtre, badge « Litha » sur les tasses en porcelaine | Démo, section jury, première ligne |
| Animation d'écoulement du café et verre qui se remplit | Deux filets de café qui s'arrêtent à la surface, couches qui montent en épousant la forme de la tasse (café, crema, lait, mousse), vapeur, dernières gouttes | Démo, « Voir le café couler » |
| Démarrer et arrêter le chargeur en JavaScript | `start()`, `stop()`, `done()`, `fail()`, `close()`, plus `track(promise)`, `fetch()`, `CoffeeLoader3D.wrap()` et `CoffeeLoader3D.watchFetch()` | Démo, « `start()` puis `stop()` » ; README, *Méthodes* |
| Chargement indéterminé **et** vraie progression de 0 à 100 % | Sans `setProgress()`, la tasse monte lentement sans jamais paraître finie trop tôt ; avec, elle suit la vraie valeur, affiche le temps restant et le pourcentage sur l'écran de la machine | Démo, « Indéterminé » et « 0 → 100 % » |
| Composant JavaScript autonome, sans framework | Classe JavaScript, styles isolés dans un Shadow DOM, plus un composant web standard `<litha-coffee-loading-3d>` ; seule dépendance : `three` (partagée) | README |
| Paquet npm installable et publié | `npm install bytestorm-litha-coffee-loading-3d three` ; module ES, types TypeScript, modèles inclus | `npm view bytestorm-litha-coffee-loading-3d` |
| Documentation : installer, utiliser, personnaliser | README en français et en anglais, mode d'emploi et guide des choix | Liens ci-dessus |
| Page web de démonstration en ligne | Démo avec toutes les options, du code d'exemple, les modes clair et sombre, et une section jury qui prouve chaque exigence en un clic | Lien « Démo en ligne » |
| Interface responsive et accessible, `prefers-reduced-motion` | Fenêtre jusqu'à 320 px de large ; voir Accessibilité ; animations réduites : caméra fixe, vapeur figée, pas de gouttes | Démo, « Animations réduites » ; réduisez la fenêtre |

## Pistes « pour aller plus loin »

| Piste de l'énoncé | Fait |
|---|---|
| Plusieurs boissons | ✅ espresso, café long, cappuccino, latte, chacun avec ses couches |
| Couleurs et messages personnalisables | ✅ `theme`, `colorScheme` (clair / sombre), `labels`, `messages`, `title` ; 3 machines × 6 récipients, un style par page (`setDefaults`) |
| Effets visuels : vapeur, mousse, grains | ✅ vapeur pendant et après l'écoulement, crema, mousse de lait, gouttes, flaque en cas d'erreur, ombres et reflets |
| Messages humoristiques | ✅ dix messages FR et EN qui défilent (« Mouture des octets… »), ou `messages: 'litha'` : des faits publiés par Litha Espresso (torréfaction maison, torréfacteur à granulés de bois, café transporté à la voile), reformulés par nous |
| Son optionnel, coupé par défaut | ✅ `sound: true` ; synthétisé (aucun fichier audio) |
| Intégration React, Vue.js, Angular… | ✅ composant web `<litha-coffee-loading-3d>` ; exemples React, Vue, Angular et Svelte dans le mode d'emploi |
| Tests automatisés | ✅ 20 tests (modèles, couches, chargeur, repli, composant web), lancés avant chaque publication |
| Optimiser le poids et la consommation | ✅ three.js et les modèles ne sont chargés qu'à la première ouverture, puis gardés en mémoire ; images calculées seulement fenêtre ouverte ; contexte WebGL libéré par `destroy()` |

Au-delà de l'énoncé :
- **Modèles créés dans Blender par script** (aucun modèle téléchargé ; les lettres utilisent la police du site de Litha, Poppins, sous licence SIL Open Font), livrés en fichiers glTF séparés avec des repères, réutilisables par tous.
- **Temps restant** estimé d'après la vitesse réelle (« 62 % · ≈ 4 s »).
- **`watchFetch()`** : une ligne affiche le chargeur pour chaque requête lente d'une application, jamais pour les rapides.
- **`preload()`** : le premier chargeur s'ouvre directement en 3D.
- **Ne bloque jamais** : sans WebGL, ou si un modèle ne se charge pas, la même machine et la même tasse sont dessinées en 2D, avec la même API.

## Accessibilité

- Fenêtre modale native : le focus reste à l'intérieur, puis revient où il était. Échap ferme quand c'est permis.
- `role="progressbar"` avec valeur et texte ; les lecteurs d'écran entendent le début, 25 / 50 / 75 % et la fin, pas chaque pourcentage ni les messages qui défilent. La scène 3D leur est cachée.
- Quand le café est prêt, le focus va sur « Déguster ».
- `prefers-reduced-motion` respecté ; `reducedMotion: true` l'impose.
- Contrastes AA ou mieux, en clair comme en sombre. Boutons de 44 px.
- Rien ne dépend du son.

## Écoconception

- Rien de 3D n'est téléchargé avant l'ouverture d'un chargeur (ou l'appel à `preload()`) ; les modèles sont gardés en mémoire et partagés par tous les chargeurs de la page.
- La scène ne calcule d'images que fenêtre ouverte, et s'arrête dès la fermeture.
- Machines de 210 à 290 Ko, tasses de 20 à 270 Ko : seule la paire choisie est chargée.
- Un dessin 2D plus léger prend le relais quand la 3D n'est pas possible.

## Pertinence de notre travail par rapport à l'énoncé

**Points forts.** Toutes les exigences obligatoires et toutes les pistes « pour aller plus loin » sont couvertes, et le cœur du défi, un composant réutilisable publié, est traité en profondeur : API complète, composant web, types, tests, accessibilité vérifiée, démo en ligne pensée pour le jury.

**Points d'attention, en toute transparence :**
1. **« Aux couleurs de Litha Espresso ».** La machine `litha` porte le vert et la crème de Litha, repris de son site ; la machine par défaut reste anthracite (`modern`), car beaucoup de sites préfèrent un style neutre : passez `machine: 'litha'` pour les couleurs de la marque. La section jury de la démo l'utilise.
2. **Le logo.** Nous n'avons pas copié le logo déposé de Litha : le mot « Litha » est écrit dans la police de leur site (Poppins), sur le gobelet en carton, les tasses et les machines.
3. **Machine « exacte ».** Nous n'avions pas de modèle officiel de machine Litha : les nôtres sont des créations originales inspirées de photos de machines professionnelles, sans copier de marque.
4. **Poids.** La 3D coûte plus qu'un dessin (three.js et les modèles, chargés seulement au besoin) ; pour un site très léger, le paquet 2D seul existe.

## L'essayer en 2 minutes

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

<sub>Le dessin 2D qui sert de repli est aussi publié seul : [litha-coffee-loading](https://www.npmjs.com/package/litha-coffee-loading).</sub>
