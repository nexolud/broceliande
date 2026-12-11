# minecraft-modpack

Template générique de modpack Minecraft pour l'organisation [nexolud](https://github.com/nexolud), pilotable par **version de Minecraft** et **version de loader** (NeoForge / Forge / Fabric / Quilt / LiteLoader).

## Prérequis

- [Minecraft](https://www.minecraft.net/) + un launcher (Prism, CurseForge, Modrinth App)
- [Task](https://taskfile.dev/) (optionnel, pour les tâches)
- Git avec support des submodules
- Docker (optionnel, pour tester le serveur)

## Installation

```bash
git clone --recurse-submodules https://github.com/nexolud/minecraft-modpack.git
cd minecraft-modpack
cp .env.example .env
# renseigner MC_VERSION, LOADER, LOADER_VERSION dans .env
task pack:init
```

## Structure

```
minecraft-modpack/
├── manifest.json          # CurseForge (template)
├── modrinth.index.json    # Modrinth (template)
├── overrides/             # contenu embarqué
├── scripts/init_pack.py   # générateur
├── docs/                  # loaders, formats, serveur
├── compose.yml            # serveur Minecraft Docker (tests)
├── taskfiles/             # submodule koromerzhin/taskfiles
├── Taskfile.yml
└── README.md
```

## Choisir version et loader

Voir [docs/loaders.md](docs/loaders.md). Exemple `.env` :

```env
MC_VERSION=1.21.1
LOADER=neoforge
LOADER_VERSION=21.1.72
```

Puis `task pack:init` régénère les deux manifests.

## Formats

CurseForge et Modrinth sont maintenus en parallèle — voir [docs/curseforge-vs-modrinth.md](docs/curseforge-vs-modrinth.md).

## Tester sur serveur

Voir [docs/server-testing.md](docs/server-testing.md) :

```bash
MC_VERSION=1.21.1 TYPE=FABRIC EULA=TRUE docker compose up -d
```

## Contribution

Modèle **git-flow** : branche `main` (production) + `develop` (intégration).

- Nouvelle fonctionnalité : `git checkout -b feature/<nom> develop`
- Correction : `git checkout -b hotfix/<nom> main`
- Release : `git checkout -b release/<version> develop`

## Licence

[MIT](./LICENSE)