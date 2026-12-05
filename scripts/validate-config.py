#!/usr/bin/env python3
"""Validate portable Zed files and task references."""
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from configure import LANGUAGES
from environment import ROOT

MACHINE_PATH = re.compile(r"(?:^|[=,])(?:file:/|[A-Za-z]:[/\\]|\\\\|/(?!/))", re.IGNORECASE)


def check_paths(value: object, path: Path) -> None:
    if isinstance(value, str):
        assert not MACHINE_PATH.search(value), f"Absolute path in {path}: {value}"
        assert "${workspaceFolder}" not in value, f"VS Code variable in {path}: {value}"
    elif isinstance(value, dict):
        for item in value.values():
            check_paths(item, path)
    elif isinstance(value, list):
        for item in value:
            check_paths(item, path)


def read(path: Path):
    value = json.loads(path.read_text(encoding="utf-8"))
    check_paths(value, path.relative_to(ROOT))
    return value


def main() -> None:
    read(ROOT / "config/settings.json")
    read(ROOT / "config/extensions.json")
    read(ROOT / "templates/c-cpp/CMakePresets.json")
    read(ROOT / ".zed/settings.json")
    read(ROOT / ".zed/tasks.json")
    for language in LANGUAGES:
        folder = ROOT / "templates" / language / ".zed"
        read(folder / "settings.json")
        tasks = read(folder / "tasks.json")
        labels = {task["label"] for task in tasks}
        assert len(labels) == len(tasks), f"Duplicate task: {language}"
        for entry in read(folder / "debug.json"):
            assert entry["adapter"] and entry["label"]
            build = entry.get("build")
            if isinstance(build, str):
                assert build in labels, f"Missing build task: {language}: {build}"
    ET.parse(ROOT / "templates/java/pom.xml")
    print(f"Validated portable Zed configuration and debug tasks for {len(LANGUAGES)} projects.")


if __name__ == "__main__":
    main()
