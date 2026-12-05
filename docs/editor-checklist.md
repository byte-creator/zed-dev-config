# Zed 编辑器验收

**简体中文** · [English](editor-checklist.en.md)

命令行检查之外，每种语言还应进行下列人工验收。
除非报告中另有实测记录，本表均属于待验收项目。

1. 用 `bash scripts/open.sh <语言>`（macOS/Linux）或 `py -3 scripts/dev.py open <语言>`（Windows）打开对应项目，检查根目录正确。
2. 等待语言服务器初始化；确认补全、定义跳转、引用、重命名能工作。
3. 人工制造一个类型错误，确认诊断出现，然后撤销。
4. 调整缩进并保存，确认使用项目的格式规则。
5. 在应用主函数设置断点，从 `debugger: start` 选择本包配置。
6. 确认断点命中、单步、变量、调用栈和终止调试正常。
7. 运行测试任务，制造一个失败断言，确认能定位，再撤销。
8. 使用测试调试配置确认断点；TS/JS 需要先打开 Vitest 测试文件。
9. Java 确认 JDTLS 完成 Maven 导入。Python 在工具链选择器中确认 `.venv/bin/python`（macOS/Linux）或 `.venv/Scripts/python.exe`（Windows）。
10. 六根目录同时打开后，再检查任务的 cwd 和不同语言服务器没有串用项目。

如果编辑器行为与 CLI 不一致，运行 `scripts/dev.py doctor` 查看工具清单，并检查启动 Zed 的 `PATH` 和任务的工作目录。

[返回简体中文 README](../README.md)
