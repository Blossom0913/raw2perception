import json
import sys
import os

# 解析 hope 注入的 AFO_ENV_CLUSTER_SPEC，给训练脚本提供 worker 列表 / 当前节点 index。
# 固定基础设施文件，无需改动。


def parse(key):
    str = os.environ.get("AFO_ENV_CLUSTER_SPEC", None)
    assert str, "Error AFO_ENV_CLUSTER_SPEC"
    str_dict = json.loads(str)
    val = str_dict[key]
    if type(val) == list:
        return ",".join(val)
    else:
        return val


if __name__ == '__main__':
    print(parse(sys.argv[1]))
