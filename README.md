# Zed 多语言开发环境

本配置从原有 VS Code 六语言模板迁移而来，面向当前 macOS Apple Silicon 机器。
使用 Zed 原生 `.zed/settings.json`、`.zed/tasks.json` 和 `.zed/debug.json`。
原有 VS Code 配置独立保留；本目录不依赖它的工具或缓存。

## 打开

```bash
cd ~/Documents/zed-dev-config
bash scripts/open.sh          # 六个项目根目录在一个新工作区中打开
bash scripts/open.sh rust     # 单独打开一种语言
bash scripts/open.sh config   # 查看配置包和文档
```

日常开发请用 `open.sh` 或直接打开 `templates` 中的某个项目，
让工作区根目录与 CMake、Cargo、Go、Node、Python、Maven 的项目根一致。
`config` 模式用于维护配置，不作为六语言运行入口。

Zed 首次询问是否信任这些项目时，请检查路径并自行确认。
第一次打开源文件时，语言服务器、Java 扩展和调试适配器可能需要联网下载和索引。

## 已配置

| 语言 | 编辑器 | 构建与测试 | 调试 |
| --- | --- | --- | --- |
| C17 / C++20 | Homebrew clangd、clang-tidy、clang-format、真实编译数据库 | CMake Presets、Ninja、CTest、ASan/UBSan | CodeLLDB；应用与测试 |
| Rust 2024 | rust-analyzer、Clippy、rustfmt、过程宏、内联提示 | Cargo locked 构建、测试 | CodeLLDB；由 Cargo 构建结果定位程序和测试 |
| Go | gopls、导入整理、gofumpt、staticcheck | build、vet、race 测试、覆盖率 | Delve；应用与包测试 |
| TS / JS | vtsls + 工作区 TypeScript、ESLint、Prettier | 类型检查、构建、Vitest、覆盖率 | Node 应用、当前 JS 文件、当前 Vitest 文件 |
| Python 3.12 | Pyright strict + Ruff；项目 `.venv` | uv locked、pytest、类型与格式检查 | debugpy；模块、当前文件、pytest |
| Java 21 | Java 扩展/JDTLS、自动导入、Eclipse 格式化 | Maven、JUnit 5、Spotless | Java 应用、远程 JVM |

命令面板中搜索 `task: spawn` 运行任务，搜索 `debugger: start` 选择调试配置。
保存文件执行格式化；TS/JS 执行 ESLint 修复，Python 执行 Ruff 修复和导入整理。
`scripts/verify.sh` 只检查，不自动修复源码。

## 初始化与验收

```bash
bash scripts/setup.sh             # 初始化六个模板的依赖，不升级 lockfile
node scripts/enable-extensions.mjs # 开启 java / toml / yaml 扩展自动安装
bash scripts/doctor.sh            # 工具路径、版本、生成配置检查
bash scripts/verify.sh            # 六类语言的真实编译、检查与测试
bash scripts/verify.sh python     # 可指定一种语言
```

扩展脚本只合并用户设置里的 `auto_install_extensions`，保留其他设置及注释，
并将原文件备份到 `.local/backups/`。Zed 负责下载和安装扩展。
如果检测到多个可能的设置文件，脚本要求显式传入当前活动文件路径。
字体、颜色主题和现有全局快捷键保留；项目指定 JetBrains Mono 字体。
如需 JetBrains 键位，可在 Zed 设置中选择其内置 JetBrains 基础键位。

现有机器需提供 Homebrew LLVM、JDK 21、Maven、Xcode 命令行工具、
Rust、Go、Node.js、uv 和 Python 3.12。本包已带当前机器使用的
gopls、dlv、goimports、staticcheck，放在 `.local/bin`。
这些工具为 macOS Apple Silicon 二进制，换架构需要重新安装。
`.local` 不纳入版本控制；从 Git 重新获取配置时也需要重新安装这些工具。

验收报告位于 `.local/reports/`。命令行验收通过并不代表所有 Zed 界面功能已验证；
编辑器验收步骤见 `docs/editor-checklist.md`。

## 创建自己的项目

```bash
python3 scripts/new-project.py rust ~/Documents/my-rust-app
python3 scripts/new-project.py c-cpp ~/Documents/my-cpp-app
python3 scripts/new-project.py go ~/Documents/my-go-app
python3 scripts/new-project.py ts-js ~/Documents/my-node-app
python3 scripts/new-project.py python ~/Documents/my-python-app
python3 scripts/new-project.py java ~/Documents/my-java-app
```

目标目录必须不存在。脚本复制源码、项目规则和 lockfile，跳过虚拟环境、
依赖与构建产物，再为目标位置生成 `.zed` 配置。
新项目仍共享本包 `.local` 中的工具和缓存；请保留本配置目录。

新项目首次执行：

| 语言 | 命令 |
| --- | --- |
| C/C++ | `cmake --preset debug` |
| Rust | `cargo build --locked` |
| Go | `go mod tidy` |
| TS/JS | `npm ci` |
| Python | `uv sync --locked` |
| Java | `mvn verify` |

Go 应修改 `go.mod` 中的模块路径；Java 应修改 Maven 坐标、包名和调试配置中的主类；
TS/JS 与 Rust 应修改包名并同步 lockfile。Rust 调试采用 Cargo 自动产物定位。

## 修改配置

- 通用编辑规则：`config/settings.json`。
- 语言服务器、任务和调试规则：`scripts/configure.py`。
- 扩展：`config/extensions.json`。
- 项目格式规则：各模板中的 `.clang-format`、`eslint.config.mjs`、
  `.prettierrc.json`、`pyproject.toml`、`config/eclipse-formatter.xml`。

修改来源文件后运行 `python3 scripts/configure.py`。
生成的 `.zed/*.json` 会被重建，长期修改应改来源文件。
移动本包或升级 LLVM/JDK 后，也需要重新生成配置。
移动已经初始化的项目时，请重新创建 Python 虚拟环境和 CMake 构建目录，
这些目录可能包含旧路径；脚本不会自动删除它们。

为已经生成的独立项目刷新路径：

```bash
python3 scripts/configure.py --language python --project ~/Documents/my-python-app
```

## 迁移边界

- Python 使用 Pyright 替代 Pylance，继续读取 `pyproject.toml` 中的 strict 规则。
  Pylance 特有的部分补全和内联提示体验不保证相同。
- 测试通过 Zed 任务和语言运行入口执行，不能视为复制了 VS Code Testing 面板。
- Java Hot Code Replace、复杂多模块工程、框架集成需要在实际工程中额外验收。
- Go 格式化由 gopls 提供，并启用 gofumpt 和导入整理；不再调用 VS Code goimports 扩展入口。
- Java 远程调试配置连接 `localhost:5005`，需要目标 JVM 自行开启调试端口。
- 当前 Vitest 调试配置应在测试文件中启动；当前 JS 文件配置用于可直接由 Node 执行的 JS。
- Go 进程选择器没有直接照搬 VS Code `${command:pickProcess}`，本包提供应用与测试调试。

## 官方依据

- https://zed.dev/docs/migrate/vs-code
- https://zed.dev/docs/tasks
- https://zed.dev/docs/debugger
- https://zed.dev/docs/configuring-languages
- https://zed.dev/docs/languages/cpp
- https://zed.dev/docs/languages/rust
- https://zed.dev/docs/languages/go
- https://zed.dev/docs/languages/typescript
- https://zed.dev/docs/languages/python
- https://zed.dev/docs/languages/java

## 本次安装记录

请阅读 `docs/validation.md`，其中区分已通过的命令行检查与编辑器内待验收项目。
