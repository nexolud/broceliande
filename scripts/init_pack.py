#!/usr/bin/env python3
"""Rend les manifests d'un modpack Minecraft depuis les variables d'environnement.

Variables (ou .env) :
  MC_VERSION       version Minecraft cible (ex. 1.21.1)
  LOADER           neoforge | forge | fabric | quilt | liteloader
  LOADER_VERSION   version du loader (ex. 21.1.72, 47.3.0, 0.16.0)
  LOADER_CF_ID     (optionnel) id CurseForge complet, sinon dérivé
  LOADER_MR_KEY    (optionnel) clé de dépendance Modrinth, sinon dérivée
  LOADER_MR_VERSION (optionnel) version Modrinth du loader, sinon LOADER_VERSION

Écrit manifest.json (CurseForge) et modrinth.index.json (Modrinth) à la racine.
Stdlib only. --self-test pour un contrôle rapide.
"""

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

LOADER_ALIASES = {
    "neoforge": "neoforge",
    "neo-forge": "neoforge",
    "forge": "forge",
    "fabric": "fabric",
    "quilt": "quilt",
    "liteloader": "liteloader",
    "lite-loader": "liteloader",
}

MR_KEYS = {
    "neoforge": "neoforge",
    "forge": "forge",
    "fabric": "fabric-loader",
    "quilt": "quilt-loader",
}

MR_SUPPORTED = {"neoforge", "forge", "fabric", "quilt"}


def cf_id(loader, mc_version, loader_version):
    override = os.environ.get("LOADER_CF_ID", "").strip()
    if override:
        return override
    if loader == "neoforge":
        return f"neoforge-{loader_version}"
    if loader == "forge":
        return f"forge-{mc_version}-{loader_version}"
    if loader == "fabric":
        return f"fabric-{loader_version}"
    if loader == "quilt":
        return f"quilt-{loader_version}"
    if loader == "liteloader":
        return f"liteloader-{mc_version}"
    raise ValueError(f"loader inconnu: {loader}")


def render(mc_version, loader, loader_version):
    loader = LOADER_ALIASES.get(loader.lower().strip(), loader.lower().strip())
    if loader not in LOADER_ALIASES.values():
        raise ValueError(f"LOADER inconnu: {loader}")
    cid = cf_id(loader, mc_version, loader_version)

    manifest = {
        "minecraft": {"version": mc_version, "modLoaders": [{"id": cid, "primary": True}]},
        "manifestType": "minecraftModpack",
        "manifestVersion": 1,
        "name": "minecraft-modpack",
        "version": "0.0.0",
        "author": "koromerzhin",
        "overrides": "overrides",
        "files": [],
    }
    (ROOT / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")

    if loader in MR_SUPPORTED:
        mr_key = os.environ.get("LOADER_MR_KEY", "").strip() or MR_KEYS[loader]
        mr_ver = os.environ.get("LOADER_MR_VERSION", "").strip() or loader_version
        index = {
            "formatVersion": 1,
            "game": "minecraft",
            "versionId": "0.0.0",
            "name": "minecraft-modpack",
            "summary": "Generic Minecraft modpack template",
            "files": [],
            "dependencies": {"minecraft": mc_version, mr_key: mr_ver},
        }
        (ROOT / "modrinth.index.json").write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n")
    else:
        print(f"⚠️  {loader} non supporté par Modrinth : modrinth.index.json non généré (utiliser CurseForge).")


def main():
    if "--self-test" in sys.argv:
        assert cf_id("neoforge", "1.21.1", "21.1.72") == "neoforge-21.1.72"
        assert cf_id("forge", "1.20.1", "47.3.0") == "forge-1.20.1-47.3.0"
        assert cf_id("fabric", "1.21.1", "0.16.0") == "fabric-0.16.0"
        # override
        os.environ["LOADER_CF_ID"] = "custom-id"
        assert cf_id("fabric", "1.21.1", "0.16.0") == "custom-id"
        del os.environ["LOADER_CF_ID"]
        print("✅ self-test ok")
        return

    mc_version = os.environ.get("MC_VERSION", "").strip()
    loader = os.environ.get("LOADER", "").strip()
    loader_version = os.environ.get("LOADER_VERSION", "").strip()
    if not mc_version or not loader or not loader_version:
        print("❌ MC_VERSION, LOADER et LOADER_VERSION sont requis")
        sys.exit(1)
    try:
        render(mc_version, loader, loader_version)
    except Exception as e:
        print(f"❌ {e}")
        sys.exit(1)
    print(f"✅ manifests générés (MC {mc_version}, {loader} {loader_version})")


if __name__ == "__main__":
    main()