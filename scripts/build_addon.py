#!/usr/bin/env python3
"""Pack the add-on into dist/Ankimon.ankiaddon (double-click it to install)."""
import json
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADDON = ROOT / "src" / "Ankimon"
OUT = ROOT / "dist" / "Ankimon.ankiaddon"


def tracked(directory):
    names = subprocess.check_output(["git", "ls-files", "-z"], cwd=directory).decode()
    return [directory / n for n in names.split("\0") if n]


def build():
    engine = ADDON / "poke_engine"
    engine_files = tracked(engine) if (engine / ".git").exists() else []
    if not engine_files:
        raise SystemExit("poke_engine is missing: run git submodule update --init")
    OUT.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as package:
        for path in tracked(ADDON) + engine_files:
            name = path.relative_to(ADDON).as_posix()
            # Never ship anyone's save data or local Anki settings.
            if not path.is_file() or name in ("meta.json", "manifest.json"):
                continue
            if name.endswith((".log", ".pyc")) or (
                name.startswith("user_files/") and name != "user_files/README.txt"
            ):
                continue
            package.write(path, name)
        manifest = json.loads((ADDON / "manifest.json").read_text())
        # The add-on id stays the original's, so installing over it keeps your
        # save. A fresh "mod" time stops Anki offering the older AnkiWeb copy.
        manifest["mod"] = int(
            subprocess.check_output(["git", "log", "-1", "--format=%ct"], cwd=ROOT)
        )
        package.writestr("manifest.json", json.dumps(manifest, indent=2))
    print(f"Built {OUT} ({OUT.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    build()
