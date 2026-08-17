# 步骤三：本地代码编写及调用

## 执行环境

SSH CodeLab30，项目路径由用户提供，默认基础路径：
```
/mnt/dolphinfs/hdd_pool/docker/user/hadoop-tagcv/renrui/service_pytorch_serving/
```

## Git SSH Key

所有 git 操作必须使用：
```bash
GIT_SSH_COMMAND='ssh -i ~/.ssh/keys_renrui06 -o StrictHostKeyChecking=no'
```

## 操作流程

### 1. 克隆空仓库

```bash
ssh CodeLab30 "cd {项目基础路径} && GIT_SSH_COMMAND='ssh -i ~/.ssh/keys_renrui06 -o StrictHostKeyChecking=no' git clone ssh://git@git.sankuai.com/vision-imageunderstanding/{repo_name}.git"
```

### 2. 从参考服务复制代码框架

默认参考服务：`tagcv-serving-shangzeng-jidarecog-rr`

```bash
ssh CodeLab30 "cd {项目基础路径} && cp -r tagcv-serving-shangzeng-jidarecog-rr/{cmd,manifest.yaml,server.py,local_test.py} {repo_name}/"
```

需要复制的关键文件：
| 文件 | 说明 |
|------|------|
| `server.py` | 主服务代码，**需要修改** |
| `local_test.py` | 本地测试脚本，**需要修改** |
| `cmd/` | 启动脚本和依赖配置目录 |
| `cmd/requirement.txt` | Python 依赖列表，**需要修改** |
| `manifest.yaml` | 部署描述文件 |

### 3. 修改 server.py

关键修改点：
- **appkey**：替换为步骤二申请到的 appkey
- **业务逻辑**：编写实际的推理/处理代码
- **requestData / responseData**：输入输出内容**必须是字符串形式**

```python
# requestData 和 responseData 的值都必须是 str
# 正确：
responseData = {"result": json.dumps(output)}
# 错误：
responseData = {"result": output}  # output 不是 str 会报错
```

### 4. 编辑 cmd/requirement.txt

- 确保所有代码中 import 的第三方库都在列表中
- **删除**代码中不使用的库，否则在机器上运行时会找不到包
- 逐行检查 import 语句与 requirement.txt 的对应关系
- **horus_tools 特殊处理**：`horus_tools` 通过 pip 安装会间接引入 `tensorflow` → `keras`，而 `keras` 在构建环境中被安全封禁。解决方案是**不要通过 pip 安装 horus_tools**，改为直接将其源码放入仓库目录：
  - 源码仓库：`ssh://git@git.sankuai.com/~zhangxu79/infra-horus-python-tools.git`
  - 操作：克隆该仓库，将其中的 `horus_tools/` 目录复制到服务仓库根目录
  - requirements.txt 中**不要包含** `horus_tools` 这一行

### 5. 本地调用测试

```bash
ssh CodeLab30 "cd {项目路径}/{repo_name} && python local_test.py"
```

`local_test.py` 中的 `call_type` 在本地测试时应设为本地模式。

**测试必须通过后才能进入下一步推送代码。** 如果测试失败，排查并修复代码后重新运行 `local_test.py`，直到测试通过。

### 6. 初始化 git 并推送（测试通过后）

> **前置条件**：步骤 5 的 `local_test.py` 测试已通过。未通过禁止推送。

```bash
ssh CodeLab30 "cd {项目路径}/{repo_name} && git checkout -b feature/{功能描述} && git add . && git commit -m 'init: 初始化服务代码' && GIT_SSH_COMMAND='ssh -i ~/.ssh/keys_renrui06 -o StrictHostKeyChecking=no' git push origin feature/{功能描述}"
```

## 注意事项

- **本地测试通过后才能推送代码**，未通过禁止 git push
- 代码里不需要用的库**务必删掉** `import xxx`，否则在机器上运行时会出现找不到包的情况
- `requirement.txt` 要和代码 import 严格对应
- `requestData` 和 `responseData` 里的内容都是**字符串形式**
