"""The large files of this game: models, textures, sounds. They are too large for Git and travel as archives.

python art/assets.py              download the archives into dist/assets/, check them and unpack them into this folder
python art/assets.py pack [OUT]   pack the large files of this folder, by default into dist/assets/

art/assets.toml says where the archives are and which files the game needs. Needs Python 3.11 and nothing else."""

import hashlib
import sys
import tomllib
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORE = ROOT / "dist/assets"
KINDS = ("models", "textures", "sounds", "skies", "motions")
LIMIT = 1_950_000_000
CHUNK = 1 << 22


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(CHUNK):
            h.update(b)
    return h.hexdigest()


def belongs(name):
    parts = name.split("/")
    return ".." not in parts and (parts[0] in KINDS or len(parts) == 1 and name.endswith(".hgt"))


def download(url, to):
    part = to.with_name(to.name + ".part")
    have = part.stat().st_size if part.exists() else 0
    ask = urllib.request.Request(url, headers={"Range": f"bytes={have}-"} if have else {})
    print("downloading", to.name, flush=True)
    with urllib.request.urlopen(ask, timeout=60) as r, open(part, "ab" if r.status == 206 else "wb") as f:
        while b := r.read(CHUNK):
            f.write(b)
    part.replace(to)


def fetch(plan):
    STORE.mkdir(parents=True, exist_ok=True)
    for name, wanted in plan["archives"].items():
        to = STORE / name
        if not to.is_file():
            try:
                download(plan["url"] + name, to)
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    sys.exit(f"{plan['url']}{name} does not exist. README.md says which files are published.")
                raise
        if digest(to) != wanted:
            sys.exit(f"{to} is damaged. Delete it and start again, it is downloaded once more.")


def unpack(plan):
    inside, needed = plan.get("inside", ""), set(plan.get("files", []))
    for name in plan["archives"]:
        with zipfile.ZipFile(STORE / name) as z:
            for i in z.infolist():
                to = i.filename.removeprefix(inside)
                if i.is_dir() or not belongs(to) or needed and to not in needed:
                    continue
                needed.discard(to)
                (ROOT / to).parent.mkdir(parents=True, exist_ok=True)
                fresh = ROOT / (to + ".part")
                with z.open(i) as r, open(fresh, "wb") as f:
                    while b := r.read(CHUNK):
                        f.write(b)
                fresh.replace(ROOT / to)
        print("unpacked", name, flush=True)
    if needed:
        sys.exit("The archives lack: " + ", ".join(sorted(needed)))
    print("Done. dist/assets/ is not needed any more.")


def write(path, files):
    with zipfile.ZipFile(path, "w") as z:
        for f in files:
            i = zipfile.ZipInfo(f.relative_to(ROOT).as_posix(), (2026, 1, 1, 0, 0, 0))
            i.compress_type = zipfile.ZIP_STORED if f.suffix in (".png", ".ogg") else zipfile.ZIP_DEFLATED
            with z.open(i, "w", force_zip64=True) as o, open(f, "rb") as s:
                while b := s.read(CHUNK):
                    o.write(b)
    line = f'"{path.name}" = "{digest(path)}"'
    print(line, f"  # {len(files)} files, {path.stat().st_size // 1_000_000} MB", flush=True)
    return line


def pack(out):
    out.mkdir(parents=True, exist_ok=True)
    files = [p for d in KINDS for p in sorted((ROOT / d).rglob("*")) if p.is_file()] + sorted(ROOT.glob("*.hgt"))
    parts, size = [[ROOT / "LICENSE", *sorted((ROOT / "lizenzen").glob("*"))]], 0
    for f in files:
        size += f.stat().st_size
        if size > LIMIT:
            parts.append([])
            size = f.stat().st_size
        parts[-1].append(f)
    names = [out / f"{ROOT.name}-assets-{n}of{len(parts)}.zip" for n in range(1, len(parts) + 1)]
    with ThreadPoolExecutor(2) as pool:
        lines = list(pool.map(write, names, parts))
    print("\nFor art/assets.toml:\n[archives]\n" + "\n".join(lines))


if __name__ == "__main__":
    match sys.argv[1:]:
        case []:
            plan = tomllib.loads((ROOT / "art/assets.toml").read_text("utf8"))
            fetch(plan)
            unpack(plan)
        case ["pack", *rest]:
            pack(Path(rest[0]).resolve() if rest else STORE)
        case _:
            sys.exit(__doc__)
