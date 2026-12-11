# CurseForge vs Modrinth

Ce dépôt maintient **les deux** formats pour un même modpack.

## CurseForge — `manifest.json`

- Références mods par `projectID` / `fileID` (Nexus-style).
- Consommé par les launchers CurseForge, Prism Launcher, ATLauncher.
- Supporte tous les loaders dont LiteLoader.

## Modrinth — `modrinth.index.json`

- Références mods par hash + URL de téléchargement.
- Consommé par Prism Launcher, Modrinth App.
- Plus léger, dépendances déclarées (`minecraft`, `fabric-loader`, ...).
- Ne supporte pas LiteLoader.

## Quand utiliser lequel

- Distribuer sur CurseForge → `manifest.json`.
- Distribuer sur Modrinth → `modrinth.index.json`.
- Les deux sont générés par `task pack:init` à partir du même `.env`.