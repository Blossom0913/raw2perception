# 步骤四：新建 ONES 工作项，关联服务和分支

> **⚠️ Dr. Pie 适配**：本文档「claude-in-chrome / Chrome 浏览器操作」改用 chrome-devtools-mcp（`mcp__chrome-devtools__*`）；「CronCreate 轮询」改用文件通道（`.bigpie/wakeup/$BIGPIE_THREAD_ID.json`）。详见 SKILL.md 顶部「Dr. Pie 运行环境适配」，冲突处以其为准。

## 前置条件

- 步骤三已完成，代码已推送到 feature 分支
- appkey 已知（步骤二产出）
- 仓库名和 feature 分支名已知

## 工具

调用 `ee-ones` skill（`ones` CLI）+ Chrome 浏览器（注册应用），全程操作。

---

## 4.1 创建需求工作项

调用 `ee-ones` skill，提供以下信息：

| 字段 | 值 | 说明 |
|------|-----|------|
| 类型 | 需求（REQUIREMENT） | 工作项类型 |
| 标题 | 「{服务名称} 服务上线」 | 如「tagcv-serving-xxx-rr 服务上线」 |
| 描述 | 服务用途简述 | 用户在前置信息中提供的 |
| 指派人 | 当前用户 MIS | 默认 renrui06 |

记录返回的**工作项 ID**，后续步骤需要使用。

---

## 4.2 关联服务（Appkey）

告知 ee-ones skill 将 appkey 关联到刚创建的工作项上：

- 工作项 ID：步骤 4.1 创建的
- 关联的服务 appkey：步骤二申请的 appkey

> 这样在后续 PR、构建、发布流程中，ONES 工作项可追溯到具体的服务。

---

## 4.3 在 ONES 空间注册新仓库为应用（关键前置步骤）

> **⚠️ 必须先完成此步骤，才能执行 4.4 的分支关联。**
>
> 新建的代码仓库不会自动出现在 ONES 空间的应用列表中。如果跳过此步骤，`ones apps` 搜索不到该仓库，`ones branch associate` 将因缺少应用 ID 而无法执行，导致分支无法关联到工作项。
>
> **分支未关联的后果**：如果仓库的 PR 设置要求关联 ONES 工作项（`requireIssueAssociated = true`），PR 创建时会被阻断。

### 操作方式：Chrome 浏览器

1. **导航到空间服务列表页面**

   ```
   https://ones.sankuai.com/ones/product/{spaceId}/servicelist
   ```

   例如：`https://ones.sankuai.com/ones/product/24080/servicelist`

2. **点击「添加应用」或「关联应用」按钮**

3. **搜索并选择新建的代码仓库**

   - 搜索关键词：仓库名，如 `tagcv-serving-kp-local-similarity-hw`
   - 或搜索仓库组：`vision-imageunderstanding`
   - 选择匹配的仓库，确认添加

4. **验证注册成功**

   注册完成后，通过 CLI 验证：
   ```bash
   ones apps -p {spaceId} -n "{repo_name}" --json
   ```
   成功时会返回包含 `id` 字段的应用信息，记录该 **应用 ID**（后续分支关联需要）。

   如果搜索无结果，说明注册未成功，需重新在 ONES 页面添加。

### 产出

- **应用 ID**：ONES 空间中注册的应用 ID（供 4.4 分支关联使用）

---

## 4.4 关联代码分支

> **前置条件**：4.3 已完成，已获取应用 ID。

告知 ee-ones skill 关联代码分支到工作项：

| 字段 | 值 |
|------|-----|
| 工作项 ID | 步骤 4.1 创建的 |
| 应用 ID | 步骤 4.3 获取的 |
| 仓库 | `vision-imageunderstanding/{repo_name}` |
| 分支1 | `feature/{功能描述}`（feature 分支） |
| 分支2 | `master`（目标分支） |

ee-ones skill 会执行类似：
```bash
# 关联 feature 分支
ones branch associate -n "feature/{功能描述}" -p {spaceId} -a {appId} -t {work_item_id} --json

# 关联 master 分支
ones branch associate -n "master" -p {spaceId} -a {appId} -t {work_item_id} --json
```

> **注意**：`-a` 参数的应用 ID **必须**从 `ones apps` 的返回结果中获取（`id` 字段），不能使用仓库名或 appkey 代替。

---

## 产出

| 产出 | 说明 | 后续使用 |
|------|------|---------|
| ONES 工作项 ID | 需求类工作项 | 步骤五创建 PR 时关联 |
| 工作项 URL | ones.sankuai.com 链接 | 供用户查看 |
| 服务关联 | appkey 已绑定到工作项 | 发布变更追溯 |
| 应用 ID | 仓库在 ONES 空间的注册 ID | 分支关联 |
| 分支关联 | feature + master 已绑定 | PR 关联检查 |
