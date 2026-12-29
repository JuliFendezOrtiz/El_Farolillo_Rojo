#!/usr/bin/env python3
"""Build the grouped source folders into the URL-compatible static site in dist/."""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[2]
DIST = ROOT / "dist"
PAGES = ROOT / "Pages"
ARTICLES = ROOT / "Articles"
ASSETS = ROOT / "Assets"
FUNCTIONAL = ROOT / "Functional folders"


def require(path: Path) -> None:
    if not path.exists():
        raise FileNotFoundError(f"Required source path is missing: {path.relative_to(ROOT)}")


def copy_tree(source: Path, destination: Path) -> None:
    require(source)
    shutil.copytree(source, destination, dirs_exist_ok=True)


def main() -> None:
    for source in (PAGES, ARTICLES, ASSETS, FUNCTIONAL / "content", FUNCTIONAL / "data", FUNCTIONAL / "frontend"):
        require(source)
    require(PAGES / "index.html")
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)

    # Keep the existing public URL layout while storing source in grouped folders.
    copy_tree(PAGES, DIST)
    copy_tree(ARTICLES, DIST / "noticias")
    copy_tree(ASSETS, DIST / "assets")
    copy_tree(FUNCTIONAL / "content", DIST / "content")
    copy_tree(FUNCTIONAL / "data", DIST / "data")
    for filename in ("app.js", "styles.css", "article.css"):
        source = FUNCTIONAL / "frontend" / filename
        require(source)
        shutil.copy2(source, DIST / filename)

    (DIST / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Built static site: {DIST} ({sum(1 for p in DIST.rglob('*') if p.is_file())} files)")


if __name__ == "__main__":
    main()
