# 📚 Qiskit IBM Runtime 文档索引

本文档集合详细解释了 Qiskit IBM Runtime 开源程序及其代码执行方式。

---

## 🎯 快速导航

### 新手入门
1. **[快速开始指南](QUICK_START_CN.md)** ⭐
   - 5 分钟上手
   - 最简单的示例
   - 速查表

2. **[代码执行原理](HOW_CODE_RUNS.md)** 🔍
   - 执行流程详解
   - 幕后工作原理
   - 数据流向图

### 深入学习
3. **[完整执行指南](EXECUTION_GUIDE_CN.md)** 📖
   - 三种执行方式详解
   - 实际应用示例
   - 调试技巧
   - 性能优化

4. **[示例代码说明](EXAMPLES_README.md)** 💻
   - 示例代码详细说明
   - 账户配置步骤
   - 常见问题解答

### 代码示例
5. **[本地执行示例](example_local_execution.py)** ⚡
   - Sampler 基础用法
   - Estimator 基础用法
   - 不需要 IBM 账户

6. **[云端执行示例](example_cloud_execution.py)** ☁️
   - 云端 Sampler/Estimator
   - Session 使用
   - Batch 批量执行
   - 需要 IBM 账户

7. **[高级功能示例](example_advanced.py)** 🚀
   - VQE 算法
   - 误差缓解
   - 零噪声外推
   - 结果分析

---

## 📋 文档结构

```
qiskit-ibm-runtime/
├── QUICK_START_CN.md          # 快速开始（推荐从这里开始）
├── HOW_CODE_RUNS.md           # 代码执行原理详解
├── EXECUTION_GUIDE_CN.md      # 完整执行指南
├── EXAMPLES_README.md         # 示例代码说明
├── example_local_execution.py # 本地执行示例代码
├── example_cloud_execution.py # 云端执行示例代码
├── example_advanced.py        # 高级功能示例代码
└── DOCUMENTATION_INDEX.md     # 本文件（索引）
```

---

## 🎓 推荐学习路径

### 路径 1: 快速体验（1 小时）
```
1. 阅读 QUICK_START_CN.md (10分钟)
2. 安装依赖: pip install qiskit-ibm-runtime qiskit-aer
3. 运行 example_local_execution.py (20分钟)
4. 阅读 HOW_CODE_RUNS.md 理解原理 (30分钟)
```

### 路径 2: 深入学习（1 天）
```
1. 完成路径 1
2. 注册 IBM Quantum 账户
3. 配置账户凭证
4. 阅读 EXECUTION_GUIDE_CN.md
5. 运行 example_cloud_execution.py
6. 实验不同的配置选项
```

### 路径 3: 实战应用（1 周）
```
1. 完成路径 2
2. 学习 example_advanced.py 中的算法
3. 实现自己的量子算法
4. 在真实量子硬件上测试
5. 优化性能和准确性
```

---

## 🔑 核心概念速查

### 什么是 Qiskit IBM Runtime？
一个 Python 库，用于在 IBM 量子计算机和模拟器上执行量子程序。

### 两种核心原语
- **Sampler**: 测量量子态，获取比特串分布
- **Estimator**: 计算可观测量的期望值

### 三种执行方式
1. **本地模拟器** - 快速测试，无需账户
2. **云端模拟器** - 更准确，需要账户
3. **真实硬件** - 真实量子计算，需要账户

### 基本代码结构
```python
# 1. 创建电路
qc = QuantumCircuit(2)

# 2. 选择后端
backend = FakeManilaV2()  # 或云端后端

# 3. 创建原语
sampler = SamplerV2(mode=backend)

# 4. 运行
job = sampler.run([qc])

# 5. 获取结果
result = job.result()
```

---

## 📖 各文档特点

### QUICK_START_CN.md
- ✅ 最简洁
- ✅ 快速上手
- ✅ 包含速查表
- 📄 约 5 分钟阅读

### HOW_CODE_RUNS.md
- ✅ 详细流程图
- ✅ 幕后原理
- ✅ 网络通信
- 📄 约 20 分钟阅读

### EXECUTION_GUIDE_CN.md
- ✅ 最全面
- ✅ 大量示例
- ✅ 问题排查
- 📄 约 40 分钟阅读

### EXAMPLES_README.md
- ✅ 代码为主
- ✅ 实用指南
- ✅ 配置说明
- 📄 约 30 分钟阅读

---

## 💡 常见问题快速索引

### 如何开始？
→ 查看 [QUICK_START_CN.md](QUICK_START_CN.md)

### 代码如何执行？
→ 查看 [HOW_CODE_RUNS.md](HOW_CODE_RUNS.md)

### 如何配置 IBM 账户？
→ 查看 [EXAMPLES_README.md § 账户配置](EXAMPLES_README.md#账户配置详解)

### 如何选择执行方式？
→ 查看 [EXECUTION_GUIDE_CN.md § 执行方式对比](EXECUTION_GUIDE_CN.md#三种执行模式对比)

### 如何使用误差缓解？
→ 查看 [example_advanced.py](example_advanced.py) § 误差缓解示例

### 如何实现 VQE 算法？
→ 查看 [EXECUTION_GUIDE_CN.md § VQE 示例](EXECUTION_GUIDE_CN.md#示例-2-量子优化vqe)

### 任务一直排队怎么办？
→ 查看 [EXAMPLES_README.md § Q2](EXAMPLES_README.md#q2-任务一直在排队怎么办)

---

## 🛠️ 实用工具

### 代码模板

**基础模板** (QUICK_START_CN.md)
```python
from qiskit import QuantumCircuit
from qiskit_ibm_runtime import SamplerV2
from qiskit_ibm_runtime.fake_provider import FakeManilaV2

qc = QuantumCircuit(2)
# ... 构建电路 ...

sampler = SamplerV2(mode=FakeManilaV2())
result = sampler.run([qc]).result()
```

**生产模板** (EXECUTION_GUIDE_CN.md)
```python
from qiskit_ibm_runtime import QiskitRuntimeService, Session, EstimatorV2

service = QiskitRuntimeService()
backend = service.backend('ibm_brisbane')

with Session(backend=backend) as session:
    estimator = EstimatorV2(mode=session)
    estimator.options.resilience_level = 1
    # ... 运行算法 ...
```

---

## 📞 获取帮助

### 文档相关问题
- 检查本索引找到相关文档
- 所有文档都包含实际示例

### 技术问题
- [官方文档](https://quantum.cloud.ibm.com/docs/)
- [GitHub Issues](https://github.com/Qiskit/qiskit-ibm-runtime/issues)
- [Stack Exchange](https://quantumcomputing.stackexchange.com/)
- [Qiskit Slack](https://qiskit.slack.com)

### 账户问题
- [IBM Quantum Platform](https://quantum.cloud.ibm.com/)
- [FAQ](https://quantum.cloud.ibm.com/docs/faq)

---

## 🎯 关键文件对照表

| 你的需求 | 推荐文档 | 时间 |
|---------|---------|------|
| 我完全是新手 | QUICK_START_CN.md | 10min |
| 我想了解原理 | HOW_CODE_RUNS.md | 20min |
| 我要深入学习 | EXECUTION_GUIDE_CN.md | 40min |
| 我要运行代码 | example_local_execution.py | 5min |
| 我需要配置账户 | EXAMPLES_README.md | 15min |
| 我要学习高级算法 | example_advanced.py | 30min |
| 我遇到了问题 | EXAMPLES_README.md § 问题排查 | 10min |

---

## 🚀 下一步行动

### 1. 立即开始（5 分钟）
```bash
# 阅读快速开始
cat QUICK_START_CN.md

# 安装依赖
pip install qiskit-ibm-runtime qiskit-aer

# 运行第一个示例
python example_local_execution.py
```

### 2. 深入学习（1 小时）
```bash
# 阅读执行原理
cat HOW_CODE_RUNS.md

# 阅读完整指南
cat EXECUTION_GUIDE_CN.md
```

### 3. 实战应用（1 天）
```bash
# 注册账户
open https://quantum.cloud.ibm.com/

# 配置账户
python -c "from qiskit_ibm_runtime import QiskitRuntimeService; \
QiskitRuntimeService.save_account(token='YOUR_TOKEN')"

# 运行云端示例
python example_cloud_execution.py
```

---

## 📊 文档统计

- **总文档数**: 7 个
- **代码示例**: 3 个
- **总代码行数**: ~1000 行
- **示例数量**: 20+ 个
- **涵盖主题**: 从入门到高级

---

## 🌟 特色亮点

### 中文文档
✅ 所有核心文档都有中文版本

### 实际代码
✅ 所有示例都可以直接运行（安装依赖后）

### 完整覆盖
✅ 从安装到高级算法的完整路径

### 问题导向
✅ 包含常见问题和解决方案

### 实战应用
✅ VQE、误差缓解等实际算法

---

## 📝 文档更新日志

- **2025-10**: 创建完整文档集合
  - 添加快速开始指南
  - 添加执行原理详解
  - 添加 3 个完整代码示例
  - 添加中文文档

---

**开始你的量子计算之旅！** 🎉

选择一个文档开始阅读，或者直接运行示例代码！
