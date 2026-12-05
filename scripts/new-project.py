#!/usr/bin/env python3
"""Copy a standalone Zed template without dependencies or build outputs."""
import argparse
from pathlib import Path
import shutil

from configure import LANGUAGES, project
from environment import ROOT


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=LANGUAGES)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    source = ROOT / "templates" / args.language
    target = args.destination.expanduser().resolve()
    if target.exists():
        parser.error("Destination already exists; choose a new path.")
    if target.is_relative_to(source):
        parser.error("Choose a destination outside the source template.")
    ignore = shutil.ignore_patterns(
        ".local", ".venv", "node_modules", "build", "target", "__pycache__", ".pytest_cache",
        ".ruff_cache", "*.egg-info", "coverage", "coverage.out", ".coverage", "repository", ".zed", ".DS_Store",
    )
    shutil.copytree(source, target, ignore=ignore)
    shutil.copy2(ROOT / ".gitignore", target / ".gitignore")
    project(args.language, target)
    print(f"Created: {target}")


if __name__ == "__main__":
    main()
