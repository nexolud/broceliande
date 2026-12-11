# Brocéliande

**Broceliande est un modpack 1.21 qui mélange technologie et magie.**

Modpack Minecraft **1.21.1 / NeoForge 21.1.219** (~481 mods), dérivé d'All the Mods 10 et adapté par [nexolud](https://github.com/nexolud). Il propose une progression complète mêlant automatisation, énergie, magie, exploration et qualité de vie.

## Contenu

- **Technologie** : Applied Energistics 2, Mekanism, Refined Storage, Create, Immersive Engineering, Powah, etc.
- **Magie** : Ars Nouveau, Apotheosis, Iron's Spells, Occultism, etc.
- **Exploration / aventure** : Aether, Twilight Forest, The Undergarden, dimensions et donjons.
- **Ressources & stockage** : Alltheores, Allthemodium, stockage massif et automatisation.
- **Qualité de vie** : JEI, Jade, JourneyMap, shaders, ajustements KubeJS.

## Prérequis

- **Minecraft 1.21.1** avec **NeoForge 21.1.219**
- Un launcher : Prism Launcher, CurseForge, Modrinth App…
- [Task](https://taskfile.dev/) (optionnel, pour les commandes)
- Git avec support des submodules
- Docker (optionnel, pour le serveur)

## Installation

```bash
git clone --recurse-submodules https://github.com/nexolud/broceliande.git
cd broceliande
cp .env.example .env
```

Les mods ne sont pas versionnés (trop volumineux). Téléchargez-les :

```bash
task mods:fetch:all     # client/mods + server/mods
```

Puis importez le dossier `client/` dans votre launcher (ou copiez son contenu dans `.minecraft`).

## Structure

```
broceliande/
├── client/                 # instance client (mods, configs, kubejs, shaderpacks…)
│   ├── manifest.json       # manifest CurseForge du modpack
│   └── minecraftinstance.json
├── server/                 # instance serveur (mods, configs, scripts)
│   ├── startserver.sh      # lancement serveur classique
│   └── startserver.bat
├── scripts/
│   ├── fetch_mods.py       # téléchargement des mods (CurseForge)
│   └── build_release.py    # génération des archives de release
├── docker-compose.yml      # serveur Docker (itzg/minecraft-server)
├── compose.yml             # serveur Docker de test (template)
├── .env.example            # variables d'environnement
├── Taskfile.yml
└── taskfiles/              # submodule koromerzhin/taskfiles
```

## Commandes

| Commande | Description |
|---|---|
| `task` | Liste les tâches disponibles |
| `task mods:fetch` | Télécharge les mods client |
| `task mods:fetch:server` | Télécharge les mods serveur |
| `task mods:fetch:all` | Télécharge les mods client + serveur |
| `task release:build` | Génère `client.zip`, `server.zip`, `server-docker.zip` |
| `task lint:all` | Lint YAML / Markdown / Shell |

## Serveur

### Docker (recommandé)

```bash
EULA=TRUE docker compose up -d
```

Le serveur utilise l'image `itzg/minecraft-server` en NeoForge 21.1.219 et monte `server/mods`, `server/config`, `server/kubejs`. Variables surchargeables dans `.env` : `MC_VERSION`, `TYPE`, `NEO`, `MEMORY`, `SERVER_PORT`, `EULA`.

### Serveur classique

```bash
cd server
./startserver.sh
```

Nécessite Java 21. Le script installe NeoForge puis démarre le serveur.

## Release

```bash
npm run release
```

ou, pour construire les archives uniquement :

```bash
task release:build
```

Trois fichiers sont générés à la racine et publiés comme assets GitHub :

- **`client.zip`** : instance client complète (mods, configs, kubejs, shaderpacks).
- **`server.zip`** : instance serveur complète avec scripts de démarrage.
- **`server-docker.zip`** : serveur prêt pour Docker (`docker-compose.yml`, `.env.example`, `server/` sans scripts de démarrage).

## Contribution

Modèle **git-flow** : `main` (production) + `develop` (intégration).

- Fonctionnalité : `git checkout -b feature/<nom> develop`
- Correction : `git checkout -b hotfix/<nom> main`
- Release : `git checkout -b release/<version> develop`

## Licence

[MIT](./LICENSE)
