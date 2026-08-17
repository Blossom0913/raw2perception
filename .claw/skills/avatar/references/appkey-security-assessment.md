---
name: appkey-security-assessment
description: Avatar 平台服务安全评估子 Skill。支持自助完成服务安全评估（SDL 安全评估），通过调用 pixiu 接口提交评估申请。当用户提到：安全评估、SDL评估、自助安全评估、提交安全评估、发起安全评估、安全合规评估 等时激活。

metadata:
  skillhub.creator: "zhaozhifan02"
  skillhub.version: "V1"

skill-dependencies:
  mtsso-skills-official:
    audience:
      - "60921859"
---

# Avatar 服务安全评估

通过 curl 直接调用 pixiu 接口完成服务安全评估（SDL 安全评估）申请。

> **鉴权说明**：本 Skill 依赖 `mtsso-skills-official` 进行 SSO 鉴权。

---

## SSO 认证

每次操作前先获取 token，优先检查 mtsso agent 凭据：

```bash
has_creds=false
[ -n "$AGENT_SSO_CLIENT_ID" ] && has_creds=true
[ -f "$HOME/.openclaw/sso/agent_info" ] && has_creds=true
[ -f "/root/.openclaw/sso/agent_info" ] && has_creds=true
```

**有凭据 → mtsso**：
```bash
user_access_token=$(npx mtsso-moa-local-exchange --audience "60921859" 2>/dev/null | jq -r '.access_token // empty')
```

**无凭据 → sso-auth-cli**：
```bash
AVATAR_BASE_URL="https://avatar.mws.sankuai.com"
user_access_token=$(npx --yes --registry=http://r.npm.sankuai.com @dp/sso-auth-cli "${AVATAR_BASE_URL}" 2>/dev/null | head -1)
```

同一会话内 token 可复用，无需每步重新获取。

---

## 操作流程

### 步骤一：获取服务详情

通过服务详情接口获取提交安全评估所需的基础参数：

```bash
curl -s --max-time 10 -X GET "https://avatar.mws.sankuai.com/api/v2/avatar/appkey/{appkey}/detail" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl"
```

从返回值中提取以下字段，用于构造评估请求：

| 安全评估字段 | 取自服务详情 | 提取路径 |
|------------|-----------|---------|
| `appName` | 应用中文名 | `.data.applicationChName` |
| `appKey` | 服务标识 | `.data.appkey` |
| `department` | BG 组织 ID | `.data.tree.bg.id` 或 `.data.team.orgId` 取 BG 层级 |
| `bgId` | BG ID | 同 `department` |
| `buId` | BU ID | `.data.team.orgId` 取 BU 层级 |
| `bgName` | BG 名称 | `.data.tree.bg.name` 或从 `team.orgName` 解析第二段 |
| `buName` | BU 名称 | 从 `team.orgName` 解析第三段 |
| `responsiblePerson` | 研发负责人（取第一个） | `.data.rdAdmin[0].loginName` |
| `onlineTime` | 上线时间（三天后） | 格式 `YYYY/MM/DD`，用当前日期 + 3 天 |

> 若某字段无法从服务详情获取，使用下方默认值表中的默认值。

### 步骤二：向用户确认评估信息

提交前向用户展示将要提交的核心信息：

```
即将为服务 {appkey} 发起安全评估，请确认：

  应用名称：{appName}
  服务 Appkey：{appKey}
  研发负责人：{responsiblePerson}
  上线时间：{onlineTime}
  BG/BU：{bgName} / {buName}

确认提交？
```

### 步骤三：获取 pixiu token

pixiu 使用独立的 SSO client（`ead72ace20`），鉴权方式为请求头 `access-token` + `client-id`，**不是** Cookie。

用 sso-auth-cli 针对 pixiu 域名获取 token：

```bash
pixiu_token=$(npx --yes --registry=http://r.npm.sankuai.com @dp/sso-auth-cli "https://pixiu.sankuai.com" 2>/dev/null | head -1)
```

若上述方式失败（本地无 agent 凭据），可尝试：

```bash
pixiu_token=$(npx mtsso-moa-local-exchange --audience "ead72ace20" 2>/dev/null | jq -r '.access_token // empty')
```

若两种方式均失败，提示用户从浏览器 pixiu.sankuai.com 的请求头中复制 `access-token` 值。

### 步骤四：提交安全评估

```bash
curl -s --max-time 30 -X POST "https://pixiu.sankuai.com/bpm/api/v1/plusAssess/add" \
  -H "Content-Type: application/json" \
  -H "access-token: ${pixiu_token}" \
  -H "client-id: ead72ace20" \
  -H "X-Requested-With: XMLHttpRequest" \
  -H "X-Client: agent-curl" \
  -d '{
    "plusAssessBase": {
      "appName": "<从服务详情获取>",
      "appKey": "<appkey>",
      "department": "<bgId>",
      "bgId": "<bgId>",
      "buId": "<buId>",
      "bgName": "<bgName>",
      "buName": "<buName>",
      "responsiblePerson": "<rdAdmin[0].loginName>",
      "onlineTime": "<YYYY/MM/DD>",
      "appType": "e",
      "appFlag": "view",
      "isMobile": "n",
      "mobileType": "",
      "isRelatedPersonalInfo": "n",
      "isUseValidate": "n",
      "isHaveAccount": "n",
      "isJoinBusiness": "n",
      "isHaveSensitiveInfo": "n",
      "publisherIdentity": "f"
    },
    "sdlAuditBase": {
      "isDeleteTestPage": "",
      "isUseImpersonal": "",
      "isUseStruts": "",
      "faceUser": [],
      "isUseAuth": "",
      "isUseAuthend": "",
      "isUseInterfaceAuth": "",
      "isUploadFile": "",
      "isUseSqlInjection": "",
      "isSecretKeyReport": "",
      "isSafetyVerify": "",
      "isFinishedRectify": ""
    },
    "sdlAuditView": {
      "majorFunc": "",
      "isUseAuthWatermark": "",
      "isAssessAW": "",
      "isAccessSUUI": "",
      "isAccessWM": "",
      "selectDataType": [],
      "dataTypeOther": "",
      "specificData": "",
      "sensitiveOpt": "",
      "sensitiveOptDetail": "",
      "castSensitiveData": "",
      "castSensitiveDataInfo": "",
      "dataOpt": [],
      "otherOpt": "",
      "isHaveLog": "",
      "haveLogType": [],
      "logName": "",
      "accessMTName": "",
      "hiveTableName": "",
      "upperSys": "",
      "lowerSys": ""
    },
    "sdlAuditInterface": {
      "interfaceFunc": "",
      "interfaceType": "",
      "httpInterfaceType": "",
      "selectDataType": [],
      "dataTypeOther": "",
      "specificData": "",
      "sensitiveData": "",
      "sensitiveDataDetail": "",
      "isUseAuthend": "",
      "authendDetail": "",
      "interfaceMonitor": "",
      "monitorDetail": "",
      "isHaveLog": "",
      "haveLogType": [],
      "logName": "",
      "accessMTName": "",
      "hiveTableName": "",
      "upperSys": "",
      "lowerSys": "",
      "isConcurrentLock": "",
      "isIterator": ""
    },
    "contentSecurity": {
      "companyType": "",
      "clientType": "",
      "fileType": "",
      "isNeedApprove": "",
      "contentType": "",
      "picQualityExamine": "",
      "contentEffect": "",
      "isContentApprove": "",
      "processOrder": "",
      "contentShowOrder": "",
      "contentVisible": "",
      "isForwardResult": "",
      "timeSelected": "",
      "respAbility": "",
      "plusMode": "",
      "recoveryAbility": "",
      "departApply": "",
      "departApplyScene": "",
      "examineOrder": "",
      "iterationOrder": "",
      "isSendOut": "",
      "sendObject": "",
      "otherContent": ""
    },
    "sdlAuditViewSub": {
      "majorFunc": "",
      "isUseAuthWatermark": "",
      "selectDataType": [],
      "specificData": "",
      "sensitiveOpt": "",
      "castSensitiveData": "",
      "dataOpt": "",
      "isHaveLog": "",
      "sysLog": "",
      "upperSys": "",
      "lowerSys": ""
    },
    "sdlAuditInterfaceSub": {
      "interfaceFunc": "",
      "interfaceType": "",
      "selectDataType": [],
      "specificData": "",
      "sensitiveData": "",
      "isUseAuthend": "",
      "interfaceMonitor": "",
      "isHaveLog": "",
      "interfaceLog": "",
      "upperSys": "",
      "lowerSys": "",
      "isConcurrentLock": "",
      "isIterator": ""
    },
    "bizSec": {
      "isBizSec": false,
      "isRiskOk": "",
      "isSensitiveData": "",
      "isCheckOk": "",
      "isbackendData": "",
      "isTestRisk": "",
      "isTestNotice": "",
      "isEnvOk": "",
      "isProcessOk": "",
      "isMtsi": "",
      "isUploadYoda": "",
      "isBindMobile": "",
      "isDesensitization": "",
      "isMeituanAccount": "",
      "isNotDoubleUse": "",
      "isNotZeroPay": "",
      "isRiskNotice": "",
      "isDifTerminal": "",
      "isDifView": "",
      "isCheckStatus": "",
      "isBackendSensitiveData": "",
      "isBackendDataCheck": "",
      "isRiskSdk": "",
      "isNewVersionSdk": "",
      "isEncrypt": "",
      "isRightWxUser": ""
    },
    "moreInfo": {
      "languageList": [<语言序号，从服务详情 serviceType 匹配，默认 9>],
      "languages": "<语言序号字符串，同上>",
      "languageOther": "",
      "frontStack": "",
      "backStack": "",
      "designWiki": "https://km.sankuai.com/space/<appName>",
      "technologyWiki": "https://km.sankuai.com/space/<appName>",
      "thirdSystem": 2,
      "havaBpm": 0,
      "haveTest": 1,
      "testReason": ""
    }
  }'
```

### 步骤五：处理返回结果

- 成功（`code=0`）：
  ```
  ✅ 服务 {appkey} 安全评估已提交成功

  如需查看评估进度，请前往 Pixiu 安全平台：
  https://pixiu.sankuai.com
  ```
- 失败：展示 `message` 字段中的错误信息，提示用户检查参数或联系安全团队

---

## 参数说明

### plusAssessBase 动态字段（从服务详情获取）

| 字段 | 说明 | 取值来源 |
|------|------|---------|
| `appName` | 应用中文名 | `.data.applicationChName` |
| `appKey` | 服务 Appkey | 用户输入 |
| `department` / `bgId` | BG 组织 ID | `.data.tree.bg` 的 ID，或从 `orgIdPath` 取第二段 |
| `buId` | BU 组织 ID | 从 `orgIdPath` 取第三段 |
| `bgName` | BG 名称 | 从 `orgName` 解析（如"基础研发平台"） |
| `buName` | BU 名称 | 从 `orgName` 解析（如"基础技术部"） |
| `responsiblePerson` | 研发负责人 mis | `.data.rdAdmin[0].loginName` |
| `onlineTime` | 上线时间 | 使用当天日期，格式 `YYYY/MM/DD` |

### plusAssessBase 固定默认值

| 字段 | 默认值 | 说明 |
|------|--------|------|
| `appType` | `"e"` | 应用类型：企业内部应用 |
| `appFlag` | `"view"` | 应用标记 |
| `isMobile` | `"n"` | 非移动端 |
| `mobileType` | `""` | 移动端类型（空） |
| `isRelatedPersonalInfo` | `"n"` | 不涉及个人信息 |
| `isUseValidate` | `"n"` | 不使用验证码 |
| `isHaveAccount` | `"n"` | 无账号体系 |
| `isJoinBusiness` | `"n"` | 不涉及业务 |
| `isHaveSensitiveInfo` | `"n"` | 无敏感信息 |
| `publisherIdentity` | `"f"` | 发布者身份 |

### moreInfo 默认值

| 字段 | 默认值 | 说明 |
|------|--------|------|
| `languageList` | 从服务详情动态获取 | 语言序号数组，取自 `.data.serviceType`，匹配下方语言映射表，匹配不到默认 `[9]` |
| `languages` | 从服务详情动态获取 | 语言序号字符串，与 `languageList[0]` 一致 |
| `frontStack` | `""` | 前端技术栈 |
| `backStack` | `""` | 后端技术栈 |
| `designWiki` | `"https://km.sankuai.com/space/{appName}"` | 设计文档，appName 取自服务详情 `.data.applicationName` |
| `technologyWiki` | `"https://km.sankuai.com/space/{appName}"` | 技术文档，同上 |
| `thirdSystem` | `2` | 第三方系统 |
| `havaBpm` | `0` | 是否有 BPM |
| `haveTest` | `1` | 是否有测试 |

> 其余字段（`sdlAuditBase`、`sdlAuditView`、`sdlAuditInterface`、`contentSecurity`、`sdlAuditViewSub`、`sdlAuditInterfaceSub`、`bizSec`）均使用空字符串/空数组/false 作为默认值，按示例提交即可。

---

## 注意事项

- **确认后执行**：提交前必须向用户展示关键信息并确认
- **onlineTime 默认三天后**：格式为 `YYYY/MM/DD`，用 `python3 -c "from datetime import date, timedelta; d=date.today()+timedelta(days=3); print(d.strftime('%Y/%m/%d'))"` 动态生成
- **语言映射**：从服务详情 `.data.serviceType`（如 `Code: Java`）中提取语言关键词，按下表匹配序号；匹配不到默认 `9`（其他）：

  | 序号 | 语言 |
  |------|------|
  | 1 | C/C++ |
  | 2 | JAVA / Java |
  | 3 | PYTHON / Python |
  | 4 | Node.js / NodeJS / node |
  | 5 | PHP |
  | 6 | GO / Go / Golang |
  | 7 | RUBY / Ruby |
  | 8 | SCALA / Scala |
  | 9 | 其他（默认） |

- **orgIdPath 解析**：服务详情返回的 `team.orgIdPath` 格式为 `88888/bgId/buId/...`，取第二段为 bgId，第三段为 buId
- **bgName/buName 解析**：从 `team.orgName` 按 `/` 分割，通常第二段为 BG 名，第三段为 BU 名