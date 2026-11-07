# 本次配置与验收记录

日期：2026-10-25。

配置目录：`/Users/freeforge/Documents/zed-dev-config`。
本机安装的 Zed 版本：1.25.3。

## 已完成

- 六种语言的项目模板、原生 Zed 设置、任务与调试配置已生成。
- 项目依赖已初始化；工具与缓存使用本目录的 `.local`。
- 18 份 Zed 配置的 JSON、语言服务器路径和调试构建任务引用检查通过。
- 工具版本检查通过，失败数为 0。
- C/C++、Rust、Go、TS/JS、Python、Java 的命令行验收全部通过。
- Python 和 Rust 新项目生成已在隔离目录试运行，项目路径重写检查通过。
- 用户设置仅合并了 java/toml/yaml 的自动安装项，原设置已备份到 `.local/backups`。

## 编辑器内待验收

Zed 界面读取超时，CLI 打开工作区的请求也未完成响应。
此次等待中的 CLI 请求清理结果：62193。
保留现有 Zed 应用运行。
因此没有把窗口打开、补全、保存修复、断点命中或测试界面标为验收通过。

检查时已安装的扩展：html, toml。
本包所需扩展中尚未确认安装的项目：java, yaml。
已启用这些扩展的自动安装；Zed 恢复正常响应并连接扩展服务后应再次检查。
之前的 Zed 日志中有扩展服务 TLS 连接失败记录。
本次直接查询官方扩展服务也返回 HTTP 403。

人工验收步骤见 `docs/editor-checklist.md`。
原有 VS Code 配置未修改。

## 使用

```bash
cd /Users/freeforge/Documents/zed-dev-config
bash scripts/open.sh
```

单独打开 Python：

```bash
bash scripts/open.sh python
```

再次验收：

```bash
bash scripts/doctor.sh
bash scripts/verify.sh
```

详细日志：`.local/reports/verification.txt`。
