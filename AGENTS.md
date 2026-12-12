# AGENTS.md — Brocéliande

Modpack Minecraft 1.21.1 / NeoForge 21.1.219 (basé sur All the Mods 10), mélange technologie et magie. Git-flow : `main` (prod) + `develop` (intégration) ; branches feature depuis `develop`.

## Setup

- Clone avec submodules : `git clone --recurse-submodules`.
- Requis : `task` (go-task), `git`, `python3`, `docker` (serveur).
- Env : copier `.env.example` → `.env`, renseigner `MC_VERSION`, `LOADER`, `LOADER_VERSION`.

## Commandes clés

- `task` / `task --list` — liste des tâches.
- `task mods:fetch:client` | `mods:fetch:server` | `mods:fetch:all` — télécharge les mods (CurseForge, sans clé API).
- `task release:build` — génère `client.zip`, `server.zip`, `server-docker.zip`.
- `task lint:all` — lint YAML/Markdown/Shell (délègue à `taskfiles/`).
- `docker compose up -d` — serveur Docker (`docker-compose.yml`).
- `EULA=TRUE` obligatoire pour démarrer le serveur.

## Structure

- `client/` — instance client (mods, config, kubejs, datapacks, shaderpacks, manifest CurseForge).
- `server/` — instance serveur (mods, config, kubejs, `startserver.sh`/`.bat`).
- `scripts/fetch_mods.py` — téléchargement des mods via `mods.json` (+ `client/minecraftinstance.json`), filtré par `--side`.
- `scripts/build_release.py` — génère les 3 archives de release.
- `docker-compose.yml` — serveur itzg/minecraft-server (NeoForge).
- `taskfiles/` — **submodule** (`koromerzhin/taskfiles`). Ne pas éditer sans raison.

## Gotchas

- Les mods (`client/mods`, `server/mods`) et le cache `download/` sont **gitignored** ; les récupérer avec `task mods:fetch:all`.
- `taskfiles/` est un submodule : les changements appartiennent au repo amont.
- `server-docker.zip` exclut `startserver.*` et `user_jvm_args.txt` (inutiles en Docker).
- Release-it exige la branche `main` (`git.requireBranch`).
