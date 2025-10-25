# 🚀 Qiskit IBM Runtime 代码执行指南

本指南详细说明如何执行使用 Qiskit IBM Runtime 编写的量子程序。

## 📚 目录

1. [安装](#安装)
2. [执行方式](#执行方式)
3. [运行示例](#运行示例)
4. [常见问题](#常见问题)

---

## 🔧 安装

### 1. 安装 Qiskit IBM Runtime

```bash
pip install qiskit-ibm-runtime
```

### 2. 安装可选依赖（推荐）

```bash
# 安装高性能模拟器
pip install qiskit-aer

# 安装可视化工具
pip install matplotlib

# 安装优化器
pip install scipy
```

---

## ⚙️ 执行方式

Qiskit IBM Runtime 支持三种执行模式：

### 方式 1️⃣: 本地模拟器（无需账户）

**优点:**
- ✅ 免费、快速
- ✅ 无需网络连接
- ✅ 适合学习和调试

**使用场景:**
- 开发新算法
- 测试电路
- 学习量子编程

**执行命令:**
```bash
python example_local_execution.py
```

---

### 方式 2️⃣: IBM Cloud 模拟器（需要账户）

**优点:**
- ✅ 更准确的噪声模型
- ✅ 云端计算资源
- ✅ 免费额度

**前提条件:**
1. 创建 IBM Quantum 账户：https://quantum.cloud.ibm.com/
2. 获取 API Token
3. 保存账户凭证

**执行命令:**
```bash
python example_cloud_execution.py
```

---

### 方式 3️⃣: 真实量子硬件（需要账户）

**优点:**
- ✅ 真实量子计算体验
- ✅ 研究级结果
- ✅ 发表论文级数据

**注意:**
- ⚠️ 需要排队等待
- ⚠️ 可能消耗配额
- ⚠️ 结果受噪声影响

**执行命令:**
```bash
# 修改 example_cloud_execution.py 中的后端选择
# 将 'ibmq_qasm_simulator' 改为真实硬件名称，如 'ibm_brisbane'
python example_cloud_execution.py
```

---

## 🎯 运行示例

### 示例 1: 基础本地执行

```bash
python example_local_execution.py
```

**包含内容:**
- ✨ Sampler 基础用法
- ✨ Estimator 基础用法
- ✨ Aer 模拟器使用

**预期输出:**
```
🚀 Qiskit IBM Runtime - 本地执行示例

============================================================
示例 1: Sampler - 本地执行
============================================================
Job ID: local-xxxx
测量结果: {'00': 512, '11': 512}
期望结果: 应该约50%是|00⟩，50%是|11⟩（Bell态特征）
...
```

---

### 示例 2: 云端执行（需配置账户）

**首次使用 - 配置账户:**

```python
from qiskit_ibm_runtime import QiskitRuntimeService

# 方法1: 保存到磁盘（推荐）
QiskitRuntimeService.save_account(
    channel="ibm_quantum_platform",
    token="YOUR_API_TOKEN_HERE",
    instance="YOUR_CRN_HERE",  # 可选
    overwrite=True
)

# 方法2: 环境变量
# export QISKIT_IBM_TOKEN="YOUR_API_TOKEN"
# export QISKIT_IBM_CHANNEL="ibm_quantum_platform"
```

**运行示例:**

```bash
python example_cloud_execution.py
```

**包含内容:**
- ☁️ 云端 Sampler
- ☁️ Session 使用（优先调度）
- ☁️ Batch 批量执行
- ☁️ 任务监控

---

### 示例 3: 高级功能

```bash
python example_advanced.py
```

**包含内容:**
- 🔬 VQE 算法（量子化学）
- 🛡️ 误差缓解技术
- 📊 零噪声外推 (ZNE)
- ⚙️ 执行选项配置
- 📈 结果分析

---

## 🔑 账户配置详解

### 获取 API Token

1. 访问 [IBM Quantum Platform](https://quantum.cloud.ibm.com/)
2. 登录或注册账户
3. 点击右上角头像 → Account Settings
4. 复制 API Token

### 保存账户

**方法 1: Python 代码**

```python
from qiskit_ibm_runtime import QiskitRuntimeService

QiskitRuntimeService.save_account(
    channel="ibm_quantum_platform",
    token="YOUR_TOKEN",
    overwrite=True
)
```

**方法 2: 环境变量**

```bash
# Linux/Mac
export QISKIT_IBM_TOKEN="YOUR_TOKEN"
export QISKIT_IBM_CHANNEL="ibm_quantum_platform"

# Windows (PowerShell)
$env:QISKIT_IBM_TOKEN="YOUR_TOKEN"
$env:QISKIT_IBM_CHANNEL="ibm_quantum_platform"
```

**方法 3: 临时会话**

```python
from qiskit_ibm_runtime import QiskitRuntimeService

service = QiskitRuntimeService(
    channel="ibm_quantum_platform",
    token="YOUR_TOKEN"
)
```

---

## 📝 代码执行流程

### 完整的量子程序执行流程

```python
# 1️⃣ 导入必要的库
from qiskit import QuantumCircuit
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler

# 2️⃣ 创建量子电路
qc = QuantumCircuit(2)
qc.h(0)
qc.cx(0, 1)
qc.measure_all()

# 3️⃣ 选择后端
service = QiskitRuntimeService()
backend = service.backend('ibmq_qasm_simulator')

# 4️⃣ 创建原语实例
sampler = Sampler(mode=backend)
sampler.options.default_shots = 1024

# 5️⃣ 提交任务
job = sampler.run([qc])
print(f"Job ID: {job.job_id()}")

# 6️⃣ 等待并获取结果
result = job.result()
counts = result[0].data.meas.get_counts()

# 7️⃣ 分析结果
print(f"Results: {counts}")
```

---

## 🐛 常见问题

### Q1: 如何检查账户是否配置成功？

```python
from qiskit_ibm_runtime import QiskitRuntimeService

try:
    service = QiskitRuntimeService()
    print("✅ 账户配置成功!")
    print(f"可用后端: {[b.name for b in service.backends()[:3]]}")
except Exception as e:
    print(f"❌ 账户配置失败: {e}")
```

### Q2: 任务一直在排队怎么办？

```python
# 检查任务状态
job = service.job('JOB_ID')
print(f"状态: {job.status()}")
print(f"队列位置: {job.queue_position()}")

# 取消任务
job.cancel()

# 选择负载较低的后端
backend = service.least_busy(operational=True, simulator=False)
```

### Q3: 如何调试电路？

```python
# 1. 使用本地模拟器
from qiskit_ibm_runtime.fake_provider import FakeManilaV2
backend = FakeManilaV2()

# 2. 减少测量次数
sampler.options.default_shots = 100

# 3. 检查电路是否有效
print(qc.draw())
print(f"深度: {qc.depth()}")
print(f"门数: {qc.size()}")
```

### Q4: 如何选择合适的后端？

```python
# 列出所有可用后端
backends = service.backends()
for b in backends:
    print(f"{b.name}: {b.num_qubits} qubits, "
          f"待处理: {b.status().pending_jobs}")

# 选择最空闲的真实量子处理器
backend = service.least_busy(operational=True, simulator=False)

# 选择特定量子比特数的后端
backend = service.backend('ibm_brisbane')  # 127 qubits
```

### Q5: 误差缓解选择哪个级别？

```python
# Level 0: 无误差缓解（最快，准确度最低）
estimator.options.resilience_level = 0

# Level 1: 基础缓解（读出误差缓解）- 推荐日常使用
estimator.options.resilience_level = 1

# Level 2: 高级缓解（ZNE + 读出缓解）- 研究级精度
estimator.options.resilience_level = 2
```

### Q6: 如何查看历史任务？

```python
# 查看最近10个任务
jobs = service.jobs(limit=10)
for job in jobs:
    print(f"{job.job_id()}: {job.status()}")

# 根据标签筛选
jobs = service.jobs(job_tags=['my_experiment'])

# 根据程序筛选
jobs = service.jobs(program_id='sampler')
```

---

## 📊 性能优化建议

### 1. 使用 Session（迭代算法）

```python
from qiskit_ibm_runtime import Session

with Session(backend=backend) as session:
    estimator = Estimator(mode=session)
    # 多次调用会优先调度
    for params in parameter_sets:
        job = estimator.run([(circuit, observable, params)])
        result = job.result()
```

### 2. 使用 Batch（独立任务）

```python
from qiskit_ibm_runtime import Batch

with Batch(backend=backend) as batch:
    sampler = Sampler(mode=batch)
    # 批量提交，并行执行
    job = sampler.run(circuits)
```

### 3. 电路优化

```python
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager

# 优化级别: 0(最快), 1(平衡), 2(中等), 3(最优)
pm = generate_preset_pass_manager(backend=backend, optimization_level=3)
optimized_circuit = pm.run(circuit)
```

---

## 🎓 学习资源

- 📖 [官方文档](https://quantum.cloud.ibm.com/docs/)
- 📚 [教程](https://learning.quantum.ibm.com/)
- 💬 [Qiskit Slack](https://qiskit.slack.com)
- 🐙 [GitHub](https://github.com/Qiskit/qiskit-ibm-runtime)

---

## 📞 获取帮助

如果遇到问题:

1. 查看 [常见问题](https://quantum.cloud.ibm.com/docs/faq)
2. 搜索 [GitHub Issues](https://github.com/Qiskit/qiskit-ibm-runtime/issues)
3. 在 [Stack Exchange](https://quantumcomputing.stackexchange.com/) 提问
4. 加入 [Qiskit Slack](https://qiskit.slack.com)

---

**祝你量子编程愉快！🎉**
