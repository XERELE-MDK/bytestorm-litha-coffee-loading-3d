# Mode d'emploi et guide des choix

*Français · [English](GUIDE.md)*

Ce guide accompagne le [README](../README.fr.md) (référence complète des options) : il explique **comment** utiliser le chargeur 3D dans un vrai projet et **quoi choisir** selon votre situation.

## 1. Installer

```bash
npm install bytestorm-litha-coffee-loading-3d three
```

Les modèles sont livrés dans le paquet (`assets/machines/*.glb`, `assets/cups/*.glb`) et sont trouvés tout seuls avec Vite, webpack 5, Parcel ou esbuild. Si votre configuration les sert ailleurs (CDN, dossier `public/`), copiez-y le dossier `assets/` et indiquez son adresse :

```js
new CoffeeLoader3D({ assetsUrl: '/static/cafe/' })
```

## 2. Les trois façons de l'utiliser

**a. Autour d'une promesse (le plus simple).** Le chargeur s'ouvre, puis se ferme tout seul, que la promesse réussisse ou échoue.

```js
import { CoffeeLoader3D } from 'bytestorm-litha-coffee-loading-3d'
const user = await CoffeeLoader3D.wrap(fetch('/api/user').then((r) => r.json()))
```

**b. Avec une vraie progression.** Pour un envoi de fichier, un calcul long ou plusieurs étapes. Le temps restant s'affiche tout seul.

```js
const loader = new CoffeeLoader3D({ drink: 'lungo', cup: 'mug' })
loader.start({ progress: 0 })
for (const [i, step] of steps.entries()) {
  await step()
  loader.setProgress(((i + 1) / steps.length) * 100)
}
await loader.done()
```

**c. Un téléchargement.** `loader.fetch()` lit l'en-tête `Content-Length` et remplit la tasse au rythme réel.

```js
const response = await loader.fetch('/exports/rapport.pdf')
```

**Et pour toute une application :** `CoffeeLoader3D.watchFetch()`, appelé une fois au démarrage, affiche le chargeur pour chaque requête de plus de 400 ms, jamais pour les rapides.

```js
const unwatch = CoffeeLoader3D.watchFetch({ delay: 400, filter: (url) => url.startsWith('/api/') })
```

En cas d'erreur, appelez `loader.fail('Message')` : le café déborde, un bouton « Fermer » apparaît.

## 3. Dans votre framework

Le composant web `<litha-coffee-loading-3d>` marche partout. Enregistrez-le une fois :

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

Dans `vite.config.js` : `vue({ template: { compilerOptions: { isCustomElement: (t) => t === 'litha-coffee-loading-3d' } } })`.

**Angular**

```ts
// dans le composant (standalone) ou le module
schemas: [CUSTOM_ELEMENTS_SCHEMA]
```

```html
<litha-coffee-loading-3d [attr.open]="busy ? '' : null" [attr.progress]="percent" machine="silver"></litha-coffee-loading-3d>
```

**Svelte**

```svelte
<litha-coffee-loading-3d open={busy || undefined} progress={percent} cup="cup" />
```

Vous préférez l'API JavaScript ? Créez un `CoffeeLoader3D` dans un effet (`useEffect`, `onMounted`, `ngOnInit`) et appelez `destroy()` au démontage : cela libère aussi le contexte WebGL.

## 4. Personnaliser

```js
new CoffeeLoader3D({
  machine: 'litha',              // 'modern' | 'silver' | 'litha'
  cup: 'paper',                  // 'glass' | 'ribbed' | 'mug' | 'cup' | 'latte' | 'paper'
  drink: 'cappuccino',           // 'espresso' | 'lungo' | 'cappuccino' | 'latte'
  locale: 'fr',
  title: 'Envoi de votre commande',
  messages: 'litha',             // ou les vôtres : ['On moud les grains…', 'On tasse…']
  colorScheme: 'auto',           // 'light' | 'dark' pour suivre votre site
  theme: { accent: '#006638' },
})
```

**Un style par page :**

```js
// accueil.js
CoffeeLoader3D.setDefaults({ machine: 'silver', cup: 'mug' })
// paiement.js
CoffeeLoader3D.setDefaults({ machine: 'modern', cup: 'cup', drink: 'espresso' })
```

## 5. Bien choisir

### Quelle machine ?

| Contexte | `machine` |
|---|---|
| Site Litha Espresso, démo au partenaire, la marque d'abord | `'litha'` (vert et crème) |
| Site sombre, application pro, tableau de bord | `'modern'` (défaut, anthracite) |
| Site clair, institutionnel, e-commerce haut de gamme | `'silver'` |

### Quel récipient ?

| Pour… | `cup` |
|---|---|
| Voir la progression le plus clairement (couches visibles) | `'glass'` ou `'ribbed'` |
| Mettre la marque en avant | `'paper'` (gobelet en carton vert Litha) ou `'mug'` (badge « Litha ») |
| Accorder avec la boisson | espresso → `'cup'` ou `'ribbed'`, café long → `'mug'`, latte et cappuccino → `'latte'` ou `'glass'` |

### Quelle boisson ?

C'est un clin d'œil à la durée : **espresso** pour une attente courte, **café long** pour une longue, **cappuccino / latte** pour les étapes multiples (les couches se voient monter).

### Quels messages ?

Les drôles (défaut) pour un public général ; `messages: 'litha'` sur un site Litha Espresso ou pour présenter le partenaire ; votre propre liste pour le ton de votre produit.

### Comportement

| Question | Recommandation |
|---|---|
| Durée connue ? | Oui → `setProgress()` (le temps restant s'affiche tout seul ; `timeLeft: false` le masque) ; non → laissez l'indéterminé (la tasse ne paraît jamais finie trop tôt) |
| Beaucoup de requêtes dans l'application ? | `CoffeeLoader3D.watchFetch()` une seule fois au démarrage plutôt qu'un chargeur par appel |
| Moins de 400 ms d'attente ? | N'affichez rien : un chargeur qui clignote gêne plus qu'il n'aide |
| La première ouverture doit être tout de suite en 3D ? | Appelez `CoffeeLoader3D.preload({ machine, cup })` au chargement de la page |
| Visiteurs sur vieux téléphones ou connexion lente ? | Gardez le réglage par défaut : si la 3D met plus de 5 s, la même machine est dessinée en 2D en attendant ; ou `render3d: false` pour la 2D seule |
| L'utilisateur doit-il pouvoir annuler ? | `cancelable: true` et écoutez l'événement `cancel` pour interrompre votre requête |
| Fermeture automatique ? | Gardez `autoClose: true` ; `false` seulement si le résultat doit être lu avant de continuer |
| Son ? | Laissez-le coupé (défaut) ; activez-le seulement sur un geste de l'utilisateur, jamais au chargement de la page |
| Animations ? | Ne forcez jamais les animations : `reducedMotion: 'auto'` respecte le réglage du système |

### Accessibilité : ce qui reste à votre charge

- Donnez un `title` qui dit **ce qui** charge (« Envoi de votre commande »), pas seulement « Chargement ».
- En cas d'erreur, passez un message utile à `fail()` (« Le serveur ne répond pas, réessayez »).
- Ne lancez pas deux chargeurs en même temps : réutilisez la même instance, ou utilisez `watchFetch()`.

## 6. Performances

- three.js et les modèles ne sont téléchargés qu'à la première ouverture (ou avec `preload()`), puis gardés en mémoire : les chargeurs suivants de la page s'ouvrent aussitôt.
- La scène ne calcule d'images que lorsque la fenêtre est ouverte ; `destroy()` libère le contexte WebGL.
- Chaque machine pèse 210 à 290 Ko et chaque tasse 20 à 270 Ko : ne chargez que la paire que vous utilisez.

## 7. Dépannage

| Problème | Solution |
|---|---|
| Rien ne s'affiche | Appelez `start()` après que `document.body` existe (pas dans le `<head>` sans `defer`) |
| Rendu côté serveur (SSR) | Créez le chargeur côté client seulement ; le constructeur ne touche pas au DOM, `start()` si |
| Reste en 2D | Pas de WebGL dans ce navigateur, ou modèles introuvables : vérifiez `assetsUrl` et la console (un avertissement dit pourquoi) |
| Modèles introuvables après le build | Copiez `node_modules/bytestorm-litha-coffee-loading-3d/assets/` dans votre dossier statique et réglez `assetsUrl` |
| Votre CSP bloque | Autorisez `style-src 'unsafe-inline'` (styles du Shadow DOM) et `connect-src` pour le dossier qui sert les `.glb` |
