#!/usr/bin/env python3
"""Build the Deskfleet Dify plugin package (.difypkg).

Packages only runtime files, ships icon.png at the Dify asset path
(_assets/icon.png) while keeping the manifest's `icon: icon.png` reference,
and excludes tests, caches, and repository metadata.
"""

from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXCLUDE_DIRS = {".git", "__pycache__", "tests", "scripts", "dist", ".pytest_cache", ".venv", "venv", "node_modules", ".idea", ".vscode"}
EXCLUDE_NAMES = {".difyignore", ".gitignore", "LICENSE", ".DS_Store"}
EXCLUDE_SUFFIXES = {".pyc", ".pyo", ".log", ".difypkg"}
ICON = "icon.png"


def read_version() -> str:
    manifest = (ROOT / "manifest.yaml").read_text(encoding="utf-8")
    match = re.search(r"^version:\s*[\"']?([^\s\"']+)", manifest, re.MULTILINE)
    if not match:
        raise SystemExit("manifest.yaml has no version")
    return match.group(1)


def collect_files() -> list[Path]:
    files: list[Path] = []
    for path in sorted(ROOT.rglob("*")):
        rel = path.relative_to(ROOT)
        if any(part in EXCLUDE_DIRS for part in rel.parts):
            continue
        if path.is_dir() or path.name in EXCLUDE_NAMES or path.suffix in EXCLUDE_SUFFIXES:
            continue
        if rel.as_posix() == ICON:
            continue
        files.append(rel)
    return files


def main() -> int:
    version = read_version()
    out = ROOT / "dist" / f"deskfleet-{version}.difypkg"
    out.parent.mkdir(parents=True, exist_ok=True)
    entries: list[tuple[str, Path]] = [(rel.as_posix(), ROOT / rel) for rel in collect_files()]
    icon = ROOT / ICON
    if icon.is_file():
        entries.append((f"_assets/{ICON}", icon))
    else:
        raise SystemExit(f"missing {ICON}")
    entries.sort(key=lambda item: item[0])
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for arcname, path in entries:
            archive.write(path, arcname)
    print(f"built {out} ({out.stat().st_size} bytes, {len(entries)} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
