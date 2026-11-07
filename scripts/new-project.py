#!/usr/bin/env python3
"""Copy a clean project and regenerate its absolute paths."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser()
parser.add_argument("language", choices=("c-cpp", "rust", "go", "ts-js", "python", "java"))
parser.add_argument("destination", type=Path)
args = parser.parse_args()
target = args.destination.expanduser().resolve()
if target.exists():
    parser.error("Destination already exists; choose an empty, new path.")
ignore = shutil.ignore_patterns(
    ".venv", "node_modules", "build", "target", "__pycache__", ".pytest_cache",
    ".ruff_cache", "*.egg-info", "coverage", ".coverage", "repository", ".zed",
)
shutil.copytree(ROOT / "templates" / args.language, target, ignore=ignore)
shutil.copy2(ROOT / ".gitignore", target / ".gitignore")
subprocess.run([
    sys.executable, str(ROOT / "scripts/configure.py"),
    "--language", args.language, "--project", str(target),
], check=True)
print(f"Created: {target}")
print("Prepare dependencies using the language's package manager before opening Zed.")
print(f"Shared tools and caches belong to: {ROOT / '.local'}")
