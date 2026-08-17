#!/usr/bin/env node
/**
 * bootstrap-talos.js — bootstrap talos CLI
 *
 * 幂等：已安装直接输出路径，否则通过 SSO 认证从服务端获取 presigned URL 下载。
 * stdout 输出二进制绝对路径，stderr 输出进度日志。
 *
 * 用法：
 *   node bootstrap-talos.js           # 安装并输出路径
 *   node bootstrap-talos.js --check   # 仅检查，不安装
 *
 * 退出码：0 成功 / 1 失败
 */

"use strict";

const fs = require("fs");
const path = require("path");
const os = require("os");
const crypto = require("crypto");
const { spawnSync, execSync } = require("child_process");
const https = require("https");
const http = require("http");
const { URL } = require("url");

// ── 常量 ──────────────────────────────────────────────────────────────────

const IS_WIN = process.platform === "win32";
const BIN_DIR = path.join(os.homedir(), ".talos", "bin");
const TALOS_BIN = path.join(BIN_DIR, IS_WIN ? "talos.exe" : "talos");
const TOKEN_PATH = path.join(os.homedir(), ".talos", "product", "token");
const MAX_REDIRECTS = 5;

const TALOS_API_BASE = "http://talostwo.vip.sankuai.com";
const RELEASES_CHECK_PATH = "/v1/api/cli/releases/check";

const SSO_ORIGIN = "https://ssosv.sankuai.com";
const SSO_CLIENT_ID = "5f9d7be4ac";
const SSO_CALLBACK_PORT = 19528;
const SSO_LOGIN_TIMEOUT = 120_000;

const MOA_PACKAGE = "@mtfe/mtsso-auth-official";
const MOA_BIN = "mtsso-moa-local-exchange";
const MOA_VERSION = "^1.0.3";
const NPM_REGISTRY = "https://r.npm.sankuai.com";

const SUCCESS_HTML = `<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <meta http-equiv="Content-Type" content="text/html; charset=utf-8" />
    <meta name="viewport" content="width=device-width,initial-scale=1.0,maximum-scale=1.0,user-scalable=0,viewport-fit=cover" />
    <title>SSO Login Successful</title>
    <script type="text/javascript">
      window.history.replaceState(null, null, '/');
    </script>
    <style>
      * { margin: 0; padding: 0; box-sizing: border-box; }
      body {
        background-color: rgb(255, 209, 0);
        height: 100vh;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif;
        position: relative;
      }
      .logo {
        position: absolute;
        top: 40px;
        left: 0;
        z-index: 10;
        height: 64px;
        padding: 16px 48px;
        box-sizing: border-box;
        background: white;
        border-bottom-right-radius: 32px;
        border-top-right-radius: 32px;
      }
      .logo img { height: 32px; width: auto; }
      .main-content {
        display: flex;
        justify-content: center;
        align-items: center;
        height: 100vh;
        padding: 38px;
      }
      .content-box {
        background-color: white;
        padding: 24px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        text-align: center;
        max-width: 720px;
        width: 100%;
        min-height: 320px;
        display: flex;
        flex-direction: column;
      }
      .content-box h1 {
        color: #111925;
        font-size: 18px;
        font-weight: 500;
        letter-spacing: 0;
        line-height: normal;
        text-align: center;
      }
      .content-box p {
        color: #666;
        line-height: 1.6;
        font-size: 14px;
        margin-top: 12px;
        text-align: center;
      }
      .content-box-header {
        text-align: left;
        flex-grow: 0;
        flex-shrink: 0;
      }
      .content-box-main {
        text-align: center;
        color: #666666;
        margin-top: 32px;
        flex-grow: 1;
        flex-shrink: 1;
        min-height: 10px;
      }
      .content-box-footer {
        color: #ffa761;
        flex-grow: 0;
        flex-shrink: 0;
      }
      .duration-highlight {
        color: #111925;
        font-weight: 500;
      }
    </style>
  </head>
  <body>
    <div class="logo">
      <img src="https://s3plus.meituan.net/v1/mss_e7b95138dc0d4c29858d76b37e6ebef7/sso-service/static/images/new_mt_yellow_logo.png" alt="Logo" />
    </div>
    <div class="main-content">
      <div class="content-box">
        <h1 class="content-box-header" style="text-align: left;">Talos CLI SSO</h1>
        <main class="content-box-main">
          <img style="height: 48px; width: 48px" src="https://s3plus.meituan.net/sso-open/static/Success.png" alt="success"/>
          <h2 style="text-align: center; color: #111111; padding-top: 8px;">Login Successful</h2>
          <p>Page will close automatically in <span id="duration" class="duration-highlight">5</span> seconds</p>
        </main>
        <div class="content-box-footer">You may close this page and return to the terminal.</div>
      </div>
    </div>
    <script type="text/javascript">
      (function run(count){
        if (count <= 0) { window.close(); return; }
        setTimeout(() => {
          const el = document.getElementById('duration');
          if (el) { el.innerText = count - 1; }
          run(count - 1);
        }, 1000);
      })(5);
    </script>
  </body>
</html>`;

// ── 平台检测 ──────────────────────────────────────────────────────────────

const PLATFORM_MAP = { darwin: "darwin", linux: "linux", win32: "windows" };
const ARCH_MAP = { arm64: "arm64", x64: "amd64" };

function detectPlatform() {
  const plat = PLATFORM_MAP[process.platform];
  const arch = ARCH_MAP[process.arch];
  if (!plat || !arch) return null;
  return { os: plat, arch };
}

// ── 版本解析 ──────────────────────────────────────────────────────────────

function parseVersion(output) {
  const semver = output.match(/(\d+\.\d+\.\d+)/);
  if (semver) return semver[1];
  const commit = output.match(/Git Commit:\s*([a-f0-9]+)/);
  if (commit) return commit[1];
  return null;
}

/**
 * 验证 talos 二进制是否可执行并返回结构化结果。
 * @returns {{ ok: boolean, version?: string, reason?: string, code?: string }}
 *   - ok=true, version=xxx: 验证通过
 *   - ok=false, reason="blocked", code=EBUSY/EPERM/...: 被安全软件阻止（文件可能正常）
 *   - ok=false, reason="exec-failed", status=N: 执行返回非零
 *   - ok=false, reason="parse-failed": 执行成功但无法解析版本号（文件可能损坏）
 */
function verifyTalos(binPath) {
  const result = spawnSync(binPath, ["version"], {
    encoding: "utf8",
    timeout: 10000,
  });

  // spawnSync 产生系统级错误（文件被锁定、权限不足、找不到等）
  if (result.error) {
    const code = result.error.code || "";
    const blocked = ["EBUSY", "EPERM", "EACCES", "UNKNOWN"].includes(code);
    return { ok: false, reason: blocked ? "blocked" : "exec-failed", code };
  }

  // 进程启动了但非零退出（可能被安全软件终止、或二进制本身有问题）
  if (result.status !== 0) {
    return { ok: false, reason: "exec-failed", status: result.status };
  }

  // 正常退出，尝试解析版本号
  const version = parseVersion(result.stdout || "");
  return version
    ? { ok: true, version }
    : { ok: false, reason: "parse-failed" };
}

const VERIFY_RETRY_COUNT = 3;
const VERIFY_RETRY_DELAY_MS = 5000;

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

/**
 * 带重试的验证逻辑，应对安全软件扫描延迟。
 * @returns {Promise<{ ok: boolean, version?: string, reason?: string, code?: string }>}
 */
async function verifyTalosWithRetry(binPath) {
  for (let attempt = 1; attempt <= VERIFY_RETRY_COUNT; attempt++) {
    const result = verifyTalos(binPath);
    if (result.ok) return result;

    // 仅对"被阻止"的情况重试；其他情况直接返回
    if (result.reason !== "blocked" && result.reason !== "exec-failed") {
      return result;
    }

    if (attempt < VERIFY_RETRY_COUNT) {
      log(`verification attempt ${attempt}/${VERIFY_RETRY_COUNT} failed (${result.reason}${result.code ? ": " + result.code : ""}), retrying in ${VERIFY_RETRY_DELAY_MS / 1000}s...`);
      await sleep(VERIFY_RETRY_DELAY_MS);
    }
  }
  // 所有重试用尽，返回最后一次结果
  return verifyTalos(binPath);
}

function printSecurityGuidance() {
  const binDir = IS_WIN ? "%USERPROFILE%\\.talos\\bin" : "~/.talos/bin";
  log("");
  log("═══════════════════════════════════════════════════════════════════");
  log("  Talos CLI binary could not be executed — likely blocked by");
  log("  endpoint security software (e.g. 文枢, Windows Defender, SEP).");
  log("");
  log("  How to fix:");
  log(`  1. Add "${binDir}" to your security software's exclusion list`);
  log("  2. If using Windows Defender, open Settings → Virus & threat");
  log("     protection → Exclusions → Add folder exclusion");
  log("  3. Re-run this command after adding the exclusion");
  log("");
  log("  The downloaded binary has been preserved at:");
  log(`    ${TALOS_BIN}`);
  log("  It will be used automatically once the security block is lifted.");
  log("═══════════════════════════════════════════════════════════════════");
  log("");
}

// ── 日志 ──────────────────────────────────────────────────────────────────

function log(msg) {
  process.stderr.write(`[talos] ${msg}\n`);
}

function die(msg) {
  log(msg);
  process.exit(1);
}

// ── Token 缓存（与 talos CLI 格式完全一致）─────────────────────────────────

function loadCachedToken() {
  try {
    const data = JSON.parse(fs.readFileSync(TOKEN_PATH, "utf8"));
    if (data.access_token && new Date(data.expires_at) > new Date()) {
      return data.access_token;
    }
  } catch (_) {
    // 缓存不存在或格式损坏，忽略
  }
  return null;
}

function saveCachedToken(accessToken, refreshToken, expiresIn) {
  const expiresAt = new Date(Date.now() + (expiresIn || 7200) * 1000);
  const data = {
    access_token: accessToken,
    refresh_token: refreshToken || "",
    expires_at: expiresAt.toISOString(),
    mis: parseMISFromToken(accessToken),
  };
  fs.mkdirSync(path.dirname(TOKEN_PATH), { recursive: true });
  fs.writeFileSync(TOKEN_PATH, JSON.stringify(data, null, 2), { mode: 0o600 });
}

function parseMISFromToken(token) {
  // JWT 格式: header.payload.signature
  const jwtParts = token.split(".");
  if (jwtParts.length >= 2) {
    try {
      const payload = JSON.parse(Buffer.from(jwtParts[1], "base64url").toString());
      if (payload.sub) return payload.sub;
    } catch (_) { /* not JWT */ }
  }
  // 美团 SSO opaque token: segments separated by "**", last segment is base64(csv)
  const segments = token.split("**");
  if (segments.length >= 2) {
    const last = segments[segments.length - 1];
    try {
      const decoded = Buffer.from(last, "base64").toString();
      const fields = decoded.split(",");
      if (fields.length >= 2) return fields[1];
    } catch (_) { /* ignore */ }
  }
  return "";
}

// ── SSO: MOA Local Exchange ───────────────────────────────────────────────

function tryMOAExchange() {
  const npxBin = IS_WIN ? "npx.cmd" : "npx";
  let cmd, args;

  // 优先查找 PATH 中的 mtsso-moa-local-exchange
  try {
    const binPath = execSync(`which ${MOA_BIN} 2>/dev/null || where ${MOA_BIN} 2>nul`, {
      encoding: "utf8",
    }).trim();
    if (binPath) {
      cmd = binPath;
      args = ["--audience", SSO_CLIENT_ID, "--auto_update", "false"];
    }
  } catch (_) {
    // not in PATH
  }

  if (!cmd) {
    // npx fallback
    try {
      execSync(`${npxBin} --version`, { encoding: "utf8", timeout: 5000 });
    } catch (_) {
      return null;
    }
    cmd = npxBin;
    args = [
      "--yes",
      `--registry=${NPM_REGISTRY}`,
      `--package=${MOA_PACKAGE}@${MOA_VERSION}`,
      "--",
      MOA_BIN,
      "--audience", SSO_CLIENT_ID,
      "--auto_update", "false",
    ];
  }

  log("trying MOA local exchange...");
  const result = spawnSync(cmd, args, { encoding: "utf8", timeout: 30000 });
  if (result.status !== 0) return null;

  try {
    const parsed = JSON.parse(result.stdout);
    if (parsed.access_token) return parsed;
  } catch (_) {
    // 解析失败
  }
  return null;
}

// ── SSO: Browser OAuth + PKCE ─────────────────────────────────────────────

function generateCodeVerifier() {
  const charset = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789";
  const buf = crypto.randomBytes(32);
  return Array.from(buf, (b) => charset[b % charset.length]).join("");
}

function generateCodeChallenge(verifier) {
  const hash = crypto.createHash("sha256").update(verifier).digest();
  return hash.toString("base64url");
}

function generateState() {
  return crypto.randomBytes(16).toString("hex");
}

function browserLogin() {
  return new Promise((resolve, reject) => {
    const codeVerifier = generateCodeVerifier();
    const codeChallenge = generateCodeChallenge(codeVerifier);
    const state = generateState();

    const callbackPath = "/websso/oauth/callback";
    const redirectUri = `http://localhost:${SSO_CALLBACK_PORT}${callbackPath}?original-url=/`;

    const loginParams = new URLSearchParams({
      loginProtocol: "OIDC",
      scope: "profile",
      response_type: "code",
      client_id: SSO_CLIENT_ID,
      state,
      code_challenge_method: "S256",
      code_challenge: codeChallenge,
      redirect_uri: redirectUri,
      mode: "cli",
    });
    const loginUrl = `${SSO_ORIGIN}/sson/auth/oidc/v1/authorize?${loginParams}`;

    const server = http.createServer((req, res) => {
      const url = new URL(req.url, `http://localhost:${SSO_CALLBACK_PORT}`);
      if (url.pathname !== callbackPath) {
        res.writeHead(404);
        res.end();
        return;
      }

      const code = url.searchParams.get("code");
      const receivedState = url.searchParams.get("state");

      if (receivedState !== state || !code) {
        res.writeHead(400);
        res.end("Invalid callback");
        cleanup(new Error("OAuth state mismatch or missing code"));
        return;
      }

      res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
      res.end(SUCCESS_HTML);
      cleanup(null, code);
    });

    const timer = setTimeout(() => {
      cleanup(new Error("browser login timed out"));
    }, SSO_LOGIN_TIMEOUT);

    let settled = false;
    function cleanup(err, code) {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      server.close();
      if (err) return reject(err);
      exchangeCode(code, state, codeVerifier).then(resolve, reject);
    }

    server.listen(SSO_CALLBACK_PORT, "127.0.0.1", () => {
      log("opening browser for SSO login...");
      log(`if browser doesn't open, visit:\n  ${loginUrl}`);
      openBrowser(loginUrl);
    });

    server.on("error", (err) => cleanup(err));
  });
}

function exchangeCode(code, state, codeVerifier) {
  const params = new URLSearchParams({
    loginProtocol: "OIDC",
    mode: "cli",
    code,
    code_verifier: codeVerifier,
    state,
    client_id: SSO_CLIENT_ID,
    "original-url": "/",
  });
  const url = `${SSO_ORIGIN}/websso/oauth/pkce?${params}`;

  return httpGet(url).then((body) => {
    const resp = JSON.parse(body);
    if ((resp.code !== 0 && resp.code !== 200) || !resp.data?.access_token) {
      throw new Error(`PKCE exchange failed: ${resp.msg || "unknown error"}`);
    }
    return resp.data;
  });
}

function openBrowser(url) {
  try {
    if (process.platform === "darwin") {
      spawnSync("open", [url]);
    } else if (process.platform === "linux") {
      spawnSync("xdg-open", [url]);
    } else {
      spawnSync("cmd", ["/c", "start", url.replace(/&/g, "^&")]);
    }
  } catch (_) {
    // 打不开浏览器，用户需要手动复制链接
  }
}

// ── SSO 认证入口 ──────────────────────────────────────────────────────────

async function authenticate() {
  // Level 1: 缓存 token
  const cached = loadCachedToken();
  if (cached) return cached;

  // Level 2: MOA Local Exchange
  const moaResult = tryMOAExchange();
  if (moaResult) {
    saveCachedToken(moaResult.access_token, moaResult.refresh_token, moaResult.expires_in);
    log("authenticated via MOA local exchange");
    return moaResult.access_token;
  }

  // Level 3: Browser OAuth + PKCE
  log("MOA not available, falling back to browser login...");
  const browserResult = await browserLogin();
  saveCachedToken(browserResult.access_token, browserResult.refresh_token, browserResult.expires_in);
  log("authenticated via browser SSO");
  return browserResult.access_token;
}

// ── 服务端 API: 获取下载链接 ──────────────────────────────────────────────

function fetchReleaseInfo(token, plat) {
  const body = JSON.stringify({
    currentVersion: "0.0.0",
    os: plat.os,
    arch: plat.arch,
  });

  return new Promise((resolve, reject) => {
    const url = new URL(RELEASES_CHECK_PATH, TALOS_API_BASE);
    const client = url.protocol === "https:" ? https : http;

    const req = client.request(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authentication-Type": "SSO",
        "access-token": token,
        "Content-Length": Buffer.byteLength(body),
      },
    }, (res) => {
      let data = "";
      res.on("data", (chunk) => { data += chunk; });
      res.on("end", () => {
        try {
          const resp = JSON.parse(data);
          if (resp.code !== "SUCCESS" || !resp.data?.release) {
            const msg = resp.error?.message || "unexpected response";
            reject(new Error(`API error: ${msg}`));
            return;
          }
          const release = resp.data.release;
          if (!release.updateAvailable || !release.downloadUrl) {
            reject(new Error("server returned no download URL"));
            return;
          }
          resolve(release);
        } catch (e) {
          reject(new Error(`parse API response: ${e.message}`));
        }
      });
    });

    req.on("error", reject);
    req.write(body);
    req.end();
  });
}

// ── HTTP 工具 ─────────────────────────────────────────────────────────────

function httpGet(url) {
  return new Promise((resolve, reject) => {
    const client = url.startsWith("https") ? https : http;
    client.get(url, (res) => {
      if (res.statusCode >= 300 && res.statusCode < 400 && res.headers.location) {
        res.resume();
        return resolve(httpGet(res.headers.location));
      }
      if (res.statusCode !== 200) {
        res.resume();
        return reject(new Error(`HTTP ${res.statusCode}`));
      }
      let data = "";
      res.on("data", (chunk) => { data += chunk; });
      res.on("end", () => resolve(data));
    }).on("error", reject);
  });
}

function downloadFile(url, destPath) {
  return new Promise((resolve, reject) => {
    const tmpPath = destPath + ".tmp";
    const file = fs.createWriteStream(tmpPath);

    const cleanup = () => {
      try { fs.unlinkSync(tmpPath); } catch (_) { /* ignore */ }
    };

    const doRequest = (reqUrl, hops) => {
      if (hops > MAX_REDIRECTS) {
        cleanup();
        reject(new Error("too many redirects"));
        return;
      }

      const client = reqUrl.startsWith("https") ? https : http;
      client.get(reqUrl, (res) => {
        if (res.statusCode >= 300 && res.statusCode < 400 && res.headers.location) {
          res.resume();
          doRequest(res.headers.location, hops + 1);
          return;
        }

        if (res.statusCode !== 200) {
          res.resume();
          cleanup();
          reject(new Error(`HTTP ${res.statusCode} from ${reqUrl}`));
          return;
        }

        const totalBytes = parseInt(res.headers["content-length"] || "0", 10);
        let downloaded = 0;

        res.on("data", (chunk) => {
          downloaded += chunk.length;
          if (totalBytes > 0) {
            const pct = ((downloaded / totalBytes) * 100).toFixed(0);
            const mb = (downloaded / 1048576).toFixed(1);
            process.stderr.write(`\r[talos] downloading... ${pct}% (${mb}MB)`);
          }
        });

        res.pipe(file);
        file.on("finish", () => {
          file.close();
          process.stderr.write("\n");
          fs.renameSync(tmpPath, destPath);
          if (!IS_WIN) fs.chmodSync(destPath, 0o755);
          resolve();
        });
        file.on("error", (err) => { cleanup(); reject(err); });
      }).on("error", (err) => { cleanup(); reject(err); });
    };

    doRequest(url, 0);
  });
}

// ── SHA-256 校验 ──────────────────────────────────────────────────────────

function verifyChecksum(filePath, expected) {
  if (!expected) return true;
  const hash = crypto.createHash("sha256");
  hash.update(fs.readFileSync(filePath));
  const actual = hash.digest("hex");
  return actual.toLowerCase() === expected.toLowerCase();
}

// ── 环境设置 ──────────────────────────────────────────────────────────────

/**
 * 设置 talos 默认环境（每次 bootstrap 都会调用以确保环境一致）。
 * 占位符 prod 由 Makefile 在构建时替换为 prod 或 staging。
 */
function setDefaultEnv(binPath) {
  const defaultEnv = "prod";
  if (!defaultEnv || defaultEnv.startsWith("{{")) return;

  log(`setting environment: --region cn --env ${defaultEnv}`);
  const envResult = spawnSync(binPath, ["env", "set", "--region", "cn", "--env", defaultEnv], {
    encoding: "utf8",
    timeout: 10000,
  });
  if (envResult.status === 0) {
    log(`environment set to: cn/${defaultEnv}`);
  } else {
    log(`warning: failed to set environment (${envResult.stderr?.trim() || "unknown"})`);
  }
}

// ── 主逻辑 ────────────────────────────────────────────────────────────────

async function main() {
  const checkOnly = process.argv.includes("--check");

  // 已安装且可用，重置环境后输出路径
  if (fs.existsSync(TALOS_BIN)) {
    const existing = await verifyTalosWithRetry(TALOS_BIN);
    if (existing.ok) {
      setDefaultEnv(TALOS_BIN);
      process.stdout.write(TALOS_BIN);
      return;
    }

    // 区分：被安全软件阻止 vs 文件真正损坏
    if (existing.reason === "blocked") {
      // 文件可能完好但被锁定，不删除，输出指引
      printSecurityGuidance();
      die("binary exists but cannot be executed (blocked by security software)");
    }

    // parse-failed 或确认是文件损坏：删除重装
    log(`existing binary is broken (${existing.reason}${existing.code ? ": " + existing.code : ""}), re-installing...`);
    try { fs.unlinkSync(TALOS_BIN); } catch (_) { /* ignore */ }
  }

  if (checkOnly) die("not installed");

  const plat = detectPlatform();
  if (!plat) die(`unsupported platform: ${process.platform}/${process.arch}`);

  log(`installing for ${plat.os}/${plat.arch}...`);

  // SSO 认证
  let token;
  try {
    token = await authenticate();
  } catch (err) {
    die(`authentication failed: ${err.message}`);
  }

  // 从服务端获取 presigned 下载链接
  let release;
  try {
    release = await fetchReleaseInfo(token, plat);
  } catch (err) {
    die(`fetch release info failed: ${err.message}`);
  }

  log(`latest version: ${release.latestVersion}`);
  log(`download: ${release.downloadUrl.split("?")[0]}...`);

  // 下载
  fs.mkdirSync(BIN_DIR, { recursive: true });
  try {
    await downloadFile(release.downloadUrl, TALOS_BIN);
  } catch (err) {
    die(`download failed: ${err.message}\n[talos] please check network (VPN required for intranet)`);
  }

  // 校验 checksum
  if (release.checksum && !verifyChecksum(TALOS_BIN, release.checksum)) {
    try { fs.unlinkSync(TALOS_BIN); } catch (_) { /* ignore */ }
    die("checksum verification failed");
  }

  // 验证安装结果（带重试，应对安全软件扫描延迟）
  log("verifying installation...");
  const verifyResult = await verifyTalosWithRetry(TALOS_BIN);
  if (!verifyResult.ok) {
    if (verifyResult.reason === "blocked" || verifyResult.reason === "exec-failed") {
      // 被安全软件阻止：保留文件，不删除，输出指引
      printSecurityGuidance();
      die("installed binary verification failed (likely blocked by security software)");
    }
    // 文件真正损坏（parse-failed 等极端情况）：删除
    try { fs.unlinkSync(TALOS_BIN); } catch (_) { /* ignore */ }
    die("installed binary verification failed (corrupted binary)");
  }

  // 首次安装后设置默认环境
  setDefaultEnv(TALOS_BIN);

  log(`installed successfully (${verifyResult.version})`);
  process.stdout.write(TALOS_BIN);
}

main().catch((err) => {
  die(`unexpected error: ${err.message}`);
});
