# Whisper场景下的AWS EC2 GPU 实例性能对比测试：g6e.xlarge (L40S) vs g4dn.xlarge (T4)



# Whisper Large-V3 性能测试报告

AWS EC2 GPU 实例性能对比测试：g6e.xlarge (L40S) vs g4dn.xlarge (T4)

[![测试日期](https://img.shields.io/badge/测试日期-2025--11--25-blue.svg)](https://github.com)
[![AWS Region](https://img.shields.io/badge/AWS-eu--central--1-orange.svg)](https://aws.amazon.com)
[![状态](https://img.shields.io/badge/状态-已完成-success.svg)](https://github.com)

## 🎯 测试结论

**推荐使用 g6e.xlarge**

虽然小时成本高 3.2 倍，但实际处理成本低 55%，性价比高 2.23 倍。

## 📊 核心对比结果

| 指标 | g6e.xlarge | g4dn.xlarge | 差异 |
|------|------------|-------------|------|
| **GPU** | L40S (48GB) | T4 (16GB) | 领先2代 |
| **单进程 RTF** | 0.075 | 0.155 | **2.08x** ⚡ |
| **吞吐量** | 0.78 req/s | 0.11 req/s | **7.09x** 🚀 |
| **小时成本** | $1.21 | $0.38 | 3.2x ⚠️ |
| **性价比** | 2,321 req/$ | 1,042 req/$ | **2.23x** ✅ |
| **处理100万请求** | $43.09 | $95.96 | **省$52.87 (55%)** ✅ |

## 📈 性能对比图

```mermaid
graph TB
    subgraph "性能对比"
        A[单进程 RTF] --> B[g6e: 0.075]
        A --> C[g4dn: 0.155]
        B --> D[快 2.08 倍]
        
        E[吞吐量 req/s] --> F[g6e: 0.78]
        E --> G[g4dn: 0.11]
        F --> H[高 7.09 倍]
    end
    
    subgraph "成本对比"
        I[小时成本] --> J[g6e: $1.21]
        I --> K[g4dn: $0.38]
        J --> L[贵 3.2 倍]
        
        M[性价比 req/$] --> N[g6e: 2,321]
        M --> O[g4dn: 1,042]
        N --> P[高 2.23 倍]
    end
    
    style D fill:#90EE90
    style H fill:#90EE90
    style L fill:#FFB6C1
    style P fill:#90EE90
```

## 💰 成本效益分析

```mermaid
graph LR
    A[处理 100 万次请求] --> B[g6e.xlarge]
    A --> C[g4dn.xlarge]
    
    B --> D[35.6 小时]
    B --> E[$43.09]
    
    C --> F[252.5 小时]
    C --> G[$95.96]
    
    E --> H[节省 $52.87]
    G --> H
    
    style E fill:#90EE90
    style G fill:#FFB6C1
    style H fill:#FFD700
```

## 🔍 详细测试结果

### 1. 单进程性能测试

测试 10 个音频文件（10秒-600秒），总时长 33.25 分钟。

| 实例类型 | 平均 RTF | 总处理时间 | 性能 |
|---------|---------|-----------|------|
| g6e.xlarge | 0.075 | 149.0秒 | 13.3x 实时 |
| g4dn.xlarge | 0.155 | 310.0秒 | 6.5x 实时 |

**RTF (Real-Time Factor)**: 处理时间/音频时长，越小越好。

### 2. 并发性能测试

20 个并发用户，持续 15 分钟。

| 实例类型 | 吞吐量 | P95 延迟 | Workers |
|---------|--------|---------|---------|
| g6e.xlarge | 0.78 req/s | 36秒 | 4 |
| g4dn.xlarge | 0.11 req/s | 270秒 | 1 |

### 3. 压力测试结果

| 并发数 | g6e 延迟 | g4dn 延迟 | g6e 成功率 | g4dn 成功率 |
|--------|---------|----------|-----------|-----------|
| 5 | 6秒 | 45秒 | 100% | 96% |
| 10 | 12秒 | 90秒 | 100% | 86% |
| 20 | 24秒 | 180秒 | 84% | 80% |

## 🏗️ GPU 规格对比

```mermaid
graph TD
    subgraph "g6e.xlarge - L40S"
        A1[架构: Ada Lovelace 2023]
        A2[CUDA Cores: 18,176]
        A3[显存: 48GB]
        A4[FP16: 362 TFLOPS]
        A5[Workers: 4]
    end
    
    subgraph "g4dn.xlarge - T4"
        B1[架构: Turing 2018]
        B2[CUDA Cores: 2,560]
        B3[显存: 16GB]
        B4[FP16: 65 TFLOPS]
        B5[Workers: 1]
    end
    
    A1 -.领先 2 代.-> B1
    A2 -.7.1x.-> B2
    A3 -.3x.-> B3
    A4 -.5.6x.-> B4
    A5 -.4x.-> B5
    
    style A1 fill:#90EE90
    style A2 fill:#90EE90
    style A3 fill:#90EE90
    style A4 fill:#90EE90
    style A5 fill:#90EE90
```

## 📋 测试环境

- **AWS Region**: eu-central-1 (Frankfurt)
- **AMI**: Deep Learning OSS Nvidia Driver AMI GPU PyTorch 2.7 (Ubuntu 22.04)
- **Whisper 模型**: large-v3
- **推理框架**: faster-whisper (CTranslate2)
- **精度**: FP16
- **测试日期**: 2025-11-25

## 🚀 快速复现测试

### 前置条件

- AWS 账号
- AWS CLI 已配置
- 有权限创建 g6e.xlarge 和 g4dn.xlarge 实例

### 运行测试

```bash
# 1. 克隆仓库
git clone https://github.com/your-repo/whisper-performance-test.git
cd whisper-performance-test

# 2. 配置 AWS
export AWS_PROFILE=your-profile
export AWS_REGION=eu-central-1

# 3. 运行测试脚本
./scripts/run-test.sh
```

详细步骤见 [测试指南](docs/test-guide.md)

## 📊 测试数据

完整测试数据见 [results/](results/) 目录：

- `summary.json` - 测试摘要
- `single-process-test.json` - 单进程测试数据
- `concurrent-test.csv` - 并发测试数据
- `stress-test.json` - 压力测试数据

## 💡 关键发现

### 1. 不要被小时成本误导

虽然 g6e 小时成本高 3.2 倍（$1.21 vs $0.38），但因为：
- 吞吐量高 7.09 倍
- 实际处理成本低 55%
- 性价比高 2.23 倍

### 2. GPU 显存决定并发能力

- **g6e (48GB)**: 可运行 4 个 Whisper 模型实例
- **g4dn (16GB)**: 只能运行 1 个模型实例
- 更多实例 = 更高并发 = 更高吞吐量

### 3. 新一代 GPU 优势明显

L40S (2023) 比 T4 (2018) 领先 2 代：
- 算力提升 5.6 倍
- 显存增加 3 倍
- 架构更先进

## 🎓 经验教训

### 成功要素

1. ✅ **使用 Deep Learning AMI** - 预装驱动，节省 20 分钟
2. ✅ **使用 AWS Systems Manager** - 无需 SSH 密钥，更安全
3. ✅ **安装 nvidia-cudnn-cu12** - 必需依赖，否则报错
4. ✅ **理解真实成本** - 看性价比而非小时成本

### 遇到的问题

1. ⚠️ 标准 Ubuntu AMI 无 GPU 驱动 - 浪费 20 分钟
2. ⚠️ cuDNN 库缺失 - 需手动安装
3. ⚠️ CUDA 版本兼容性 - 需使用正确的 AMI

详见 [经验教训](docs/lessons-learned.md)

## 📖 文档

- [测试指南](docs/test-guide.md) - 如何复现测试
- [测试方案](docs/test-plan.md) - 详细测试方案
- [经验教训](docs/lessons-learned.md) - 避免踩坑

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 🙏 致谢

- [OpenAI Whisper](https://github.com/openai/whisper)
- [faster-whisper](https://github.com/guillaumekln/faster-whisper)
- AWS EC2

---

**测试完成时间**: 2025-11-25  
**总耗时**: 约 45 分钟  
**总成本**: $0.79
