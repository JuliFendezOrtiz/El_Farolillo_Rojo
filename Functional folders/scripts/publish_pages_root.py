#!/usr/bin/env python3
"""Synchronize the validated dist/ build into the GitHub Pages branch root."""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIST = ROOT / "dist"


def sync_public_root(root: Path = ROOT, dist: Path = DIST) -> list[str]:
    manifest = root / ".pages-build-manifest.json"
    if not dist.is_dir():
        raise FileNotFoundError(f"Build output not found: {dist}")
    current = sorted(path.relative_to(dist).as_posix() for path in dist.rglob("*") if path.is_file())
    previous = []
    if manifest.exists():
        data = json.loads(manifest.read_text(encoding="utf-8"))
        if not isinstance(data, list) or not all(isinstance(item, str) for item in data):
            raise ValueError("Invalid .pages-build-manifest.json; refusing to delete unknown files.")
        previous = data

    protected_files = {"README.md", "package.json", ".gitignore", ".pages-build-manifest.json"}
    protected_dirs = {".git", ".github", "Pages", "Articles", "Assets", "Functional folders", "dist"}
    for relative in set(previous) - set(current):
        if relative in protected_files or relative.split("/")[0] in protected_dirs:
            raise ValueError(f"Unsafe stale path in manifest: {relative}")
        target = (root / relative).resolve()
        if root.resolve() not in target.parents:
            raise ValueError(f"Unsafe stale path in manifest: {relative}")
        if target.is_file() or target.is_symlink():
            target.unlink()
        parent = target.parent
        while parent != root and parent.exists():
            try:
                parent.rmdir()
            except OSError:
                break
            parent = parent.parent

    for relative in current:
        if relative in protected_files or relative.split("/")[0] in protected_dirs:
            raise ValueError(f"Build output collides with protected repository path: {relative}")
        source, target = dist / relative, root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)

    manifest.write_text(json.dumps(current, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    return current


def main():
    files = sync_public_root()
    if not (ROOT / "index.html").is_file():
        raise AssertionError("GitHub Pages branch root does not contain index.html.")
    print(f"Published {len(files)} generated files into the GitHub Pages branch root.")


if __name__ == "__main__":
    main()
