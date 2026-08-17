# BI 项目组权限查询

> 使用 `dsx` CLI 工具查询当前用户已加入的 BI 项目组，通过环境切换支持国内/海外。
>
> ⚠️ **所有 `dsx` 命令均须通过 shim 调用**。请将下文 `dsx <子命令>` 替换为 `node "<skill_dir>/scripts/dsx-shim.js" <子命令>`。

## 0. 前置检查

**每次进入本流程前必须执行，不可跳过。**

### 切换环境

根据当前任务的目标 region 执行对应命令：

- **国内**：`node "<skill_dir>/scripts/dsx-shim.js" env production --domestic`
- **海外**：`node "<skill_dir>/scripts/dsx-shim.js" env production --intl`

- 成功 → 继续执行
- 失败 → **停止**，提示用户检查 dsx 安装状态

### 确认登录状态

```bash
node "<skill_dir>/scripts/dsx-shim.js" login
```

- 命令**成功退出（exit code 0）** → 登录成功（stderr 出现 `mtsso login failed, falling back to browser login` 属正常降级日志，忽略）
- 命令**失败（exit code 非 0）** → 停止，提示用户重新登录

## 1. 调用命令

分页拉取所有已加入的 BI 项目组（每页 50 条，直到取完为止）：

```bash
node "<skill_dir>/scripts/dsx-shim.js" project list --joined --scene 3 --size 50
```

- 若返回的 `data.items.length >= 50`，说明可能还有更多数据，继续翻页（`--page 2`、`--page 3` …）直到某页返回数量 < 50 为止

## 2. 结果展示

以表格形式展示，包含以下字段：

| 列名 | 字段 | 说明 |
|---|---|---|
| 项目组名 | `name` | 英文标识，提交查询时 `doasGroup` 用此值 |
| 中文名 | `ch_name` | 中文描述（可能为空） |
| 管理员 | `admin` | MIS 号 |
| 租户 | `tenant` | 所属租户 |
| 描述 | `description` | 项目组用途说明 |

## 3. 使用提示

展示结果后，补充以下说明：

> 💡 提交查询时，可通过 `doasGroup` 参数指定项目组，不同项目组对应不同的数据库权限和计算资源配额。

## 错误处理

| 场景 | 处理 |
|---|---|
| `data.items` 为空数组 | 提示用户当前账号暂无任何 BI 项目组权限，建议联系管理员申请 |
| dsx 不可用或未登录 | 执行前置检查步骤完成安装和登录 |
