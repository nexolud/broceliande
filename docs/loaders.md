# Loaders supportés

| Loader | Versions Minecraft typiques | CurseForge `modLoaders[].id` | Modrinth dépendance |
|---|---|---|---|
| NeoForge | 1.20.2+ | `neoforge-<version>` (ex. `neoforge-21.1.72`) | `neoforge` |
| Forge | 1.1+ (moderne 1.12+) | `forge-<mc>-<version>` (ex. `forge-1.20.1-47.3.0`) | `forge` |
| Fabric | 1.14+ | `fabric-<version>` (ex. `fabric-0.16.0`) | `fabric-loader` |
| Quilt | 1.14+ (1.18+) | `quilt-<version>` (ex. `quilt-0.26.0`) | `quilt-loader` |
| LiteLoader | ≤ 1.12.2 | `liteloader-<mc>` (ex. `liteloader-1.12.2`) | non supporté (utiliser CurseForge) |

## Utilisation

1. Renseigner `.env` : `MC_VERSION`, `LOADER`, `LOADER_VERSION`.
2. `task pack:init` (ou `python3 scripts/init_pack.py`) pour régénérer `manifest.json` et `modrinth.index.json`.
3. Vérifier `scripts/init_pack.py --self-test`.

## Notes

- Les ids ci-dessus sont des exemples ; l'id exact dépend de la version du loader. En cas de doute, surcharger via `LOADER_CF_ID` / `LOADER_MR_KEY` / `LOADER_MR_VERSION`.
- LiteLoader n'est pas supporté par Modrinth : pour un pack LiteLoader, conserver uniquement `manifest.json` (CurseForge).