# Zed Polyglot Development Environment

[简体中文](README.md) · **English**

Six Zed project templates for macOS, Windows, and Linux, covering C/C++, Rust, Go, TypeScript/JavaScript, Python, and Java. Each template includes language services, formatting, builds, tests, and debugging in its own `.zed/` directory and can be opened or copied independently.

## Install and open

All platforms need Zed, Python 3.10+ for the scripts, a stable Rust toolchain through Rustup, the current stable Go release, Node.js 22+, and uv. The C/C++ presets require CMake 3.25+. The Python template pins Python 3.12, which uv can download during its first sync.

| Platform | System tools |
| --- | --- |
| macOS | Run `xcode-select --install` and set up Homebrew first. Setup can use Homebrew to install LLVM, JDK 21, Maven, CMake, and Ninja. |
| Linux | On Ubuntu 24.04 and Debian 13, setup can use APT to install LLVM, a C/C++ toolchain, JDK 21, Maven, CMake, and Ninja. On other distributions, install these with your package manager and put the commands on `PATH`. |
| Windows | Install WinGet and Maven 3.9 and add Maven's `bin` to `PATH`. Setup can use WinGet for LLVM, JDK 21, CMake, and Ninja. On Windows x64, C/C++ and the Go race detector need MinGW-w64. In the MSYS2 UCRT64 shell, run `pacman -S --needed mingw-w64-ucrt-x86_64-gcc` and add that installation's `ucrt64\bin` to your Windows user `PATH`. The Rust MSVC toolchain needs the Visual Studio Build Tools C++ workload and a Windows SDK. |

On macOS or Linux:

```bash
bash scripts/setup.sh
bash scripts/open.sh
```

On Windows, in PowerShell:

```powershell
py -3 scripts/dev.py setup
py -3 scripts/dev.py open
```

Setup installs missing system and Rust/Go tools, installs fonts for the current user, and prepares all six projects. Run `setup --tools`, `setup --fonts`, or `setup --projects` individually or in combination. `setup python` prepares the Python template and installs the fonts. `open rust` opens only Rust and `open config` opens the configuration repository. You can also open any project under `templates/` directly. The launch script gives the Zed CLI the discovered tools, `.local/bin`, and cache environment. If the CLI is unavailable on `PATH`, set `ZED_BIN` to its location. On Windows, if an existing Zed session cannot see newly installed tools, quit it and run `open` from the setup terminal.

JetBrains Mono 2.304 is bundled in Regular, Bold, Italic, and Bold Italic. Setup copies the fonts into the current user's font directory and registers them on Windows. Restart an open Zed session to refresh its font list. [Upstream release](https://github.com/JetBrains/JetBrainsMono/releases/tag/v2.304) · [SIL OFL license](fonts/JetBrainsMono/OFL.txt)

## Edit, debug, and test

On first launch, confirm the paths before trusting the projects. Zed may need network access to install language servers, debug adapters, and extensions. Install Java, TOML, and YAML in Zed's Extensions view or run `node scripts/enable-extensions.mjs` after installing the TS/JS template dependencies. The command merges the auto-install entries into your Zed settings, preserves other settings and comments, and backs up an existing file under `.local/backups/`. If several settings files are found, pass the active file's path as an argument.

| Language | Editing and builds | Testing and debugging |
| --- | --- | --- |
| C17 / C++20 | clangd, clang-tidy, clang-format, Ninja, and a CMake compilation database | CTest and CodeLLDB. Choose the debug entry for your platform. ASan/UBSan presets are available on macOS and Linux. |
| Rust 2024 | rust-analyzer, Clippy, rustfmt, and Cargo | CodeLLDB discovers programs and tests from Cargo output. |
| Go | gopls, gofumpt, import organization, and staticcheck | Delve, app and package tests, race detection, and coverage. |
| TS / JS | vtsls, workspace TypeScript, ESLint, and Prettier | Vitest, V8 coverage, and debugging for a Node app, the current JS file, or the current Vitest file. |
| Python 3.12 | Pyright strict mode, Ruff, uv, and a project `.venv` | Debugpy for modules, files, and pytest. Confirm `.venv` in Zed's toolchain selector first. |
| Java 21 | Java extension, JDTLS, Eclipse formatting, Maven, and Spotless | JUnit 5, Java applications, and remote JVM attach (`localhost:5005`). The Maven project targets Java 21. The extension can download the JDK 25 that JDTLS requires. |

Use `task: spawn` in the command palette to run tasks and `debugger: start` to pick a debug configuration. Open a Vitest test file before launching the debug configuration for the current test.

## Create a standalone project

```bash
python3 scripts/new-project.py rust ../my-rust-app
python3 scripts/new-project.py python ../my-python-app
```

On Windows, use `py -3 scripts/new-project.py` with the same arguments. Choose `c-cpp`, `rust`, `go`, `ts-js`, `python`, or `java` and a destination that does not exist yet. The copy includes source code, project rules, lockfiles, and `.zed` configuration. Make the required tools available on `PATH` when opening it independently. For example, use `go install` for the Go tools you need in a new project.

| Project | First command |
| --- | --- |
| C/C++ | `cmake --preset debug` |
| Rust | `cargo build --locked` |
| Go | `go mod tidy` |
| TS/JS | `npm ci` |
| Python | `uv sync --locked` |
| Java | `mvn verify` |

## Verify and maintain

```bash
bash scripts/doctor.sh
bash scripts/verify.sh
bash scripts/verify.sh python
python3 scripts/configure.py
```

On Windows, use `py -3 scripts/dev.py doctor`, `py -3 scripts/dev.py verify [language]`, and `py -3 scripts/configure.py`. Tool inventories and build, static analysis, and test reports are written under `.local/reports/`. Editor completion, formatting, and breakpoints have separate acceptance steps. [Editor checklist](docs/editor-checklist.en.md) · [Historical validation record](docs/validation.en.md)

Edit `config/settings.json` for common settings, `scripts/configure.py` for language servers, tasks, and debug profiles, and `config/extensions.json` for extensions. Run `configure.py` to update the templates. To refresh a standalone copy, use `configure.py --language python --project ../my-python-app`. After moving an initialized checkout, use `cmake --fresh --preset debug` in the C/C++ project to refresh its cache. You can remove and recreate Python's `.venv` with `uv sync --locked`.

[Zed tasks](https://zed.dev/docs/tasks) · [Zed debugger](https://zed.dev/docs/debugger) · [Zed language configuration](https://zed.dev/docs/configuring-languages)
