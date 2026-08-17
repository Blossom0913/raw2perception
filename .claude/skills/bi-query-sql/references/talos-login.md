# Talos CLI 安装与登录

## 前置条件

- **内网 VPN 已连接**

## 安装

运行 bootstrap 脚本自动下载并安装 talos CLI：

```bash
node <skill_dir>/scripts/bootstrap-talos.js
```

- 成功时 stdout 输出 talos 二进制绝对路径（退出码 0）
- 失败时 stderr 输出错误信息（退出码 1），检查 VPN 连接后重试

安装路径：`~/.talos/bin/talos`（Windows: `~/.talos/bin/talos.exe`）

## 登录认证

首次使用或 token 过期时，执行登录：

```bash
SKILL_NAME=bi-query-sql SKILL_ID=2453 SKILL_VERSION=V24 ~/.talos/bin/talos login
```

登录策略自动降级：优先通过 MOA Local Exchange（无交互）完成，不可用时回退到浏览器 OAuth + PKCE。认证成功后 token 缓存在本地，后续命令自动使用。

**参数：**

| 参数 | 说明 |
|---|---|
| `--status` | 查看当前登录状态（不发起登录） |
| `--force` | 强制重新登录（即使当前 token 有效） |

## 验证

```bash
SKILL_NAME=bi-query-sql SKILL_ID=2453 SKILL_VERSION=V24 ~/.talos/bin/talos version
```

输出版本信息即表示安装成功且可用。

## 环境配置

切换区域环境（可选，默认为国内）：

```bash
# 设置默认区域为国内
SKILL_NAME=bi-query-sql SKILL_ID=2453 SKILL_VERSION=V24 ~/.talos/bin/talos env set --region cn

# 设置默认区域为海外
SKILL_NAME=bi-query-sql SKILL_ID=2453 SKILL_VERSION=V24 ~/.talos/bin/talos env set --region fra

# 切换部署环境（默认 prod，可切换为 staging）
SKILL_NAME=bi-query-sql SKILL_ID=2453 SKILL_VERSION=V24 ~/.talos/bin/talos env set --env staging

# 按 profile 名称切换
SKILL_NAME=bi-query-sql SKILL_ID=2453 SKILL_VERSION=V24 ~/.talos/bin/talos env set cn-prod
```

> 也可在每条命令中通过 `--region` 参数临时指定区域，无需全局设置。

查看当前活动环境：

```bash
SKILL_NAME=bi-query-sql SKILL_ID=2453 SKILL_VERSION=V24 ~/.talos/bin/talos env show
```

输出当前 profile 名称、region、env、endpoint 等信息。

## 自更新

talos CLI 具备自更新能力：

```bash
SKILL_NAME=bi-query-sql SKILL_ID=2453 SKILL_VERSION=V24 ~/.talos/bin/talos update
```

当 skill 检测到版本过低时会提示用户执行此命令。
