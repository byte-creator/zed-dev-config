# Zed editor checklist

[简体中文](editor-checklist.md) · **English**

Run these editor checks in addition to the command-line verification. Treat each item as pending unless a report records the result.

1. Open a project with `bash scripts/open.sh <language>` on macOS/Linux or `py -3 scripts/dev.py open <language>` on Windows. Confirm the root directory.
2. Wait for the language server and check completion, go to definition, references, and rename.
3. Introduce a type error, confirm the diagnostic appears, and undo the change.
4. Change the indentation and save. Confirm that the project formatter applies its rules.
5. Set a breakpoint in the entry point and select the matching configuration in `debugger: start`.
6. Confirm that the breakpoint is hit and verify stepping, variables, the call stack, and stopping the debugger.
7. Run the test task, introduce a failing assertion, and confirm you can locate it. Undo the change.
8. Confirm breakpoints work in test debug configurations. For TS/JS, open a Vitest test file first.
9. For Java, confirm that JDTLS finishes importing the Maven project. For Python, confirm `.venv/bin/python` on macOS/Linux or `.venv/Scripts/python.exe` on Windows in the toolchain selector.
10. Open all six roots and confirm that tasks run from the corresponding project directory and each language server uses the right root.

If editor behavior differs from the CLI, run `scripts/dev.py doctor` for a tool inventory and check the `PATH` used to launch Zed and the task working directory.

[Back to the English README](../README.en.md)
