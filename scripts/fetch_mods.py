#!/usr/bin/env python3
"""Télécharge les mods listés dans un manifest CurseForge (projectID/fileID).

Usage :
  CURSEFORGE_API_KEY=xxx python3 scripts/fetch_mods.py
  python3 scripts/fetch_mods.py --manifest mods.json --side client --out client/mods
  python3 scripts/fetch_mods.py --manifest mods.json --side server --out server/mods

Les jars sont mis en cache dans --cache (défaut: download/) puis copiés dans --out.
Les fichiers déjà présents sont ignorés (idempotent).
"""
import argparse
import json
import os
import shutil
import sys
import time
import urllib.request
import urllib.parse
from pathlib import Path

API_BASE = "https://api.curseforge.com/v1"


def api_key():
    key = os.environ.get("CURSEFORGE_API_KEY", "").strip()
    # task/Taskfile tronque les valeurs contenant $ (expansion). Repli sur .env brut.
    if not key or not key.startswith("$"):
        try:
            for line in (Path(__file__).resolve().parent.parent / ".env").read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line.startswith("CURSEFORGE_API_KEY="):
                    val = line.split("=", 1)[1].strip().strip('"').strip("'")
                    if val:
                        key = val
                        break
        except Exception:
            pass
    if not key:
        print("❌ CURSEFORGE_API_KEY manquant. Renseignez-le dans .env.")
        sys.exit(1)
    return key


def load_local_names(root):
    """Retourne un dict (projectID, fileID) -> fileName depuis minecraftinstance.json (si présent)."""
    inst = root / "client" / "minecraftinstance.json"
    if not inst.exists():
        return {}
    try:
        d = json.loads(inst.read_text(encoding="utf-8"))
    except Exception:
        return {}
    out = {}
    for a in d.get("installedAddons", []):
        pid = a.get("addonID")
        fid = a.get("installedFile", {}).get("id")
        name = a.get("installedFile", {}).get("fileName")
        if pid is not None and fid is not None and name:
            out[(pid, fid)] = name
    return out


def cdn_url(file_id, name):
    return f"https://edge.forgecdn.net/files/{file_id // 1000}/{file_id % 1000:03d}/{urllib.parse.quote(name)}"


def file_info(project_id, file_id, key):
    url = f"{API_BASE}/mods/{project_id}/files/{file_id}"
    req = urllib.request.Request(url, headers={"x-api-key": key, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.load(resp)
    return data["data"]


def download(url, dest, retries=3):
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    for attempt in range(retries):
        try:
            if tmp.exists():
                tmp.unlink()
            with urllib.request.urlopen(url, timeout=300) as resp, open(tmp, "wb") as f:
                shutil.copyfileobj(resp, f)
            if not tmp.exists() or tmp.stat().st_size == 0:
                raise RuntimeError("téléchargement vide")
            tmp.replace(dest)
            return
        except Exception:
            if tmp.exists():
                tmp.unlink()
            if attempt == retries - 1:
                raise
            time.sleep(1)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--manifest", default="mods.json")
    p.add_argument("--out", default="client/mods")
    p.add_argument("--cache", default="download")
    p.add_argument("--side", default="", help="client|server : ne télécharge que les mods concernés")
    p.add_argument("--api-key", default="")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args()

    if args.self_test:
        root = Path(__file__).resolve().parent.parent
        m = json.loads((root / "mods.json").read_text(encoding="utf-8"))
        assert m.get("files"), "mods.json sans fichiers"
        assert all("projectID" in f and "fileID" in f for f in m["files"])
        print(f"✅ self-test ok ({len(m['files'])} mods)")
        return

    root = Path(__file__).resolve().parent.parent
    manifest_path = (root / args.manifest) if not Path(args.manifest).is_absolute() else Path(args.manifest)
    out_dir = (root / args.out) if not Path(args.out).is_absolute() else Path(args.out)
    cache_dir = (root / args.cache) if not Path(args.cache).is_absolute() else Path(args.cache)

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    files = manifest.get("files", [])
    if args.side:
        target = args.side.strip().lower()
        files = [f for f in files if f.get("side", "both") in ("both", target)]
    local_names = load_local_names(root)
    need_key = any((f["projectID"], f["fileID"]) not in local_names for f in files)
    key = ""
    if need_key:
        key = args.api_key.strip() or api_key()

    print(f"📦 {len(files)} mods à traiter → {out_dir} (noms locaux: {len(local_names)})")

    out_dir.mkdir(parents=True, exist_ok=True)
    cache_dir.mkdir(parents=True, exist_ok=True)

    ok = 0
    skipped = 0
    errors = 0
    for i, entry in enumerate(files, 1):
        pid = entry["projectID"]
        fid = entry["fileID"]
        try:
            if (pid, fid) in local_names:
                name = local_names[(pid, fid)]
                url = cdn_url(fid, name)
            else:
                info = file_info(pid, fid, key)
                name = info["fileName"]
                url = info["downloadUrl"]

            dest = out_dir / name
            cache_path = cache_dir / name

            if dest.exists():
                skipped += 1
                print(f"[{i}/{len(files)}] ⏭  {name} (déjà présent)")
                continue

            if not cache_path.exists():
                print(f"[{i}/{len(files)}] ⬇  {name}")
                download(url, cache_path)
                time.sleep(0.05)
            else:
                print(f"[{i}/{len(files)}] 📁 {name} (cache)")

            shutil.copy2(cache_path, dest)
            ok += 1
        except Exception as e:
            errors += 1
            print(f"[{i}/{len(files)}] ❌ projectID={pid} fileID={fid}: {e}")

    print(f"\n✅ Téléchargés/copiés: {ok} | déjà présents: {skipped} | erreurs: {errors}")
    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
