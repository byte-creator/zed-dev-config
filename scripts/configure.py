#!/usr/bin/env python3
"""Generate portable Zed project settings, tasks, and debug profiles."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from environment import ROOT

LANGUAGES = ("c-cpp", "rust", "go", "ts-js", "python", "java")


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(value, indent=2, ensure_ascii=False) + "\n"
    if not path.is_file() or path.read_text(encoding="utf-8") != content:
        path.write_text(content, encoding="utf-8")


def task(label: str, command: str, *args: str) -> dict:
    return {
        "label": label, "command": command, "args": args, "cwd": "$ZED_WORKTREE_ROOT",
        "use_new_terminal": False, "allow_concurrent_runs": False,
        "reveal": "always", "hide": "never", "save": "all",
    }


def base_settings() -> dict:
    return json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8"))


def project(language: str, folder: Path) -> None:
    settings = base_settings()
    settings["lsp"] = {}
    langs = settings["languages"]
    commands: list[tuple[str, ...]] = []
    debug: list[dict] = []

    def launch(label: str, adapter: str, **fields: object) -> None:
        debug.append({
            "label": label, "adapter": adapter, "request": "launch",
            "cwd": "$ZED_WORKTREE_ROOT", **fields,
        })

    if language == "c-cpp":
        settings["lsp"]["clangd"] = {"binary": {
            "arguments": [
                "--background-index", "--clang-tidy", "--completion-style=detailed",
                "--header-insertion=iwyu",
            ],
        }}
        for name in ("C", "C++"):
            langs[name] = {"formatter": "language_server", "debuggers": ["CodeLLDB"]}
        commands = [
            ("CMake: configure", "cmake", "--preset", "debug"),
            ("CMake: build", "cmake", "--workflow", "--preset", "debug-build"),
            ("CMake: test", "cmake", "--workflow", "--preset", "debug-test"),
            ("CMake: sanitizer test (macOS/Linux)", "cmake", "--workflow", "--preset", "asan-test"),
        ]
        for label, binary in (("app", "app"), ("test", "arithmetic_test")):
            for platform, suffix in (("macOS/Linux", ""), ("Windows", ".exe")):
                launch(f"C/C++: debug {label} ({platform})", "CodeLLDB",
                       program=f"$ZED_WORKTREE_ROOT/build/debug/{binary}{suffix}", build="CMake: build")
    elif language == "rust":
        settings["lsp"]["rust-analyzer"] = {
            "initialization_options": {
                "check": {"command": "clippy"},
                "cargo": {"allTargets": True, "features": "all", "buildScripts": {"enable": True}},
                "procMacro": {"enable": True},
                "inlayHints": {"bindingModeHints": {"enable": True}},
            },
        }
        langs["Rust"] = {"formatter": "language_server", "debuggers": ["CodeLLDB"]}
        commands = [
            ("Rust: build", "cargo", "build", "--locked"),
            ("Rust: clippy", "cargo", "clippy", "--all-targets", "--all-features", "--locked", "--", "-D", "warnings"),
            ("Rust: test", "cargo", "test", "--locked"),
            ("Rust: format", "cargo", "fmt", "--all"),
        ]
        for label, args in (("app", ["build", "--locked"]), ("tests", ["test", "--locked", "--no-run"])):
            launch(f"Rust: debug {label}", "CodeLLDB", sourceLanguages=["rust"],
                   build={"command": "cargo", "args": args, "cwd": "$ZED_WORKTREE_ROOT"})
    elif language == "go":
        settings["lsp"]["gopls"] = {
            "initialization_options": {
                "gofumpt": True, "staticcheck": True, "analyses": {"unusedparams": True},
                "hints": {"assignVariableTypes": True, "compositeLiteralFields": True,
                          "constantValues": True, "parameterNames": True, "rangeVariableTypes": True},
            },
        }
        langs["Go"] = {
            "hard_tabs": True, "formatter": "language_server",
            "code_actions_on_format": {"source.organizeImports": True},
        }
        commands = [
            ("Go: build", "go", "build", "-o", "build/", "."),
            ("Go: test", "go", "test", "-race", "-cover", "./..."),
            ("Go: vet", "go", "vet", "./..."),
            ("Go: staticcheck", "staticcheck", "./..."),
            ("Go: coverage", "go", "test", "-race", "-coverprofile=coverage.out", "./..."),
            ("Go: coverage report", "go", "tool", "cover", "-func=coverage.out"),
        ]
        launch("Go: debug app", "Delve", mode="debug", program="$ZED_WORKTREE_ROOT")
        launch("Go: debug package tests", "Delve", mode="test", program="$ZED_WORKTREE_ROOT")
    elif language == "ts-js":
        hints = {"parameterNames": {"enabled": "literals"}, "variableTypes": {"enabled": True}}
        settings["lsp"]["vtsls"] = {"settings": {
            "vtsls": {"autoUseWorkspaceTsdk": True},
            "typescript": {"preferences": {"importModuleSpecifier": "relative"}, "inlayHints": hints,
                           "updateImportsOnFileMove": {"enabled": "always"}},
            "javascript": {"preferences": {"importModuleSpecifier": "relative"}, "inlayHints": hints,
                           "updateImportsOnFileMove": {"enabled": "always"}},
        }}
        settings["lsp"]["eslint"] = {"settings": {
            "useFlatConfig": True, "workingDirectory": {"mode": "auto"},
        }}
        for name in ("TypeScript", "TSX", "JavaScript"):
            langs[name] = {
                "tab_size": 2, "language_servers": ["vtsls", "eslint"],
                "formatter": [{"code_action": "source.fixAll.eslint"}, "prettier"],
                "code_actions_on_format": {"source.organizeImports": True},
            }
        commands = [
            ("TS/JS: build", "node", "--run", "build"), ("TS/JS: typecheck", "node", "--run", "typecheck"),
            ("TS/JS: lint", "node", "--run", "lint"), ("TS/JS: test", "node", "--run", "test"),
            ("TS/JS: coverage", "node", "--run", "test:coverage"),
            ("TS/JS: format", "node", "--run", "format"),
        ]
        common = {"type": "node", "skipFiles": ["<node_internals>/**"],
                  "console": "integratedTerminal", "runtimeExecutable": "node"}
        launch("TS/JS: debug app", "JavaScript", **common,
               program="$ZED_WORKTREE_ROOT/build/main.js", build="TS/JS: build",
               outFiles=["$ZED_WORKTREE_ROOT/build/**/*.js"], sourceMaps=True)
        launch("TS/JS: debug current Vitest file", "JavaScript", **common,
               program="$ZED_WORKTREE_ROOT/node_modules/vitest/vitest.mjs",
               args=["run", "$ZED_RELATIVE_FILE", "--no-file-parallelism"],
               autoAttachChildProcesses=True)
        launch("JS: debug current file", "JavaScript", **common, program="$ZED_FILE")
    elif language == "python":
        langs["Python"] = {
            "language_servers": ["pyright", "ruff"], "tab_size": 4,
            "formatter": {"language_server": {"name": "ruff"}},
            "code_actions_on_format": {"source.fixAll.ruff": True, "source.organizeImports.ruff": True},
        }
        settings["lsp"]["pyright"] = {"settings": {"python": {
            "analysis": {"typeCheckingMode": "strict", "autoImportCompletions": True,
                         "diagnosticMode": "workspace"},
        }}}
        commands = [
            ("Python: sync", "uv", "sync", "--locked"), ("Python: run", "uv", "run", "--locked", "-m", "python_starter"),
            ("Python: test", "uv", "run", "--locked", "pytest"), ("Python: lint", "uv", "run", "--locked", "ruff", "check", "."),
            ("Python: typecheck", "uv", "run", "--locked", "pyright"),
            ("Python: fix lint", "uv", "run", "--locked", "ruff", "check", "--fix", "."),
            ("Python: format", "uv", "run", "--locked", "ruff", "format", "."),
        ]
        common = {"console": "integratedTerminal", "justMyCode": True}
        launch("Python: debug module", "Debugpy", **common, module="python_starter", build="Python: sync")
        launch("Python: debug current file", "Debugpy", **common, program="$ZED_FILE")
        launch("Python: debug pytest", "Debugpy", **{**common, "justMyCode": False},
               module="pytest", args=["tests", "-s"])
    elif language == "java":
        langs["Java"] = {
            "language_servers": ["jdtls"], "formatter": "language_server",
            "prettier": {"allowed": False},
            "code_actions_on_format": {"source.organizeImports": True},
        }
        settings["lsp"]["jdtls"] = {"settings": {
            "jdk_auto_download": True,
            "initialization_options": {"settings": {"java": {
                "configuration": {"updateBuildConfiguration": "automatic"},
                "import": {"maven": {"enabled": True}, "gradle": {"enabled": True}},
                "autobuild": {"enabled": True},
                "inlayHints": {"parameterNames": {"enabled": "literals"}},
                "format": {"enabled": True, "settings": {
                    "url": "${workspace}/config/eclipse-formatter.xml", "profile": "Polyglot",
                }},
            }}},
        }}
        commands = [
            ("Java: build", "mvn", "-B", "-ntp", "-DskipTests", "package"),
            ("Java: test", "mvn", "-B", "-ntp", "test"), ("Java: verify", "mvn", "-B", "-ntp", "verify"),
            ("Java: format", "mvn", "-B", "-ntp", "spotless:apply"),
        ]
        launch("Java: debug app", "Java", mainClass="dev.polyglot.App",
               projectName="java-starter", build="Java: build", console="integratedTerminal")
        launch("Java: attach remote JVM", "Java", request="attach", hostName="localhost", port=5005)

    write_json(folder / ".zed/settings.json", settings)
    write_json(folder / ".zed/tasks.json", [task(*command) for command in commands])
    write_json(folder / ".zed/debug.json", debug)


def generate() -> None:
    for language in LANGUAGES:
        project(language, ROOT / "templates" / language)
    write_json(ROOT / ".zed/settings.json", base_settings())
    write_json(ROOT / ".zed/tasks.json", [
        task("Environment: verify all", "uv", "run", "--no-project", "python", "scripts/dev.py", "verify"),
        task("Environment: doctor", "uv", "run", "--no-project", "python", "scripts/dev.py", "doctor"),
    ])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path)
    parser.add_argument("--language", choices=LANGUAGES)
    args = parser.parse_args()
    if bool(args.project) != bool(args.language):
        parser.error("--project and --language must be supplied together")
    if args.project:
        folder = args.project.resolve()
        if not folder.is_dir():
            parser.error(f"Project directory does not exist: {folder}")
        project(args.language, folder)
        print(f"Configured {args.language}: {folder}")
    else:
        generate()
        print(f"Generated six Zed projects in {ROOT}")


if __name__ == "__main__":
    main()
