// Claude が編集したファイルだけを整形する PostToolUse hook。
// 整形に失敗しても編集は止めず、理由を Claude に伝える。
import { spawnSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import path from "node:path";

// 拡張子ごとの整形コマンド。ファイルのパスは末尾に渡される。
const FORMATTERS = [
  { extensions: [{{FORMAT_EXTENSIONS}}], command: [{{FORMAT_ARGV}}] },
];

const root = process.env.CLAUDE_PROJECT_DIR ?? process.cwd();
const input = JSON.parse(readFileSync(0, "utf8"));
const target = input.tool_input?.file_path;
if (!target) process.exit(0);

const file = path.resolve(root, target);
const relative = path.relative(root, file);
const outside = relative.startsWith("..") || path.isAbsolute(relative);
const formatter = FORMATTERS.find((f) => f.extensions.includes(path.extname(file)));
if (outside || !formatter || !existsSync(file)) process.exit(0);

const [command, ...args] = formatter.command;
const result = spawnSync(command, [...args, file], { cwd: root, encoding: "utf8" });
if (result.error || result.status !== 0) {
  const reason = result.error?.message ?? (result.stderr || result.stdout).trim();
  console.error(`自動整形に失敗しました: ${relative}\n${reason.slice(0, 1000)}`);
  process.exit(2);
}
