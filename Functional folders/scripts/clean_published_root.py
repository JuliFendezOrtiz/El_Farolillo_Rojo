#!/usr/bin/env python3
"""Remove only the generated public-root files recorded by the legacy publisher."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROTECTED_FILES = {"README.md", "package.json", ".gitignore", ".pages-build-manifest.json"}
PROTECTED_DIRS = {".git", ".github", "Pages", "Articles", "Assets", "Functional folders", "dist"}


def clean_generated_root(root: Path = ROOT) -> list[str]:
    manifest = root / ".pages-build-manifest.json"
    if not manifest.exists():
        return []
    entries = json.loads(manifest.read_text(encoding="utf-8"))
    if not isinstance(entries, list) or not all(isinstance(item, str) for item in entries):
        raise ValueError("Invalid publication manifest; refusing to remove repository files.")

    removed = []
    parents = set()
    for relative in entries:
        path = Path(relative)
        if path.is_absolute() or ".." in path.parts or not path.parts:
            raise ValueError(f"Unsafe path in publication manifest: {relative}")
        if relative in PROTECTED_FILES or path.parts[0] in PROTECTED_DIRS:
            raise ValueError(f"Manifest points to protected repository content: {relative}")
        target = root / path
        if target.is_file() or target.is_symlink():
            target.unlink()
            removed.append(relative)
            parents.update(target.parents)

    manifest.unlink()
    # Prune only now-empty parent directories of files removed from this manifest.
    for directory in sorted(parents, key=lambda p: len(p.parts), reverse=True):
        if directory == root or root not in directory.parents:
            continue
        if any(part in PROTECTED_DIRS for part in directory.relative_to(root).parts):
            continue
        try:
            directory.rmdir()
        except OSError:
            pass
    return removed


if __name__ == "__main__":
    deleted = clean_generated_root()
    print(f"Removed {len(deleted)} generated public-root files; source folders and docs were preserved.")
