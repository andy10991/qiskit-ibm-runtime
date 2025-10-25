# ⚡ Qiskit IBM Runtime 快速入门

## 🚀 5 分钟上手

### 1. 安装

```bash
pip install qiskit-ibm-runtime
```

### 2. 最简单的例子（本地执行）

```python
from qiskit import QuantumCircuit
from qiskit_ibm_runtime import SamplerV2 as Sampler
from qiskit_ibm_runtime.fake_provider import FakeManilaV2

# 创建 Bell 态
qc = QuantumCircuit(2)
qc.h(0)
qc.cx(0, 1)
qc.measure_all()

# 在本地模拟器上运行
sampler = Sampler(mode=FakeManilaV2())
job = sampler.run([qc])
result = job.result()

print(result[0].data.meas.get_counts())
# 输出: {'00': 512, '11': 512}
```

**执行：**
```bash
python my_first_quantum.py
```

---

## 📋 执行方式速查表

| 方式 | 代码示例 | 何时使用 |
|------|---------|---------|
| **本地模拟器** | `backend = FakeManilaV2()` | 开发、调试、学习 |
| **云端模拟器** | `backend = service.backend('ibmq_qasm_simulator')` | 验证、测试 |
| **真实硬件** | `backend = service.backend('ibm_brisbane')` | 研究、生产 |

---

## 🎯 核心概念

### Sampler（采样器）
测量量子态，获取比特串
```python
sampler = SamplerV2(mode=backend)
job = sampler.run([circuit])
counts = job.result()[0].data.meas.get_counts()
```

### Estimator（估算器）
计算可观测量的期望值
```python
estimator = EstimatorV2(mode=backend)
job = estimator.run([(circuit, observable)])
expectation = job.result()[0].data.evs
```

### Session（会话）
多次迭代调用时使用
```python
with Session(backend=backend) as session:
    estimator = EstimatorV2(mode=session)
    # 多次调用会优先调度
```

---

## ☁️ 云端使用（需要账户）

### 首次配置

```python
from qiskit_ibm_runtime import QiskitRuntimeService

# 保存账户（仅需一次）
QiskitRuntimeService.save_account(
    channel="ibm_quantum_platform",
    token="YOUR_API_TOKEN_HERE"
)
```

### 使用

```python
# 加载账户
service = QiskitRuntimeService()

# 选择后端
backend = service.backend('ibmq_qasm_simulator')

# 正常使用
sampler = SamplerV2(mode=backend)
```

**获取 Token:** https://quantum.cloud.ibm.com/ → 右上角 → Account Settings

---

## 📊 完整示例模板

```python
# 导入
from qiskit import QuantumCircuit
from qiskit_ibm_runtime import SamplerV2 as Sampler
from qiskit_ibm_runtime.fake_provider import FakeManilaV2

# 创建电路
qc = QuantumCircuit(2)
qc.h(0)
qc.cx(0, 1)
qc.measure_all()

# 选择后端
backend = FakeManilaV2()

# 创建原语
sampler = Sampler(mode=backend)
sampler.options.default_shots = 1024

# 运行
job = sampler.run([qc])

# 获取结果
result = job.result()
counts = result[0].data.meas.get_counts()

# 分析
print(f"结果: {counts}")
```

---

## 🔧 常用配置

```python
# 设置测量次数
sampler.options.default_shots = 2048

# 启用误差缓解
estimator.options.resilience_level = 1

# 设置精度
estimator.options.default_precision = 0.05

# 添加任务标签
sampler.options.environment.job_tags = ['my_experiment']
```

---

## 🐛 问题排查

### ❌ ModuleNotFoundError: No module named 'qiskit'
```bash
pip install qiskit-ibm-runtime
```

### ❌ 账户未配置
```python
from qiskit_ibm_runtime import QiskitRuntimeService
QiskitRuntimeService.save_account(token="YOUR_TOKEN")
```

### ❌ 电路过大
```python
print(f"电路需要: {qc.num_qubits} qubits")
print(f"后端提供: {backend.num_qubits} qubits")
```

---

## 📚 示例代码文件

本仓库提供的示例：

- `example_local_execution.py` - 本地执行示例
- `example_cloud_execution.py` - 云端执行示例
- `example_advanced.py` - 高级功能（VQE、误差缓解等）
- `EXECUTION_GUIDE_CN.md` - 完整执行指南
- `EXAMPLES_README.md` - 详细文档

---

## 🎓 学习路径

1. **第一天**: 运行 `example_local_execution.py`，理解 Sampler 和 Estimator
2. **第二天**: 配置 IBM Quantum 账户，尝试云端模拟器
3. **第三天**: 学习 Session 和 Batch 模式
4. **第四天**: 研究误差缓解技术
5. **第五天**: 在真实量子硬件上运行！

---

## 🔗 有用的链接

- 🌐 [IBM Quantum Platform](https://quantum.cloud.ibm.com/)
- 📖 [官方文档](https://quantum.cloud.ibm.com/docs/)
- 📚 [教程](https://learning.quantum.ibm.com/)
- 💬 [Qiskit Slack](https://qiskit.slack.com)
- 🐙 [GitHub](https://github.com/Qiskit/qiskit-ibm-runtime)

---

## 💡 关键要点

✅ **开发**: 先用本地模拟器测试
✅ **验证**: 用云端模拟器验证
✅ **生产**: 最后在真实硬件运行
✅ **优化**: 使用 Session/Batch 提高效率
✅ **准确**: 启用误差缓解提高精度

---

**开始你的量子计算之旅！** 🎉
