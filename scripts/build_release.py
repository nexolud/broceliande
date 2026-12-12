#!/usr/bin/env python3
"""Construit les 3 archives de release : client.zip, server.zip, server-docker.zip.

Usage : python3 scripts/build_release.py
"""
import json as _json
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def get_version():
    if len(sys.argv) > 1 and sys.argv[1]:
        return sys.argv[1].lstrip("v")
    try:
        pkg = _json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        v = pkg.get("version")
        if v:
            return v
    except Exception:
        pass
    try:
        out = subprocess.check_output(
            ["git", "describe", "--tags", "--abbrev=0"], cwd=ROOT, text=True
        ).strip()
        if out:
            return out.lstrip("v")
    except Exception:
        pass
    return "dev"


def ensure_mods():
    for target in ("client", "server"):
        d = ROOT / target / "mods"
        if not d.exists() or not any(d.iterdir()):
            print(f"Mods manquants pour {target}, téléchargement...")
            subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "fetch_mods.py"),
                 "--manifest", "mods.json",
                 "--side", target,
                 "--out", f"{target}/mods"],
                check=True,
            )


def zip_dir(zip_path, base, arc_prefix=""):
    """Ajoute tout le contenu de `base` dans le zip, avec préfixe optionnel."""
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_STORED) as zf:
        for path in sorted(base.rglob("*")):
            if path.is_dir():
                continue
            arc = (Path(arc_prefix) / path.relative_to(base)).as_posix() if arc_prefix else path.relative_to(base).as_posix()
            zf.write(path, arc)


def main():
    ensure_mods()
    version = get_version()
    for legacy in ("client.zip", "server.zip", "server-docker.zip"):
        p = ROOT / legacy
        if p.exists():
            p.unlink()

    # Synchronise le manifest CurseForge (minecraft/modLoaders conservés) avec mods.json (côté client)
    import json as _json
    base_manifest_path = ROOT / "client" / "manifest.json"
    mods = _json.loads((ROOT / "mods.json").read_text(encoding="utf-8"))
    client_keys = {(f["projectID"], f["fileID"]) for f in mods.get("files", []) if f.get("side", "both") in ("both", "client")}
    if base_manifest_path.exists():
        base = _json.loads(base_manifest_path.read_text(encoding="utf-8"))
        base["files"] = [f for f in base.get("files", []) if (f["projectID"], f["fileID"]) in client_keys]
    else:
        # manifest absent : en générer un minimal depuis .env
        env = {}
        env_path = ROOT / ".env"
        if env_path.exists():
            for line in env_path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if "=" in line and not line.startswith("#"):
                    k, v = line.split("=", 1)
                    env[k.strip()] = v.strip()
        mc = env.get("MC_VERSION", "1.21.1")
        loader_ver = env.get("LOADER_VERSION", "21.1.268")
        base = {
            "minecraft": {"version": mc, "modLoaders": [{"id": f"neoforge-{loader_ver}", "primary": True}], "recommendedRam": 8192},
            "manifestType": "minecraftModpack",
            "manifestVersion": 1,
            "name": "minecraft-modpack",
            "version": "0.0.0",
            "author": "koromerzhin",
            "overrides": "overrides",
            "files": [{"projectID": pid, "fileID": fid, "required": True} for (pid, fid) in sorted(client_keys)],
        }
    base_manifest_path.write_text(_json.dumps(base, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    base_manifest_path.write_text(_json.dumps(base, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    client_zip = ROOT / f"client-{version}.zip"
    server_zip = ROOT / f"server-{version}.zip"
    docker_zip = ROOT / f"server-docker-{version}.zip"

    # client.zip
    print(f"📦 {client_zip.name}")
    zip_dir(client_zip, ROOT / "client")

    # server.zip
    print(f"📦 {server_zip.name}")
    zip_dir(server_zip, ROOT / "server")

    # server-docker.zip : docker-compose.yml + .env.example + server/
    print(f"📦 {docker_zip.name}")
    with zipfile.ZipFile(docker_zip, "w", zipfile.ZIP_STORED) as zf:
        for name in ("docker-compose.yml", ".env.example", "compose.yml"):
            p = ROOT / name
            if p.exists():
                zf.write(p, p.name)
        docker_skip = {"startserver.bat", "startserver.sh", "user_jvm_args.txt"}
        for path in sorted((ROOT / "server").rglob("*")):
            if path.is_dir():
                continue
            if path.name in docker_skip:
                continue
            zf.write(path, ("server/" + path.relative_to(ROOT / "server").as_posix()))

    print("✅ Archives créées à la racine du dépôt.")


if __name__ == "__main__":
    main()
