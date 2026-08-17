#!/bin/bash
# ============================================================================
# Hope 训练脚本模板（VLM / swift sft，参考 qwen3vl 实跑脚本）
# 注释标【必填】的项必须改成你自己的路径/取值，标【可改】的项可按实验调整；
# 没有标记的为分布式样板与团队默认，一般保持不动。
# 依赖同目录 json_parser.py 解析 cluster spec，ds_config/ 提供 deepspeed 配置。
# ============================================================================
set -e

# ===== 分布式信息解析（样板，一般无需改动）=====
cluster_spec=${AFO_ENV_CLUSTER_SPEC//\"/\\\"}
echo "cluster spec is $cluster_spec"
eval worker_list=`python json_parser.py worker`
worker_strs=(${worker_list//,/ })
master=${worker_strs[0]}
master_strs=(${master//:/ })
master_addr=${master_strs[0]}
eval node_rank=`python json_parser.py index`
echo "node rank is $node_rank, master addr is $master_addr"

# ===== Conda 环境 =====
# 【可改】这行 source activate 的环境才是训练【实际生效】的 conda 环境，
# 会覆盖 train.hope 里 [conda] 段指向的占位包。下面默认是 hadoop-tagcv 组的
# 共享 swift 环境（组内可直接用）；跨组 / 无此路径权限 / 该环境被删时，
# 换成你自己或团队的 swift 环境路径。
source activate /mnt/dolphinfs/hdd_pool/docker/user/hadoop-tagcv/cuizhaolin/anaconda/envs/swift3.9
echo "env activated"

# ===== 分布式拓扑 =====
# 【可改】节点数，需与 train.hope 里 workers 一致
NNODES=1
# 【可改】每节点 GPU 卡数，需与 train.hope 里 worker.gcores80g 一致
GPUS_PER_NODE=4
NODE_RANK=$node_rank          # 从 job 环境解析，勿改
MASTER_ADDR=$master_addr      # 从 job 环境解析，勿改
MASTER_PORT=16765            # k8s 不解析 port，手动指定一个固定端口即可
export NNODES
export NPROC_PER_NODE=${GPUS_PER_NODE}
export NODE_RANK
export MASTER_ADDR
export MASTER_PORT

# ===== 训练超参与路径 =====
# 【必填】基座模型绝对路径
MODEL="/path/to/base_model"
# 【必填】训练集 json 绝对路径
DATA="/path/to/trainset.json"
# 【必填】产出 / checkpoint 保存目录
SAVE="/path/to/output_dir"
# 【可改】训练轮数
NUM_EPOCH=6
# 【可改】单卡 batch size
BS=8

# ===== 训练命令 =====
# 注：swift 参数里的【可改】项已在下方逐行用上一行注释标出；续行符 `\` 后不能加注释。
IMAGE_MAX_TOKEN_NUM=768 swift sft \
    --model $MODEL \
    --model_type qwen3_vl \
    --dataset $DATA \
    --output_dir $SAVE \
    --num_train_epochs $NUM_EPOCH \
    --split_dataset_ratio 0 \
    --train_type full \
    --torch_dtype bfloat16 \
    --freeze_vit True \
    --per_device_train_batch_size $BS \
    --gradient_accumulation_steps 1 \
    --save_strategy epoch \
    --save_total_limit 6 \
    --attn_impl flash_attn \
    --learning_rate 1e-5 \
    --weight_decay 0.1 \
    --adam_beta2 0.95 \
    --warmup_ratio 0.01 \
    --lr_scheduler_type cosine \
    --gradient_checkpointing True \
    --max_length 4096 \
    --lazy_tokenize True \
    --deepspeed ./ds_config/ds_config_zero3_offload.json

# swift sft 关键参数说明（要改在上面对应行直接改值）：
#   --model_type    【可改】模型类型，如 qwen2_vl / qwen3_vl
#   --train_type    【可改】full 全参 / lora 低秩
#   --freeze_vit    【可改】是否冻结视觉塔
#   --learning_rate 【可改】学习率
#   --max_length    【可改】最大序列长度
#   --deepspeed     【可改】deepspeed 配置（ds_config 下 zero2 / zero3 / offload 任选）
# 训练后如需自动推理评测，可在此追加推理脚本（参考团队 infer 脚本）。
