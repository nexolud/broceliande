# AGENTS.md — minecraft-modpack

Template de modpack Minecraft pour l'org nexolud. Git-flow : `main` (prod) + `develop` (intégration) ; branches feature depuis `develop`.

## Setup

- Clone avec submodules : `git clone --recurse-submodules`.
- Requis : `task` (go-task), `git`, `python3`, `docker` (pour tester le serveur).
- Env : copier `.env.example` → `.env` (`task env:init`), renseigner `MC_VERSION`, `LOADER`, `LOADER_VERSION`.

## Commandes clés

- `task` / `task --list` — liste des tâches.
- `task pack:init` — régénère `manifest.json` et `modrinth.index.json` depuis `.env`.
- `task env:init` | `task env:validate` | `task env:show`.
- `task lint:all` — lint YAML/Markdown/Shell (root délègue à `taskfiles/`).
- `docker compose up -d` — serveur Minecraft de test (voir docs/server-testing.md).
- Tests hermétiques : `python3 scripts/init_pack.py --self-test`.

## Structure

- `manifest.json` — template CurseForge (placeholders).
- `modrinth.index.json` — template Modrinth (placeholders).
- `overrides/` — contenu embarqué dans le pack (config, scripts, ...).
- `scripts/init_pack.py` — générateur des manifests (stdlib only).
- `docs/` — loaders, comparaison formats, test serveur.
- `taskfiles/` — **submodule** (`koromerzhin/taskfiles`). Ne pas éditer sans raison.

## Gotchas

- `taskfiles/` est un submodule : les changements appartiennent au repo amont.
- Les manifests contiennent des placeholders (`{{MC_VERSION}}`, ...) tant que `task pack:init` n'a pas été lancé.
- Liteloader : uniquement MC ≤ 1.12.2 et CurseForge uniquement.
- Docker : `EULA=TRUE` obligatoire pour démarrer le serveur.