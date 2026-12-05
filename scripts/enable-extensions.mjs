#!/usr/bin/env node
// Preserve unrelated settings and JSONC comments when enabling required extensions.
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(path.join(root, "templates/ts-js/package.json"));
const ts = require("typescript");
const configHome = process.env.XDG_CONFIG_HOME;
const candidates = process.platform === "win32"
  ? [path.join(process.env.APPDATA || path.join(os.homedir(), "AppData/Roaming"), "Zed/settings.json")]
  : [path.join(path.isAbsolute(configHome || "") ? configHome : path.join(os.homedir(), ".config"), "zed/settings.json")];
if (process.platform === "darwin") {
  candidates.push(path.join(os.homedir(), "Library/Application Support/Zed/settings.json"));
}
const existing = candidates.filter((p) => fs.existsSync(p));
const explicit = process.argv[2];
if (!explicit && existing.length > 1) {
  throw new Error("Multiple user settings files found; pass the active path explicitly.");
}
const settingsPath = explicit || existing[0] || candidates[0];
const text = fs.existsSync(settingsPath) ? fs.readFileSync(settingsPath, "utf8") : "{\n}\n";
const parsed = ts.parseConfigFileTextToJson(settingsPath, text);
if (parsed.error || !parsed.config || typeof parsed.config !== "object") {
  throw new Error("Cannot parse user settings; no file was modified.");
}
const extensions = JSON.parse(fs.readFileSync(path.join(root, "config/extensions.json"), "utf8"));
const merged = { ...parsed.config.auto_install_extensions, ...extensions };
const source = ts.parseJsonText(settingsPath, text);
const object = source.statements[0]?.expression;
if (!object || !ts.isObjectLiteralExpression(object)) {
  throw new Error("Expected a JSON object; no file was modified.");
}
const properties = object.properties.filter((p) => p.name?.text === "auto_install_extensions");
if (properties.length > 1) throw new Error("Duplicate extension settings; no file was modified.");
const value = JSON.stringify(merged, null, 2).replace(/\n/g, "\n  ");
let updated;
if (properties.length) {
  const init = properties[0].initializer;
  updated = text.slice(0, init.getStart(source)) + value + text.slice(init.end);
} else {
  const start = object.getStart(source) + 1;
  updated = text.slice(0, start) + '\n  "auto_install_extensions": ' + value +
    (object.properties.length ? "," : "") + text.slice(start);
}
const validated = ts.parseConfigFileTextToJson(settingsPath, updated);
if (validated.error) throw new Error("Generated invalid JSONC; no file was modified.");
const before = { ...parsed.config };
const after = { ...validated.config };
delete before.auto_install_extensions;
delete after.auto_install_extensions;
if (JSON.stringify(before) !== JSON.stringify(after)) {
  throw new Error("Unexpected settings change; no file was modified.");
}
if (updated !== text) {
  const backup = path.join(root, ".local/backups", `zed-settings-${Date.now()}.json`);
  fs.mkdirSync(path.dirname(backup), { recursive: true });
  fs.writeFileSync(backup, text, { flag: "wx" });
  fs.mkdirSync(path.dirname(settingsPath), { recursive: true });
  fs.writeFileSync(settingsPath, updated);
  console.log(`Backup: ${backup}`);
}
console.log(`Enabled automatic installation of ${Object.keys(extensions).join(", ")} in ${settingsPath}`);
