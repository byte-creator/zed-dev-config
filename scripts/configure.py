#!/usr/bin/env python3
"""Generate Zed project settings, tasks and debug profiles for this machine."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent.parent
LOCAL = ROOT / ".local"
LANGUAGES = ("c-cpp", "rust", "go", "ts-js", "python", "java")


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def brew_prefix(formula: str) -> Path | None:
    if not shutil.which("brew"):
        return None
    result = subprocess.run(["brew", "--prefix", formula], capture_output=True, text=True)
    path = Path(result.stdout.strip()) if result.returncode == 0 else None
    return path if path and path.exists() else None


def machine_environment() -> tuple[dict[str, str], Path, Path]:
    llvm = brew_prefix("llvm")
    jdk = brew_prefix("openjdk@21")
    java = jdk / "libexec/openjdk.jdk/Contents/Home" if jdk else None
    if not java or not (java / "bin/javac").exists():
        raise SystemExit("JDK 21 missing: brew install openjdk@21")
    if not llvm:
        raise SystemExit("LLVM missing: brew install llvm")
    paths = [str(java / "bin"), str(LOCAL / "bin"), str(llvm / "bin")]
    for name in ("cargo", "go", "node", "mvn", "uv"):
        binary = shutil.which(name)
        if not binary:
            raise SystemExit(f"Required tool missing: {name}")
        paths.append(str(Path(binary).parent))
    paths.extend(os.environ.get("PATH", "/usr/bin:/bin").split(":"))
    # Regeneration after moving this bundle must not preserve stale bundle paths.
    paths = [p for p in paths if not (
        ("/vscode-dev-config/" in p or "/zed-dev-config/" in p)
        and p != str(LOCAL / "bin")
    )]
    env = {
        "PATH": ":".join(dict.fromkeys(paths)),
        "JAVA_HOME": str(java),
        "GOPATH": str(LOCAL / "go"),
        "GOCACHE": str(LOCAL / "cache/go-build"),
        "STATICCHECK_CACHE": str(LOCAL / "cache/staticcheck"),
        "UV_CACHE_DIR": str(LOCAL / "cache/uv"),
        "npm_config_cache": str(LOCAL / "cache/npm"),
        "UV_PYTHON_DOWNLOADS": "never",
    }
    return env, llvm, java


def task(label: str, command: str, env: dict[str, str]) -> dict:
    return {
        "label": label, "command": command, "cwd": "$ZED_WORKTREE_ROOT",
        "env": env, "use_new_terminal": False, "allow_concurrent_runs": False,
        "reveal": "always", "hide": "never", "save": "all",
    }


def project(language: str, folder: Path, env: dict[str, str], llvm: Path, java: Path) -> None:
    settings = json.loads((ROOT / "config/settings.json").read_text())
    settings["terminal"] = {"env": env}
    settings["lsp"] = {}
    langs = settings["languages"]
    commands: list[tuple[str, str]] = []
    debug: list[dict] = []

    def launch(label: str, adapter: str, **fields: object) -> None:
        debug.append({
            "label": label, "adapter": adapter, "request": "launch",
            "cwd": "$ZED_WORKTREE_ROOT", "env": env, **fields,
        })

    if language == "c-cpp":
        settings["lsp"]["clangd"] = {"binary": {
            "path": str(llvm / "bin/clangd"),
            "arguments": [
                "--background-index", "--clang-tidy", "--completion-style=detailed",
                "--header-insertion=iwyu", f"--compile-commands-dir={folder}/build/debug",
                "--query-driver=/usr/bin/clang,/usr/bin/clang++,/Applications/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/bin/clang*",
            ], "env": env,
        }}
        for name in ("C", "C++"):
            langs[name] = {"formatter": "language_server", "debuggers": ["CodeLLDB"]}
        commands = [
            ("CMake: configure", "cmake --preset debug"),
            ("CMake: build", "cmake --preset debug && cmake --build --preset debug"),
            ("CMake: test", "cmake --preset debug && cmake --build --preset debug && ctest --preset debug"),
            ("CMake: sanitizer test", "cmake --preset asan && cmake --build --preset asan && ctest --preset asan"),
        ]
        for label, binary in (("app", "app"), ("test", "arithmetic_test")):
            launch(f"C/C++: debug {label}", "CodeLLDB",
                   program=f"$ZED_WORKTREE_ROOT/build/debug/{binary}", build="CMake: build")
    elif language == "rust":
        settings["lsp"]["rust-analyzer"] = {
            "binary": {"env": env},
            "initialization_options": {
                "check": {"command": "clippy"},
                "cargo": {"allTargets": True, "features": "all", "buildScripts": {"enable": True}},
                "procMacro": {"enable": True},
                "inlayHints": {"bindingModeHints": {"enable": True}},
            },
        }
        langs["Rust"] = {"formatter": "language_server", "debuggers": ["CodeLLDB"]}
        commands = [
            ("Rust: build", "cargo build --locked"),
            ("Rust: clippy", "cargo clippy --all-targets --all-features --locked -- -D warnings"),
            ("Rust: test", "cargo test --locked"),
            ("Rust: format", "cargo fmt --all"),
        ]
        for label, args in (("app", ["build", "--locked"]), ("tests", ["test", "--locked", "--no-run"])):
            launch(f"Rust: debug {label}", "CodeLLDB", sourceLanguages=["rust"],
                   build={"command": "cargo", "args": args, "cwd": "$ZED_WORKTREE_ROOT", "env": env})
    elif language == "go":
        settings["lsp"]["gopls"] = {
            "binary": {"path": str(LOCAL / "bin/gopls"), "env": env},
            "initialization_options": {
                "gofumpt": True, "staticcheck": True, "analyses": {"unusedparams": True},
                "hints": {"assignVariableTypes": True, "compositeLiteralFields": True,
                          "constantValues": True, "parameterNames": True, "rangeVariableTypes": True},
            },
        }
        settings["dap"] = {"Delve": {"binary": str(LOCAL / "bin/dlv")}}
        langs["Go"] = {
            "hard_tabs": True, "formatter": "language_server",
            "code_actions_on_format": {"source.organizeImports": True},
        }
        commands = [
            ("Go: build", "go build -o build/app ."),
            ("Go: test", "go test -race -cover ./..."),
            ("Go: vet", "go vet ./..."),
            ("Go: staticcheck", "staticcheck ./..."),
            ("Go: coverage", "mkdir -p build && go test -race -coverprofile=build/coverage.out ./... && go tool cover -func=build/coverage.out"),
        ]
        launch("Go: debug app", "Delve", mode="debug", program="$ZED_WORKTREE_ROOT")
        launch("Go: debug package tests", "Delve", mode="test", program="$ZED_WORKTREE_ROOT")
    elif language == "ts-js":
        hints = {"parameterNames": {"enabled": "literals"}, "variableTypes": {"enabled": True}}
        settings["lsp"]["vtsls"] = {"settings": {
            "vtsls": {"autoUseWorkspaceTsdk": True},
            "typescript": {"tsdk": str(folder / "node_modules/typescript/lib"),
                           "preferences": {"importModuleSpecifier": "relative"}, "inlayHints": hints,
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
            ("TS/JS: build", "npm run build"), ("TS/JS: typecheck", "npm run typecheck"),
            ("TS/JS: lint", "npm run lint"), ("TS/JS: test", "npm test"),
            ("TS/JS: coverage", "npm run test:coverage"),
            ("TS/JS: format", "npm run format"),
        ]
        common = {"type": "node", "skipFiles": ["<node_internals>/**"],
                  "console": "integratedTerminal", "runtimeExecutable": shutil.which("node")}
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
        settings["lsp"]["pyright"] = {
            "binary": {"path": str(folder / ".venv/bin/pyright-langserver"),
                       "arguments": ["--stdio"], "env": env},
            "settings": {"python": {
                "pythonPath": str(folder / ".venv/bin/python"),
                "analysis": {"typeCheckingMode": "strict", "autoImportCompletions": True,
                             "diagnosticMode": "workspace", "extraPaths": [str(folder / "src")]},
            }},
        }
        settings["lsp"]["ruff"] = {"binary": {
            "path": str(folder / ".venv/bin/ruff"), "arguments": ["server"], "env": env,
        }}
        commands = [
            ("Python: sync", "uv sync --locked"), ("Python: run", "uv run --locked -m python_starter"),
            ("Python: test", "uv run --locked pytest"), ("Python: lint", "uv run --locked ruff check ."),
            ("Python: typecheck", "uv run --locked pyright"),
            ("Python: format", "uv run --locked ruff check --fix . && uv run --locked ruff format ."),
        ]
        common = {"python": "$ZED_WORKTREE_ROOT/.venv/bin/python",
                  "console": "integratedTerminal", "justMyCode": True}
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
            "java_home": str(java),
            "initialization_options": {"settings": {"java": {
                "configuration": {"updateBuildConfiguration": "automatic", "runtimes": [
                    {"name": "JavaSE-21", "path": str(java), "default": True},
                ]},
                "import": {"maven": {"enabled": True}, "gradle": {"enabled": True, "java": {"home": str(java)}}},
                "autobuild": {"enabled": True},
                "inlayHints": {"parameterNames": {"enabled": "literals"}},
                "format": {"enabled": True, "settings": {
                    "url": (folder / "config/eclipse-formatter.xml").as_uri(), "profile": "Polyglot",
                }},
            }}},
        }}
        commands = [
            ("Java: build", "mvn -B -ntp -DskipTests package"),
            ("Java: test", "mvn -B -ntp test"), ("Java: verify", "mvn -B -ntp verify"),
            ("Java: format", "mvn -B -ntp spotless:apply"),
        ]
        launch("Java: debug app", "Java", mainClass="dev.polyglot.App",
               projectName="java-starter", build="Java: build", console="integratedTerminal")
        launch("Java: attach remote JVM", "Java", request="attach", hostName="localhost", port=5005)

    write_json(folder / ".zed/settings.json", settings)
    write_json(folder / ".zed/tasks.json", [task(label, command, env) for label, command in commands])
    write_json(folder / ".zed/debug.json", debug)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path)
    parser.add_argument("--language", choices=LANGUAGES)
    args = parser.parse_args()
    if bool(args.project) != bool(args.language):
        parser.error("--project and --language must be supplied together")
    env, llvm, java = machine_environment()
    LOCAL.mkdir(exist_ok=True)
    write_json(LOCAL / "environment.json", env)
    (LOCAL / "env.sh").write_text(
        "# Generated by scripts/configure.py\n" +
        "\n".join(f"export {key}={shlex.quote(value)}" for key, value in env.items()) + "\n"
    )
    if args.project:
        project(args.language, args.project.resolve(), env, llvm, java)
        print(f"Configured {args.language}: {args.project.resolve()}")
        return
    for language in LANGUAGES:
        project(language, ROOT / "templates" / language, env, llvm, java)
    root_settings = json.loads((ROOT / "config/settings.json").read_text())
    root_settings["terminal"] = {"env": env}
    write_json(ROOT / ".zed/settings.json", root_settings)
    write_json(ROOT / ".zed/tasks.json", [
        task("Environment: verify all", "bash scripts/verify.sh", env),
        task("Environment: doctor", "bash scripts/doctor.sh", env),
    ])
    print(f"Generated six Zed projects in {ROOT}")


if __name__ == "__main__":
    main()
