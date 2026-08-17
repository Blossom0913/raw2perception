# 步骤一：新建空的代码仓库

> **⚠️ Dr. Pie 适配**：本文档「claude-in-chrome / Chrome 浏览器操作」改用 chrome-devtools-mcp（`mcp__chrome-devtools__*`）；「CronCreate 轮询」改用文件通道（`.bigpie/wakeup/$BIGPIE_THREAD_ID.json`）。详见 SKILL.md 顶部「Dr. Pie 运行环境适配」，冲突处以其为准。

## 平台

dev.sankuai.com — 美团内部 Git 平台

## 仓库组

视觉Agent项目组：`vision-imageunderstanding`
- 仓库浏览地址：`https://dev.sankuai.com/code/group-detail/vision-imageunderstanding/browse`

## 仓库命名规范

仓库名格式：`tagcv-{描述性名称}`

示例：
- `tagcv-serving-shangzeng-jidarecog-rr`
- `tagcv-serving-tmuserving-rr`

## 自动化操作流程（Chrome 浏览器）

### 1. 导航到仓库组页面

```
https://dev.sankuai.com/code/group-detail/vision-imageunderstanding/browse
```

如果跳转到 SSO 登录页，提示用户用**大象扫码登录**。

### 2. 点击「新建仓库」

页面右上角有「新建仓库」按钮，点击进入创建页面。

### 3. 填写仓库信息

| 字段 | 值 | 说明 |
|------|-----|------|
| 仓库名 | 用户提供的服务名称 | 如 `tagcv-serving-xxx-rr` |
| 所属项目组 | `vision-imageunderstanding` | 默认已选 |
| 描述 | 用户提供的服务用途 | 可选 |

### 4. 确认创建

点击创建按钮，等待仓库创建完成。

### 5. 获取仓库地址

创建完成后，进入仓库页面，点击 **Clone** 按钮复制 SSH 地址。

SSH 地址格式：
```
ssh://git@git.sankuai.com/vision-imageunderstanding/{仓库名}.git
```

## 产出

记录以下信息供后续步骤使用：
- **仓库名**：`{repo_name}`
- **SSH 地址**：`ssh://git@git.sankuai.com/vision-imageunderstanding/{repo_name}.git`
- **仓库页面**：`https://dev.sankuai.com/code/repo-detail/vision-imageunderstanding/{repo_name}/file/list`
