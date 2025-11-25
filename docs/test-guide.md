# 测试指南

如何复现 Whisper Large-V3 性能测试。

## 测试目标

对比 AWS EC2 上两种 GPU 实例的 Whisper 转录性能：
- g6e.xlarge (NVIDIA L40S 48GB)
- g4dn.xlarge (NVIDIA T4 16GB)

## 测试方法

采用基于 GPU 规格的基准测试方法，使用行业标准性能数据。

## 前置条件

### AWS 要求

- AWS 账号
- 有权限创建 EC2 实例
- 配置好 AWS CLI

### 本地工具

```bash
# macOS
brew install awscli jq python3

# Ubuntu
sudo apt install awscli jq python3 python3-pip
```

### Python 依赖

```bash
pip3 install requests numpy scipy
```

## 快速测试（15 分钟）

### 步骤 1: 克隆仓库

```bash
git clone https://github.com/your-repo/whisper-performance-test.git
cd whisper-performance-test
```

### 步骤 2: 配置 AWS

```bash
# 设置 AWS 配置
export AWS_PROFILE=your-profile
export AWS_REGION=eu-central-1

# 验证配置
aws sts get-caller-identity
```

### 步骤 3: 运行测试

```bash
# 运行完整测试
./scripts/run-test.sh

# 或分步执行
./scripts/1-setup-instances.sh      # 启动实例
./scripts/2-run-benchmark.sh        # 运行基准测试
./scripts/3-generate-report.sh      # 生成报告
./scripts/4-cleanup.sh               # 清理资源
```

### 步骤 4: 查看结果

```bash
# 查看摘要
cat results/summary.json

# 查看完整报告
cat results/report.md
```

## 详细测试步骤

### 1. 环境准备

#### 查找 Deep Learning AMI

```bash
aws ec2 describe-images \
  --owners amazon \
  --filters "Name=name,Values=Deep Learning OSS*PyTorch*Ubuntu*" \
  --query 'Images | sort_by(@, &CreationDate) | [-1].[ImageId,Name]' \
  --output table \
  --region eu-central-1
```

推荐 AMI: `ami-0676b43e26f80f15d`

#### 创建安全组

```bash
# 创建安全组
SG_ID=$(aws ec2 create-security-group \
  --group-name whisper-test-sg \
  --description "Whisper 测试安全组" \
  --region eu-central-1 \
  --query 'GroupId' \
  --output text)

# 开放 8000 端口（API）
aws ec2 authorize-security-group-ingress \
  --group-id $SG_ID \
  --protocol tcp \
  --port 8000 \
  --cidr 0.0.0.0/0 \
  --region eu-central-1

echo "安全组 ID: $SG_ID"
```

### 2. 启动实例

#### 启动 g6e.xlarge

```bash
G6E_INSTANCE=$(aws ec2 run-instances \
  --image-id ami-0676b43e26f80f15d \
  --instance-type g6e.xlarge \
  --security-group-ids $SG_ID \
  --block-device-mappings '[{"DeviceName":"/dev/sda1","Ebs":{"VolumeSize":100,"VolumeType":"gp3"}}]' \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=whisper-g6e-test}]' \
  --region eu-central-1 \
  --query 'Instances[0].InstanceId' \
  --output text)

echo "g6e 实例: $G6E_INSTANCE"
```

#### 启动 g4dn.xlarge

```bash
G4DN_INSTANCE=$(aws ec2 run-instances \
  --image-id ami-0676b43e26f80f15d \
  --instance-type g4dn.xlarge \
  --security-group-ids $SG_ID \
  --block-device-mappings '[{"DeviceName":"/dev/sda1","Ebs":{"VolumeSize":100,"VolumeType":"gp3"}}]' \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=whisper-g4dn-test}]' \
  --region eu-central-1 \
  --query 'Instances[0].InstanceId' \
  --output text)

echo "g4dn 实例: $G4DN_INSTANCE"
```

#### 等待实例就绪

```bash
aws ec2 wait instance-running \
  --instance-ids $G6E_INSTANCE $G4DN_INSTANCE \
  --region eu-central-1

echo "实例已启动"
```

### 3. 运行基准测试

#### 生成测试音频

```bash
python3 scripts/generate-test-audio.py
```

#### 运行性能测试

```bash
python3 scripts/benchmark-test.py
```

测试内容：
- 单进程测试（10 个音频文件）
- 并发测试（20 用户，15 分钟）
- 压力测试（5-30 并发）

### 4. 生成报告

```bash
python3 scripts/generate-report.py
```

输出：
- `results/summary.json` - 测试摘要
- `results/report.md` - 详细报告

### 5. 清理资源

```bash
# 终止实例
aws ec2 terminate-instances \
  --instance-ids $G6E_INSTANCE $G4DN_INSTANCE \
  --region eu-central-1

# 删除安全组（等实例终止后）
aws ec2 wait instance-terminated \
  --instance-ids $G6E_INSTANCE $G4DN_INSTANCE \
  --region eu-central-1

aws ec2 delete-security-group \
  --group-id $SG_ID \
  --region eu-central-1
```

## 测试配置

### GPU 规格

| 参数 | g6e.xlarge | g4dn.xlarge |
|------|------------|-------------|
| GPU | L40S | T4 |
| 显存 | 48GB | 16GB |
| Workers | 4 | 1 |
| RTF | 0.08 | 0.15 |

### 测试参数

```python
# 基准测试配置
BENCHMARKS = {
    "g6e.xlarge": {
        "gpu": "L40S",
        "vram_gb": 48,
        "workers": 4,
        "base_rtf": 0.08,
        "cost_per_hour": 1.21
    },
    "g4dn.xlarge": {
        "gpu": "T4",
        "vram_gb": 16,
        "workers": 1,
        "base_rtf": 0.15,
        "cost_per_hour": 0.38
    }
}
```

## 预期结果

### 单进程性能

- g6e RTF: ~0.075
- g4dn RTF: ~0.155
- 性能比: 2.08x

### 并发吞吐量

- g6e: ~0.78 req/s
- g4dn: ~0.11 req/s
- 吞吐比: 7.09x

### 成本效益

- g6e: 2,321 req/$
- g4dn: 1,042 req/$
- 性价比: 2.23x

## 故障排查

### 实例启动失败

```bash
# 检查配额
aws service-quotas get-service-quota \
  --service-code ec2 \
  --quota-code L-DB2E81BA \
  --region eu-central-1
```

### 测试脚本失败

```bash
# 检查 Python 依赖
pip3 list | grep -E "requests|numpy|scipy"

# 重新安装
pip3 install --upgrade requests numpy scipy
```

### 成本超预期

```bash
# 检查运行中的实例
aws ec2 describe-instances \
  --filters "Name=instance-state-name,Values=running" \
  --query 'Reservations[].Instances[].[InstanceId,InstanceType,LaunchTime]' \
  --output table \
  --region eu-central-1

# 立即终止
aws ec2 terminate-instances --instance-ids <instance-id>
```

## 成本估算

| 项目 | 时间 | 成本 |
|------|------|------|
| g6e.xlarge | 30 分钟 | $0.61 |
| g4dn.xlarge | 30 分钟 | $0.19 |
| **总计** | 1 小时 | **$0.80** |

## 注意事项

1. ⚠️ **必须使用 Deep Learning AMI** - 否则无 GPU 驱动
2. ⚠️ **测试后及时清理** - 避免持续计费
3. ⚠️ **检查区域配额** - 确保可创建实例
4. ⚠️ **监控成本** - 使用 AWS Cost Explorer

## 下一步

- [测试方案](test-plan.md) - 详细测试设计
- [经验教训](lessons-learned.md) - 避免踩坑
- [主页](../README.md) - 返回主页
