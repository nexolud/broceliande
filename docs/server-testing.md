# Tester le pack sur un serveur Minecraft (Docker)

Utilise `compose.yml` (image `itzg/minecraft-server`) pour valider la version serveur.

## Prérequis

- Docker + Docker Compose.
- Mods placés dans `./mods/` (ou montage `overrides`).
- `EULA=TRUE` (acceptation de la licence Minecraft).

## Lancement

```bash
# Fabric 1.21.1
MC_VERSION=1.21.1 TYPE=FABRIC EULA=TRUE docker compose up -d

# NeoForge
MC_VERSION=1.21.1 TYPE=NEOFORGE EULA=TRUE docker compose up -d

# Forge
MC_VERSION=1.20.1 TYPE=FORGE EULA=TRUE docker compose up -d
```

## Variables

- `MC_VERSION` : version Minecraft.
- `TYPE` : `VANILLA` | `FORGE` | `NEOFORGE` | `FABRIC` | `QUILT`.
- `EULA` : doit être `TRUE`.
- `MEMORY` : mémoire JVM (défaut `4G`).

## Limitations

- LiteLoader n'est pas supporté par l'image (versions ≤ 1.12.2) : tester manuellement.
- Les mods doivent être présents dans `./mods/` avant le démarrage (le launcher ne les télécharge pas).
- Données persistées dans le volume `mc-data` (gitignored via `data/`).