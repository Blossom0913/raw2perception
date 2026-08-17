# Maven 发布补充流程

适用于 `DeployType: Maven` 类型模板的远端构建任务。当 `build-cli template detail` 返回 `DeployType: Maven` 时，从 `workflow-build.md` 的第 3 步分流到本流程，完成 jar 包坐标解析后再回到主流程继续执行。

## 目标

- 识别 Maven 类型模板并提取产物坐标信息
- 将 Maven 产物信息回填到主流程的综合确认
- 避免重复定义分支处理、发起构建和监控逻辑

## 前置条件

- 已安装 build-cli（见 SKILL.md 前置依赖）
- 已登录：`build-cli login`
- 已从 workflow-build 第 3 步确认 `DeployType: Maven`
- 本地仓库可访问 pom.xml 文件

## 详细流程

### 1) 确认 DeployType（从 `workflow-build.md` 流入）

本流程由 workflow-build 第 3 步分流进入，前提条件：

```bash
build-cli template detail -r "<release_id>" -t "<template_id>"
```

从输出中提取 `DeployType` 字段：

- `DeployType: Maven` → 继续本流程
- `DeployType: AutoDeploy` 或其他 → 回到 `workflow-build.md` 常规流程

```bash
# 同时将 deploy_type 写入缓存（selected-release-template.json）
# deploy_type = "Maven"
```

### 2) 提取 Maven 产物坐标

#### 2.1 读取 MavenOptions

从 `build-cli template detail` 输出中获取 `MavenOptions` 段落：

```
MavenOptions:
  java_version: 8
  pom_path: <name>
  work_dir: <dir>
  pom_file: （如有）
  ...
```

以下是 `MavenOptions` 的完整参数说明（参考：[Maven 参数对照表](https://km.sankuai.com/collabpage/327690462)）：

| 参数 | 对应 mvn 参数 | 默认值 | 说明 |
|------|-------------|--------|------|
| `pom_path` | `-pl` | `./` | 指定发布的 submodule。支持：单个、逗号分隔多个、`./` 父 module、`_all_project_list` 所有 |
| `pom_file` | `-f` | 无 | 非标准 pom.xml 文件名场景 |
| `work_dir` | — | `./` | mvn 命令执行目录 |
| `java_version` | — | `8` | JDK 版本 |
| `maven_offline` | — | `false` | true 时使用 Maven 线下仓库 |
| `maven_version` | — | `3.9.5` | mvn 版本 |
| `thrift_version` | — | `0.8.0` | 项目使用的 thrift 版本，支持：0.8.0, 0.9.0, 0.9.1 |
| `source_jar` | `source:jar` | `false` | 设为 `true` 时使用 source 插件发布源码包 |
| `compile_test` | — | `false` | `false` 时使用 `-Dmaven.test.skip`，`true` 时使用 `-DskipTests`（编译测试类但不执行） |
| `tools` | — | 无 | 构建环境安装指定工具，格式：`tool1[:version1][,tool2[:version2]]...`，例如 `gcc,make,golang:1.18.9`。注意：jdk、maven、thrift 不要在这里配置 |
| `deps_tools` | — | 无 | 顺序安装指定工具，格式同 tools。系统解析工具后放到 build->deps，在 tools 安装完成后顺序安装 |
| `profile` | `-P` | `""` | 指定 mvn 编译使用的 profile |

> **注意**：需要将参数设置在构建模板的【Maven参数】或部署模板的【部署参数】位置。Devtools ToMaven 发布项采用前者即 Maven 参数。

#### 2.2 识别产物坐标

根据 `work_dir`、`pom_path` 和 `pom_file` 先定位目标 pom，再识别最终要发布的 `groupId:artifactId:version`。

**定位原则**：
1. `work_dir` 是 mvn 命令的执行目录（相对于仓库根目录）
2. `pom_path` 是 Maven `-pl` 参数指定的模块路径
3. 默认 pom 文件路径可按 `<work_dir>/<pom_path>/pom.xml` 推断：
   - 若 `pom_path` 为 `./`，则看 `<work_dir>/pom.xml`
   - 若 `pom_file` 有值，则文件名以 `pom_file` 为准

**识别原则**：
- 文档的目标是帮助 Agent 识别出最终要发布的坐标，而不是规定唯一解析手段
- Maven 项目的 pom 结构差异很大，**不能假设单一正则或固定步骤一定覆盖所有项目**
- Agent 应根据当前项目结构，自主选择最合适的识别方式；若无法可靠判断，应明确标记为“需用户确认”

**可选方式 1：直接读取 pom 内容并做简单匹配**

适用于结构简单、坐标标签直接声明在目标 pom 中的场景。可作为最简单示例，但**不能默认适用于所有项目**。

```bash
# 示例：从目标 pom 中直接提取 artifactId
sed -n 's|.*<artifactId>\([^<]*\)</artifactId>.*|\1|p' "<target_pom>" | sed -n '1p'
```

正则/文本匹配仅适合简单场景；若遇到属性引用、parent 继承、多模块聚合、profile、非标准结构等情况，Agent 应改用更合适的方式，而不是机械套用该示例。

**可选方式 2：利用 Maven 自身能力识别有效值**

在项目结构复杂、存在继承或属性展开时，可优先考虑 Maven 自身能力来确认有效坐标。例如：

```bash
mvn -q -f "<target_pom>" help:evaluate -Dexpression=project.groupId -DforceStdout
mvn -q -f "<target_pom>" help:evaluate -Dexpression=project.artifactId -DforceStdout
mvn -q -f "<target_pom>" help:evaluate -Dexpression=project.version -DforceStdout
```

这类方式通常比简单正则更可靠，但是否可用、是否足够准确，仍需 Agent 结合当前项目实际判断。

**坐标解析展示**：

识别出产物坐标后，在综合确认环节展示解析结果：
- 展示每个坐标的当前值和来源（例如：直接声明、属性展开、parent 继承、Maven 求值等）
- 由用户确认坐标准确性，如有问题可手动修正

**release 版本强提醒**：

- 若解析出的 `version` 为 release 版本（通常指**不以 `-SNAPSHOT` 结尾**的稳定版本），必须显式提醒用户：
  - release 版本包不可覆盖
  - 同一版本通常只能 deploy 一次
  - 发起构建前必须再次确认版本号无误
- 该提醒应出现在主流程综合确认的 Maven 信息区域中，不能省略

##### Agent 判断准则

当直接读取目标 pom 无法可靠得出结果时，Agent 应继续判断更合适的方式，例如：

- 标签值是否为 `${...}`，需要结合 `<properties>` 或 Maven 求值确认
- 坐标是否来自 `<parent>` 继承，而非当前 pom 直接声明
- 当前模板是否指向多模块、聚合模块或 `_all_project_list`
- 当前项目是否存在非标准 pom 文件名、非标准目录结构或 external parent

如果经过判断仍无法可靠确认最终发布坐标，应停止继续猜测，并在综合确认中明确标注“需用户确认”。

**示例：parent pom 继承场景**

```xml
<project>
  <parent>
    <groupId><parent_group_id></groupId>
    <artifactId><parent_artifact_id></artifactId>
    <version><parent_version></version>
  </parent>
  <artifactId><artifact_id></artifactId>
</project>
```

解析结果示例：

| 字段 | 值 | 来源 |
|------|-----|------|
| groupId | `<group_id>` | parent 继承 |
| artifactId | `<artifact_id>` | 直接声明 |
| version | `<version>` | parent 继承 |

**MavenOptions 默认值规则**：

| 字段 | 默认值 | 说明 |
|------|--------|------|
| `work_dir` | `./` | mvn 命令执行目录（相对于仓库根） |
| `pom_path` | `./` | Maven `-pl` 参数指定的模块路径 |
| `java_version` | `8` | JDK 版本 |
| `maven_offline` | `false` | true 时使用 Maven 线下仓库 |
| `maven_version` | `3.9.5` | mvn 版本 |
| `maven_settings` | 空 | Maven settings.xml 路径 |
| `pom_file` | 空 | 指定 pom 文件名（默认 pom.xml） |

#### 2.3 多模块处理

当 `pom_path` 包含多个模块（逗号分隔）时：
- 对每个模块分别解析坐标
- 展示所有模块的坐标信息
- `_all_project_list` 时：从根 pom.xml 的 `<modules>` 中读取模块列表，逐一解析
- 多模块场景下，同样由 Agent 判断最适合的识别方式，不要求所有模块都使用同一种固定手段

### 3) 回填主流程综合确认（Maven 信息区域）

本流程只负责准备 Maven 信息区域，真正的综合确认和发起构建，统一回到 `workflow-build.md` 执行。

#### 情况 A: 坐标解析完成

将以下 Maven 信息块插入 `workflow-build.md` 的综合确认中：

```
📦 Maven 发布信息:
   产物坐标: <group_id>:<artifact_id>:<version>
   pom_path: <pom_path>  (Maven -pl 参数)
   work_dir: <work_dir>  (mvn 执行目录)
   坐标已识别
   <release_version_warning_if_needed>
```

#### 情况 B: 坐标需确认

若解析结果仍需人工核对，则插入以下 Maven 信息块：

```
📦 Maven 发布信息:
   产物坐标: <group_id>:<artifact_id>:<version>
   pom_path: <pom_path>
   work_dir: <work_dir>
   以下坐标需确认:
      <field>: <current_value> (来源: <source>)
   请确认或修正: <field>=<correct_value>
   <release_version_warning_if_needed>
```

#### 情况 C: 多模块发布

```
📦 Maven 发布信息:
   模块 1: <group_id_1>:<artifact_id_1>:<version_1>
   模块 2: <group_id_2>:<artifact_id_2>:<version_2>
   pom_path: <pom_path_1>,<pom_path_2>
   work_dir: <work_dir>
   所有坐标已识别
   若任一模块为 release 版本（非 `-SNAPSHOT`），同样需要显式提醒“release 版本包不可覆盖，只能 deploy 一次”
```

### 4) 返回 `workflow-build.md` 继续执行

完成 Maven 信息解析后，回到 `references/workflow-build.md`：

1. 将坐标信息写入步骤 3.4 的 📦 Maven 发布信息区域
2. 在同一次综合确认中，让用户一并确认：
   - 即将发布的 jar 包坐标是否符合要求
   - 若为 release 版本，用户是否已知悉“不可覆盖，只能 deploy 一次”
3. 继续执行主流程的步骤 4、5、6、7，不在本文档重复定义

## 交互清单

| 节点 | 确认内容 | 例外情况 |
|------|----------|----------|
| 坐标确认 | 展示解析结果，由用户确认坐标准确性 | 无 |
| 主流程综合确认 | Maven 发布信息 | 统一在 `workflow-build.md` 中执行 |

## 缓存更新

- 在用户确认模板选择后，将 `deploy_type` 写入 `selected-release-template.json`
- `deploy_type` 值从 `build-cli template detail` 输出的 `DeployType` 字段获取

## 注意事项

- `pom_path` 是 Maven `-pl` 参数，不是文件系统路径。支持的格式：单个 submodule、逗号分隔、`./` 父 module、`_all_project_list` 所有模块
- `pom_file` 是 Maven `-f` 参数，用于非标准 pom.xml 文件名场景
- `work_dir` 是 mvn 命令的执行目录，基于项目根目录的相对路径
- 当 `pom_path` 为 `_all_project_list` 时，生成的 mvn 命令无 `-pl` 参数
- 建议在部署 submodule 的同时将 parent 也部署上去，否则引用 submodule 时可能报错
- release 版本（非 `-SNAPSHOT`）通常不可覆盖，同一版本只能 deploy 一次；确认阶段必须显式提醒用户
- Maven 参数完整对照表见：https://km.sankuai.com/collabpage/327690462

## 相关文档

- build-cli 用法：`references/build-cli-usage.md`
- 完整构建流程：`references/workflow-build.md`
- 失败修复流程：`references/workflow-fix.md`
- 缓存约定：`references/cache-structure.md`
- Maven 参数对照表：https://km.sankuai.com/collabpage/327690462