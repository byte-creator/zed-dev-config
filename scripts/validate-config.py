#!/usr/bin/env python3
"""Validate generated files and executable task/debug dependencies."""
import json
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
LANGUAGES = ("c-cpp", "rust", "go", "ts-js", "python", "java")
count = 0
for language in LANGUAGES:
    folder = ROOT / "templates" / language
    configs = {}
    for name in ("settings", "tasks", "debug"):
        path = folder / ".zed" / f"{name}.json"
        configs[name] = json.loads(path.read_text())
        assert "vscode-dev-config" not in path.read_text(), f"Old bundle reference: {path}"
        assert "${workspaceFolder}" not in path.read_text(), f"Untranslated variable: {path}"
        count += 1
    tasks = configs["tasks"]
    labels = {task["label"] for task in tasks}
    assert len(labels) == len(tasks), f"Duplicate task: {language}"
    for entry in configs["debug"]:
        assert entry["adapter"] and entry["label"]
        build = entry.get("build")
        if isinstance(build, str):
            assert build in labels, f"Missing build task: {language}: {build}"
    for lsp in configs["settings"]["lsp"].values():
        binary = lsp.get("binary", {}).get("path")
        if binary:
            assert Path(binary).is_file(), f"Missing language server; run setup.sh: {binary}"
ET.parse(ROOT / "templates/java/pom.xml")
print(f"Validated {count} Zed JSON files, debug build references and language server paths.")
