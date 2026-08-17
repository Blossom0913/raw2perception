---
name: ee-build
description: 远端构建项目，支持自动检测发布项、选择构建模板、提交代码并触发构建任务。使用场景：用户请求远程构建项目、远程打包、发起 Devtools 构建任务、或者说"帮我远程构建"时自动触发。

metadata:
  skillhub.creator: "lizepeng04"
  skillhub.updater: "lizepeng04"
  skillhub.version: "V9"
  skillhub.source: "FRIDAY Skillhub"
  skillhub.skill_id: "1515"
  skillhub.high_sensitive: "false"
---

# ee-build - 远端构建

使用 `build-cli`（`@ee/build-cli` npm 包）执行远端构建，以及根据已有远端构建任务进行失败修复。

## 前置依赖

每次执行命令前，先确保 `@ee/build-cli` 为最新版本：

```bash
npm install -g @ee/build-cli@latest --registry=http://r.npm.sankuai.com
```

**此步骤必须在每次 skill 激活时执行一次，否则新命令可能不存在导致运行失败。**
## 目录结构

```text
ee-build/
├── SKILL.md                            # 主入口：简流程 + 文件索引
├── assets/
│   ├── .cache/                         # 缓存目录
│   └── .log/                           # 流程日志落盘目录
└── references/
    ├── build-cli-usage.md              # build-cli 使用指南
    ├── cache-structure.md              # 缓存文件结构与读写规则
    ├── workflow-build.md               # 完整构建流程（详细）
    ├── workflow-fix.md                 # 构建失败修复流程（详细）
    └── workflow-maven-deploy.md       # Maven 发布流程（详细）
```

## 文件职责说明

- `references/build-cli-usage.md`
  - build-cli 通用命令参考和使用示例
- `references/cache-structure.md`
  - 缓存目录：`<SKILL_DIR>/assets/.cache`
  - 缓存键与更新策略：仓库维度缓存、用户选择缓存
- `references/workflow-build.md`
  - 完整远端构建流程（从发布项解析到任务完成）
- `references/workflow-fix.md`
  - 基于已有远端构建任务的修复流程（失败诊断 -> 修复 -> 重建）
- `references/workflow-maven-deploy.md`
  - Maven 类型发布项的补充流程与 `MavenOptions` 详细说明（DeployType=Maven 时提取产物坐标，并回填到主流程的综合确认）

## 前置检查

执行任一工作流前，先确认：

```bash
# 检查 build-cli
build-cli version

# 检查登录状态
build-cli status
```

**认证与运行环境**：

- 若 `status` 显示 Token **已过期**，或后续 API 报认证失败：先执行 `build-cli login`，再重试；勿在凭证明显失效时强行连续调用。
- 若出现 **`EPERM` 等与写入 `~/.mt_sso_config` 相关的 SSO 错误**：多为沙箱/权限限制，改用**本机完整权限终端**执行 `build-cli`，避免在无法写登录态目录的环境里跑登录或刷新。

## 工作流（简）

### 工作流 A：完整远端构建

1. 读取缓存，命中则优先使用；未命中或用户要求刷新则查询发布项
2. 用户确认发布项 → 查询并确认构建模板；**若 DeployType=Maven 则先执行 Maven 补充流程提取产物坐标，再回到主流程综合确认**（细则见 `references/workflow-maven-deploy.md`）
3. 综合确认：确认环境变量；默认同时确认分支状态，若为 Maven 发布项再确认 jar 包坐标；明确 `tag` 时改为校验远端 tag
4. 发起构建：默认按分支流程构建；明确 `tag` 时直接按 `--tag` 进行完整构建
5. 发起单次构建任务（`build-cli build`）；**立即**向用户给出 `job_id` 与 **`job_detail_url`（若有）**；再轮询任务详情（`build-cli job wait` 或见下「自动化要点」降级）
6. 失败时拉日志/报告/错误分析，按需转入修复流程

详细步骤见：`references/workflow-build.md`  
build-cli 用法见：`references/build-cli-usage.md`

### 工作流 B：基于已有远端任务的修复

1. 根据用户给定 `job_id` 查询任务详情（`build-cli job detail`）
2. 失败时拉取日志（`build-cli job log`）、构建报告、错误分析
3. 定位根因并修复代码
4. 提交/推送修复分支（检查本地变更 → 向用户展示 → Agent 按缓存/默认分支策略执行）并重新发起构建；若用户要求使用 `tag`，转为完整构建流程
5. 复用同样监控策略观察新任务结果

详细步骤见：`references/workflow-fix.md`  
build-cli 用法见：`references/build-cli-usage.md`

---

## 注意事项

- 直接使用 `build-cli` 命令调用 API，详细用法见 `references/build-cli-usage.md`
- `build-cli` 自动处理认证（SSO/CIBA/CatPaw 降级）
- 缓存目录固定为 **`当前加载的本 skill 根目录`** 下的 `assets/.cache`（即下文 `SKILL_DIR`）；读写缓存前应先明确本次会话实际使用的 skill 目录（见 `references/cache-structure.md`）
- fix 流程中通过 `build-cli job log` 拉取的日志会落盘到 `assets/.log/`
- **创建临时分支前确认规则**：
  - **完整构建流程**：必须获得用户明确同意后才执行 `build-cli git sync`
  - **修复流程**：用户已授权自动修复时，Agent 检查变更后可直接执行，只需向用户展示变更内容（高风险变更除外）

## 自动化 / Agent 执行要点

- **`job wait` 易中断或单次等待过久**（例如工具超时）：优先保证用户已拿到 **任务详情链接**；再改为短间隔多次执行 `build-cli job detail -j "<job_id>"`，或请用户到平台查看终态。
- 构建成功后可将 `job_id` 写入 `selected-release-template.json` 的 `last_build_job_id` / `last_build_at`（可选，便于追溯，见 `references/cache-structure.md`）。

---

## 更多资源

- `references/build-cli-usage.md` - build-cli 使用指南
- `references/workflow-build.md` - 完整构建流程（详细）
- `references/workflow-fix.md` - 失败修复流程（详细）
- `references/cache-structure.md` - 缓存结构
- `references/workflow-maven-deploy.md` - Maven 发布补充流程与 `MavenOptions` 详解
- [Maven 参数对照表](https://km.sankuai.com/collabpage/327690462) - MavenOptions 参数说明
