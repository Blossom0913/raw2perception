#!/usr/bin/env node
"use strict";
/*
 * poll-download.js — 等待文枢客户端把文件下载落盘。
 *
 * 用浏览器导航到 wenshu-s3 / cryptbox 链接后，文枢客户端会异步下载文件到
 * 文枢加密卷的下载目录（默认 /Volumes/WenshuSpace/下载）。本脚本轮询该目录，
 * 等目标文件出现且大小稳定（下载完成）后返回其绝对路径，可选复制到指定目录。
 *
 * 仅依赖 Node.js 内置模块（fs / path），无需 npm install。
 *
 * 用法：
 *   node poll-download.js --name <文件名> [--dir <目录>] [--timeout <秒>] [--copy-to <目录>]
 *
 * 参数：
 *   --name      期望落盘的文件名（可从下载链接 path 的 basename 推导，如
 *               .../T20260616_143342_05124_cm77z.csv → T20260616_143342_05124_cm77z.csv）。
 *               支持只给前缀：匹配以该前缀开头的最新文件。
 *   --dir       文枢下载目录，默认 /Volumes/WenshuSpace/下载
 *   --timeout   最大等待秒数，默认 120
 *   --copy-to   下载完成后把文件复制到此目录（不移动，原文件保留在文枢卷）
 *   --since-ms  只认 mtime 晚于该毫秒时间戳的文件（避免命中同名旧文件）；默认不限
 *
 * 输出（stdout，JSON）：
 *   成功：{ "found": true, "path": "...", "size": 12345, "copiedTo": "..."|null }
 *   超时：{ "found": false, "reason": "...", "dir": "..." }
 * 退出码：0=找到，1=超时/错误。
 */
const fs = require("fs");
const path = require("path");

// 文枢加密卷根目录。文枢的「保存位置」可能是卷根、也可能是「下载」子目录，
// 故默认在整个卷下递归查找，不写死某个子目录。
const DEFAULT_DIR = "/Volumes/WenshuSpace";

// 递归查找的最大深度与跳过的系统/隐藏目录
const MAX_DEPTH = 3;
const SKIP_DIRS = new Set([
  ".Trashes", ".Spotlight-V100", ".DocumentRevisions-V100",
  ".TemporaryItems", ".fseventsd", "外发报备",
]);

function parseArgs(argv) {
  const out = { dir: DEFAULT_DIR, timeoutSec: 120, name: "", copyTo: "", sinceMs: 0 };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "-h" || a === "--help") return { help: true };
    if (a === "--name") { out.name = argv[++i] || ""; continue; }
    if (a === "--dir") { out.dir = argv[++i] || DEFAULT_DIR; continue; }
    if (a === "--timeout") { out.timeoutSec = parseInt(argv[++i], 10) || 120; continue; }
    if (a === "--copy-to") { out.copyTo = argv[++i] || ""; continue; }
    if (a === "--since-ms") { out.sinceMs = parseInt(argv[++i], 10) || 0; continue; }
    return { err: `未知选项: ${a}` };
  }
  if (!out.name) return { err: "缺少必填参数 --name（期望落盘的文件名或前缀）" };
  return out;
}

function sleep(ms) { return new Promise((r) => setTimeout(r, ms)); }

// 在 dir 下（含子目录，深度受限）找匹配 name（精确或前缀）且 mtime 满足 sinceMs 的最新候选文件
function findCandidate(dir, name, sinceMs, depth = 0) {
  let entries;
  try { entries = fs.readdirSync(dir, { withFileTypes: true }); } catch { return null; }
  const matches = [];
  for (const ent of entries) {
    const f = ent.name;
    // 递归进入子目录（跳过系统/隐藏目录，限制深度）
    if (ent.isDirectory()) {
      if (depth >= MAX_DEPTH || f.startsWith(".") || SKIP_DIRS.has(f)) continue;
      const sub = findCandidate(path.join(dir, f), name, sinceMs, depth + 1);
      if (sub) matches.push(sub);
      continue;
    }
    if (f.endsWith(".part") || f.endsWith(".downloading") || f.endsWith(".crdownload")) continue;
    const ok = f === name || f.startsWith(name);
    if (!ok) continue;
    const full = path.join(dir, f);
    let st;
    try { st = fs.statSync(full); } catch { continue; }
    if (!st.isFile()) continue;
    if (sinceMs && st.mtimeMs < sinceMs) continue;
    matches.push({ full, size: st.size, mtimeMs: st.mtimeMs });
  }
  if (!matches.length) return null;
  matches.sort((a, b) => b.mtimeMs - a.mtimeMs);
  return matches[0];
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  if (args.help) {
    process.stdout.write('用法: node poll-download.js --name <文件名> [--dir <目录>] [--timeout <秒>] [--copy-to <目录>]\n');
    return 0;
  }
  if (args.err) { process.stderr.write(`\x1B[31m错误: ${args.err}\x1B[0m\n`); return 1; }

  const { dir, name, timeoutSec, copyTo, sinceMs } = args;
  const deadline = Date.now() + timeoutSec * 1000;

  if (!fs.existsSync(dir)) {
    process.stdout.write(JSON.stringify({
      found: false,
      reason: `文枢下载目录不存在: ${dir}——确认文枢客户端已启动并挂载了加密卷（WenshuSpace），或用 --dir 指定实际下载目录。`,
      dir,
    }) + "\n");
    return 1;
  }

  let last = null, stableHits = 0;
  while (Date.now() < deadline) {
    const cand = findCandidate(dir, name, sinceMs);
    if (cand) {
      // 大小稳定两次即认为下载完成
      if (last && cand.full === last.full && cand.size === last.size && cand.size > 0) {
        stableHits++;
      } else {
        stableHits = 0;
      }
      last = cand;
      if (stableHits >= 1) {
        let copiedTo = null;
        if (copyTo) {
          try {
            fs.mkdirSync(copyTo, { recursive: true });
            const dest = path.join(copyTo, path.basename(cand.full));
            fs.copyFileSync(cand.full, dest);
            copiedTo = dest;
          } catch (e) {
            process.stderr.write(`\x1B[33m[WARN] 复制到 ${copyTo} 失败: ${e.message}\x1B[0m\n`);
          }
        }
        process.stdout.write(JSON.stringify({ found: true, path: cand.full, size: cand.size, copiedTo }) + "\n");
        return 0;
      }
    }
    await sleep(2000);
  }

  process.stdout.write(JSON.stringify({
    found: false,
    reason: `等待 ${timeoutSec}s 内未在 ${dir} 发现匹配「${name}」的文件。可能：文枢仍在下载（增大 --timeout）；保存位置弹窗未确认（在文枢勾选「不再询问文件保存位置」可全自动）；或文件落到了其它目录（用 --dir 指定）。`,
    dir,
  }) + "\n");
  return 1;
}

main().then((c) => process.exit(c)).catch((e) => {
  process.stderr.write(`\x1B[31m未捕获异常: ${e.message}\x1B[0m\n`);
  process.exit(1);
});
