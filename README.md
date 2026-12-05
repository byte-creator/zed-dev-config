# Zed 多语言开发环境

**简体中文** · [English](README.en.md)

适用于 macOS、Windows 和 Linux 的六套 Zed 项目模板，包含 C/C++、Rust、Go、TypeScript/JavaScript、Python 和 Java 的语言服务、格式化、构建、测试和调试配置。每个模板使用项目内的 `.zed/`，可以独立打开或复制。

## 安装和打开

三端都需要 Zed、Python 3.10+（运行脚本）、Rustup 稳定工具链、当前稳定版 Go、Node.js 22+ 和 uv。C/C++ 预设需要 CMake 3.25+。Python 模板使用 3.12，首次同步时 uv 可下载这一版本。

| 平台 | 系统工具 |
| --- | --- |
| macOS | 先运行 `xcode-select --install` 并配置 Homebrew。脚本可通过 Homebrew 补齐 LLVM、JDK 21、Maven、CMake 和 Ninja。 |
| Linux | Ubuntu 24.04 和 Debian 13 可用 APT 补齐 LLVM、C/C++ 工具链、JDK 21、Maven、CMake 和 Ninja。其他发行版通过自己的包管理器安装，并将相应命令加入 `PATH`。 |
| Windows | 安装 WinGet 和 Maven 3.9，将 Maven 的 `bin` 加入 `PATH`。脚本可通过 WinGet 补齐 LLVM、JDK 21、CMake 和 Ninja。Windows x64 的 C/C++ 和 Go race detector 需要 MinGW-w64，在 MSYS2 UCRT64 终端运行 `pacman -S --needed mingw-w64-ucrt-x86_64-gcc`，再将安装目录中的 `ucrt64\bin` 加入 Windows 用户 `PATH`。Rust 的 MSVC 工具链需要 Visual Studio Build Tools 的 C++ 工作负载和 Windows SDK。 |

macOS 或 Linux：

```bash
bash scripts/setup.sh
bash scripts/open.sh
```

Windows PowerShell：

```powershell
py -3 scripts/dev.py setup
py -3 scripts/dev.py open
```

默认安装缺失的系统工具和 Rust/Go 配套工具，为当前用户安装字体，并准备六个模板。`setup --tools`、`setup --fonts`、`setup --projects` 可单独运行或组合使用。`setup python` 只准备 Python 项目并安装字体。`open rust` 只打开 Rust，`open config` 打开配置仓库。可以直接打开任意 `templates/` 下的项目，启动脚本会额外把探测到的工具、`.local/bin` 和缓存环境带入 Zed CLI。若 CLI 不在 `PATH`，可把 `ZED_BIN` 设为它的实际位置。Windows 上，如果已打开的 Zed 找不到新增工具，请退出后再从安装终端执行 `open`。

内置 JetBrains Mono 2.304（常规、粗体、斜体、粗斜体）。安装过程从仓库复制字体到当前用户的字体目录，Windows 同时注册字体。安装后可重启已打开的 Zed 以刷新字体列表。 [上游版本](https://github.com/JetBrains/JetBrainsMono/releases/tag/v2.304) · [SIL OFL 许可证](fonts/JetBrainsMono/OFL.txt)

## 编辑、调试和测试

第一次打开时，确认目录后信任项目，等待 Zed 下载语言服务器、调试适配器和扩展。可以在 Zed 扩展界面安装 Java、TOML 和 YAML，也可以在安装 TS/JS 模板的依赖后运行 `node scripts/enable-extensions.mjs`。这条命令将自动安装项合并进当前用户的 Zed 设置，保留现有注释和其他设置，并把已有设置备份到 `.local/backups/`。如果有多个候选设置文件，在命令末尾传入当前文件路径。

| 语言 | 编辑与构建 | 测试与调试 |
| --- | --- | --- |
| C17 / C++20 | clangd、clang-tidy、clang-format、Ninja、CMake 编译数据库 | CTest 和 CodeLLDB。选择与平台对应的调试项。ASan/UBSan 预设适用于 macOS 和 Linux。 |
| Rust 2024 | rust-analyzer、Clippy、rustfmt、Cargo | CodeLLDB 根据 Cargo 构建结果定位程序和测试。 |
| Go | gopls、gofumpt、导入整理、staticcheck | Delve、应用、包测试、race detector 和覆盖率。 |
| TS / JS | vtsls、工作区 TypeScript、ESLint、Prettier | Vitest、V8 覆盖率、Node 应用、当前 JS 或 Vitest 文件。 |
| Python 3.12 | Pyright strict、Ruff、uv 和项目 `.venv` | Debugpy 调试模块、文件或 pytest。先在 Zed 的工具链选择器中确认 `.venv`。 |
| Java 21 | Java 扩展、JDTLS、Eclipse 格式、Maven 和 Spotless | JUnit 5、Java 应用和远程 JVM（`localhost:5005`）。Java 21 用于项目构建，JDTLS 所需的 JDK 25 可由扩展下载。 |

命令面板的 `task: spawn` 用于运行任务，`debugger: start` 用于选择调试配置。启动当前 Vitest 文件的调试前，先打开对应测试文件。

## 创建独立项目

```bash
python3 scripts/new-project.py rust ../my-rust-app
python3 scripts/new-project.py python ../my-python-app
```

Windows 用 `py -3 scripts/new-project.py` 加相同参数。可选 `c-cpp`、`rust`、`go`、`ts-js`、`python`、`java`，目标目录必须尚未创建。复制出的项目包含源代码、项目规则、lockfile 及 `.zed` 配置。要独立运行，请确保工具在本机 `PATH` 中可用，例如在新 Go 项目中使用 `go install` 安装所需工具。

| 项目 | 第一次执行 |
| --- | --- |
| C/C++ | `cmake --preset debug` |
| Rust | `cargo build --locked` |
| Go | `go mod tidy` |
| TS/JS | `npm ci` |
| Python | `uv sync --locked` |
| Java | `mvn verify` |

## 检查和维护

```bash
bash scripts/doctor.sh
bash scripts/verify.sh
bash scripts/verify.sh python
python3 scripts/configure.py
```

Windows 对应使用 `py -3 scripts/dev.py doctor`、`py -3 scripts/dev.py verify [语言]` 和 `py -3 scripts/configure.py`。工具清单和编译、静态检查、测试报告位于 `.local/reports/`。编辑器内的补全、格式化和断点验收有单独步骤。 [编辑器验收清单](docs/editor-checklist.md) · [历史验收记录](docs/validation.md)

通用设置改 `config/settings.json`，语言服务器、任务和调试改 `scripts/configure.py`，扩展清单改 `config/extensions.json`。运行 `configure.py` 将设置同步到各个模板。也可用 `configure.py --language python --project ../my-python-app` 更新独立项目。移动含旧缓存的项目时，可在 C/C++ 项目中运行 `cmake --fresh --preset debug`。Python 的 `.venv` 可移除后用 `uv sync --locked` 重建。

[Zed 任务](https://zed.dev/docs/tasks) · [Zed 调试器](https://zed.dev/docs/debugger) · [Zed 语言配置](https://zed.dev/docs/configuring-languages)
