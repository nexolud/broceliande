#!/usr/bin/env python3
"""Ajoute un mod à mods.json.

Usage :
  python3 scripts/add_mod.py <nom du mod> [side] [required]
  python3 scripts/add_mod.py <projectID> <fileID> [side] [required]

Le nom est recherché sur CurseForge ; le fichier correspondant au loader et à la
version de jeu (.env : LOADER, MC_VERSION) est choisi automatiquement.
  side : client | server | both (défaut: both)
"""
import json, sys, re, os, urllib.request
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
MODS = ROOT / "mods.json"
API_BASE = "https://api.curseforge.com/v1"
GAME_ID = 432  # Minecraft

LOADER_TYPE = {"forge": 1, "fabric": 4, "quilt": 5, "neoforge": 6, "liteloader": 3, "any": 0}


def read_env():
    out = {}
    try:
        for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip().strip('"').strip("'")
    except Exception:
        pass
    # env overrides (ne prend l'env que s'il n'est pas manglé par l'expansion $)
    for k in ("MC_VERSION", "LOADER"):
        if os.environ.get(k):
            out[k] = os.environ[k]
    ev = os.environ.get("CURSEFORGE_API_KEY", "")
    if ev and ev.startswith("$"):
        out["CURSEFORGE_API_KEY"] = ev
    return out


def api_key():
    env = read_env()
    key = (env.get("CURSEFORGE_API_KEY") or "").strip()
    if not key:
        print("❌ CURSEFORGE_API_KEY manquant. Renseignez-le dans .env.")
        sys.exit(1)
    return key


def api_get(path, key, params=None):
    url = API_BASE + path
    if params:
        q = "&".join(f"{k}={quote(str(v))}" for k, v in params.items() if v is not None)
        if q:
            url += "?" + q
    req = urllib.request.Request(url, headers={"x-api-key": key, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def slugify(n):
    s = re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")
    return re.sub(r"-+", "-", s)


def search_mod(name, key):
    data = api_get("/mods/search", key, {"gameId": GAME_ID, "searchFilter": name,
                                        "sortField": 2, "sortOrder": "desc", "pageSize": 10})
    mods = data.get("data", [])
    if not mods:
        return None
    # exact name match first
    low = name.lower()
    for m in mods:
        if m.get("name", "").lower() == low:
            return m
    # else first
    return mods[0]


def pick_file(mod_id, mc_version, loader, key):
    lt = LOADER_TYPE.get(loader.lower(), 0)
    data = api_get(f"/mods/{mod_id}/files", key, {
        "gameVersion": mc_version, "modLoaderType": lt, "pageSize": 50,
    })
    files = data.get("data", [])
    if not files:
        # retry without loader filter
        data = api_get(f"/mods/{mod_id}/files", key, {"gameVersion": mc_version, "pageSize": 50})
        files = data.get("data", [])
    if not files:
        return None
    # sort by fileDate desc then id desc
    def keyf(f):
        return (f.get("fileDate") or "", f.get("id") or 0)
    files_sorted = sorted(files, key=keyf, reverse=True)
    return files_sorted[0]


def main():
    args = list(sys.argv[1:])
    interactive = not args
    if interactive:
        try:
            name_in = input("Nom du mod : ").strip()
        except EOFError:
            name_in = ""
        if not name_in:
            print("❌ nom du mod manquant")
            sys.exit(1)
        args = [name_in]

    env = read_env()
    mc_version = env.get("MC_VERSION", "1.21.1")
    loader = env.get("LOADER", "neoforge")

    # determine mode
    side = None
    required = True
    positional = []
    # parse trailing side/required (may be anywhere after name)
    # Strategy: if first two tokens are ints -> legacy mode
    legacy = len(args) >= 2 and args[0].isdigit() and args[1].isdigit()

    key = api_key()

    if legacy:
        pid = int(args[0]); fid = int(args[1])
        rest = args[2:]
        side = None
        if rest:
            side = rest[0].lower()
            rest = rest[1:]
        if rest:
            required = (rest[0].lower() != "false")
            rest = rest[1:]
        # fetch name
        try:
            d = api_get(f"/mods/{pid}", key)
            name = d["data"]["name"]
        except Exception:
            name = f"mod-{pid}"
    else:
        # name mode: join all leading non-side tokens? side/required are last optional
        # Detect trailing side/required
        tokens = list(args)
        side = None
        # required flag
        if tokens and tokens[-1].lower() in ("true", "false"):
            required = (tokens.pop().lower() != "false")
        if tokens and tokens[-1].lower() in ("client", "server", "both"):
            side = tokens.pop().lower()
        name = " ".join(tokens).strip()
        if not name:
            print("❌ nom du mod manquant")
            sys.exit(1)
        mod = search_mod(name, key)
        if not mod:
            print(f"❌ aucun mod trouvé pour '{name}'")
            sys.exit(1)
        name = mod["name"]
        pid = mod["id"]
        f = pick_file(pid, mc_version, loader, key)
        if not f:
            print(f"❌ aucun fichier compatible ({mc_version}, {loader}) pour '{name}'")
            sys.exit(1)
        fid = f["id"]
        print(f"🔍 trouvé: {name} (projectID={pid}, fileID={fid}, fichier={f.get('fileName')})")

    # demande interactive du côté si non précisé
    if side is None:
        if sys.stdin.isatty():
            try:
                s = input("Côté (client/server/both) [both] : ").strip().lower()
            except EOFError:
                s = ""
        else:
            s = ""
        side = s if s in ("client", "server", "both") else "both"
        print(f"→ côté: {side}")

    if side not in ("client", "server", "both"):
        print("side doit être client/server/both")
        sys.exit(1)

    data = json.loads(MODS.read_text(encoding="utf-8")) if MODS.exists() else {"overrides": "overrides", "files": []}
    files = data.setdefault("files", [])
    if any(f.get("projectID") == pid and f.get("fileID") == fid for f in files):
        print("⚠️  déjà présent")
        return
    files.append({"id": slugify(name), "name": name, "projectID": pid, "fileID": fid,
                  "required": required, "side": side})
    MODS.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"✅ ajouté ({name} | projectID={pid}, fileID={fid}, side={side})")


if __name__ == "__main__":
    main()
