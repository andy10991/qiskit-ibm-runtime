# 📘 Qiskit IBM Runtime 代码执行完整指南

## 🎯 快速开始

### 代码如何执行？

使用 Qiskit IBM Runtime 编写的代码通过以下步骤执行：

```
编写量子电路 → 选择后端 → 创建原语 → 提交任务 → 获取结果
```

---

## 🔄 执行流程详解

### 步骤 1: 编写量子电路

```python
from qiskit import QuantumCircuit

# 创建一个 2 量子比特的电路
qc = QuantumCircuit(2)
qc.h(0)        # Hadamard 门
qc.cx(0, 1)    # CNOT 门
qc.measure_all()  # 测量
```

### 步骤 2: 选择执行后端

有三种选择：

#### 选项 A: 本地模拟器（开发测试）
```python
from qiskit_ibm_runtime.fake_provider import FakeManilaV2

backend = FakeManilaV2()  # 模拟 IBM Manila 量子处理器
```

#### 选项 B: 云端模拟器（需要账户）
```python
from qiskit_ibm_runtime import QiskitRuntimeService

service = QiskitRuntimeService()
backend = service.backend('ibmq_qasm_simulator')
```

#### 选项 C: 真实量子硬件（需要账户）
```python
service = QiskitRuntimeService()
backend = service.backend('ibm_brisbane')  # 127 量子比特处理器
# 或者自动选择最空闲的
backend = service.least_busy(operational=True, simulator=False)
```

### 步骤 3: 创建原语并执行

#### 使用 Sampler（采样测量）
```python
from qiskit_ibm_runtime import SamplerV2 as Sampler

sampler = Sampler(mode=backend)
sampler.options.default_shots = 1024  # 设置测量次数

job = sampler.run([qc])  # 提交任务
result = job.result()    # 获取结果
counts = result[0].data.meas.get_counts()
print(counts)  # {'00': 512, '11': 512}
```

#### 使用 Estimator（期望值计算）
```python
from qiskit_ibm_runtime import EstimatorV2 as Estimator
from qiskit.quantum_info import SparsePauliOp

# 定义可观测量
observable = SparsePauliOp.from_list([("ZZ", 1.0)])

estimator = Estimator(mode=backend)
job = estimator.run([(qc, observable)])
result = job.result()
expectation_value = result[0].data.evs
print(expectation_value)  # 0.95 (示例)
```

---

## 💡 三种执行模式对比

| 特性 | 本地模拟器 | 云端模拟器 | 真实硬件 |
|------|-----------|-----------|---------|
| **需要账户** | ❌ 否 | ✅ 是 | ✅ 是 |
| **执行速度** | ⚡ 快 | 🚀 中 | 🐌 慢（需排队） |
| **准确性** | 📊 理想（无噪声） | 📈 较准（模拟噪声） | 🎯 真实（有噪声） |
| **成本** | 💰 免费 | 💰 免费配额 | 💰 消耗配额 |
| **适用场景** | 开发调试 | 验证测试 | 研究发表 |
| **量子比特限制** | ~30 qubits | 较大 | 硬件限制 |

---

## 🌟 实际应用示例

### 示例 1: 量子随机数生成器

```python
from qiskit import QuantumCircuit
from qiskit_ibm_runtime import SamplerV2 as Sampler
from qiskit_ibm_runtime.fake_provider import FakeManilaV2

def quantum_random_number(num_bits=8):
    """生成 n 位量子随机数"""
    # 创建电路
    qc = QuantumCircuit(num_bits)
    qc.h(range(num_bits))  # 所有量子比特叠加态
    qc.measure_all()

    # 执行
    backend = FakeManilaV2()
    sampler = Sampler(mode=backend)
    job = sampler.run([qc])
    result = job.result()

    # 获取一次测量结果
    counts = result[0].data.meas.get_counts()
    random_bits = list(counts.keys())[0]
    random_number = int(random_bits, 2)

    return random_number

# 使用
print(f"量子随机数: {quantum_random_number()}")
```

**如何执行：**
```bash
python quantum_random.py
# 输出: 量子随机数: 142
```

---

### 示例 2: 量子优化（VQE）

```python
from qiskit import QuantumCircuit
from qiskit.circuit import Parameter
from qiskit.quantum_info import SparsePauliOp
from qiskit_ibm_runtime import EstimatorV2 as Estimator, Session
from qiskit_ibm_runtime.fake_provider import FakeManilaV2
import numpy as np

def vqe_optimization():
    """使用 VQE 找到 Hamiltonian 最小本征值"""
    # 定义 Hamiltonian（例如：氢分子）
    hamiltonian = SparsePauliOp.from_list([
        ("II", -1.05),
        ("ZZ", 0.39),
        ("XX", -0.39),
    ])

    # 变分电路
    theta = Parameter('θ')
    qc = QuantumCircuit(2)
    qc.ry(theta, 0)
    qc.ry(theta, 1)
    qc.cx(0, 1)

    # 优化循环
    backend = FakeManilaV2()
    with Session(backend=backend) as session:
        estimator = Estimator(mode=session)

        best_energy = float('inf')
        best_theta = 0

        # 简单网格搜索
        for theta_val in np.linspace(0, 2*np.pi, 10):
            job = estimator.run([(qc, hamiltonian, [theta_val])])
            energy = job.result()[0].data.evs

            if energy < best_energy:
                best_energy = energy
                best_theta = theta_val

    return best_energy, best_theta

# 使用
energy, theta = vqe_optimization()
print(f"最小能量: {energy:.4f} Ha at θ={theta:.2f}")
```

**如何执行：**
```bash
python vqe_example.py
# 输出: 最小能量: -1.8234 Ha at θ=1.57
```

---

### 示例 3: 使用真实量子硬件

```python
from qiskit import QuantumCircuit
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler

def run_on_real_hardware():
    """在真实量子处理器上运行"""
    # 1. 配置账户（仅首次）
    # QiskitRuntimeService.save_account(
    #     channel="ibm_quantum_platform",
    #     token="YOUR_API_TOKEN"
    # )

    # 2. 连接服务
    service = QiskitRuntimeService()

    # 3. 创建电路
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)
    qc.measure_all()

    # 4. 选择量子处理器
    backend = service.backend('ibm_brisbane')
    print(f"使用后端: {backend.name}")
    print(f"量子比特数: {backend.num_qubits}")
    print(f"队列中任务: {backend.status().pending_jobs}")

    # 5. 提交任务
    sampler = Sampler(mode=backend)
    job = sampler.run([qc])

    print(f"任务已提交: {job.job_id()}")
    print(f"状态: {job.status()}")
    print("等待执行...")

    # 6. 获取结果（会阻塞直到完成）
    result = job.result()
    counts = result[0].data.meas.get_counts()

    print(f"结果: {counts}")
    return result

# 使用
result = run_on_real_hardware()
```

**如何执行：**
```bash
python run_real_hardware.py
# 输出:
# 使用后端: ibm_brisbane
# 量子比特数: 127
# 队列中任务: 15
# 任务已提交: ch8e4qm...
# 状态: JobStatus.QUEUED
# 等待执行...
# 结果: {'00': 498, '11': 526}
```

---

## ⚙️ 任务管理

### 监控任务状态

```python
from qiskit_ibm_runtime import QiskitRuntimeService

service = QiskitRuntimeService()

# 获取特定任务
job = service.job('JOB_ID')

# 检查状态
print(f"状态: {job.status()}")
print(f"队列位置: {job.queue_position()}")

# 等待完成
result = job.result()  # 阻塞等待

# 或者异步检查
import time
while not job.done():
    print(f"当前状态: {job.status()}")
    time.sleep(5)
```

### 取消任务

```python
job.cancel()
print("任务已取消")
```

### 查看历史任务

```python
# 最近 10 个任务
jobs = service.jobs(limit=10)
for job in jobs:
    print(f"{job.job_id()}: {job.status()}")

# 筛选特定标签的任务
jobs = service.jobs(job_tags=['experiment1'])
```

---

## 🎛️ 高级配置

### Session 模式（迭代算法）

用于需要多次调用的算法（如 VQE、QAOA）：

```python
from qiskit_ibm_runtime import Session

with Session(backend=backend) as session:
    estimator = Estimator(mode=session)

    # 所有任务在同一会话中优先调度
    for params in parameter_list:
        job = estimator.run([(circuit, observable, params)])
        result = job.result()
        # 处理结果...
```

### Batch 模式（批量任务）

用于一次性提交多个独立任务：

```python
from qiskit_ibm_runtime import Batch

with Batch(backend=backend) as batch:
    sampler = Sampler(mode=batch)

    # 批量提交，并行执行
    job = sampler.run(circuits)  # circuits 是列表
    result = job.result()
```

### 误差缓解配置

```python
from qiskit_ibm_runtime import EstimatorV2 as Estimator

estimator = Estimator(mode=backend)

# 级别 1: 读出误差缓解
estimator.options.resilience_level = 1

# 级别 2: ZNE + 读出误差缓解
estimator.options.resilience_level = 2
estimator.options.resilience.zne.noise_factors = [1, 3, 5]
estimator.options.resilience.zne.extrapolator = "linear"

# 动态解耦（抑制噪声）
estimator.options.dynamical_decoupling.enable = True
estimator.options.dynamical_decoupling.sequence_type = "XY4"

# Pauli Twirling
estimator.options.twirling.enable_gates = True
estimator.options.twirling.enable_measure = True
```

---

## 📊 结果处理

### Sampler 结果

```python
result = job.result()
pub_result = result[0]

# 获取计数
counts = pub_result.data.meas.get_counts()
# {'00': 512, '11': 512}

# 获取原始比特数组
bitarray = pub_result.data.meas
print(f"形状: {bitarray.shape}")
print(f"总测量数: {bitarray.num_shots}")

# 计算概率
total = sum(counts.values())
for state, count in counts.items():
    prob = count / total
    print(f"|{state}⟩: {prob:.3f}")
```

### Estimator 结果

```python
result = job.result()
pub_result = result[0]

# 期望值
expectation_values = pub_result.data.evs
print(f"期望值: {expectation_values}")

# 标准差
std_devs = pub_result.data.stds
print(f"标准差: {std_devs}")

# 元数据
metadata = pub_result.metadata
print(f"测量次数: {metadata['shots']}")
```

---

## 🔍 调试技巧

### 1. 可视化电路

```python
print(qc.draw())
# 或使用 matplotlib
print(qc.draw('mpl'))
```

### 2. 检查电路深度和门数

```python
print(f"深度: {qc.depth()}")
print(f"门数: {qc.size()}")
print(f"量子比特: {qc.num_qubits}")
```

### 3. 转译电路（优化）

```python
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager

pm = generate_preset_pass_manager(backend=backend, optimization_level=3)
optimized_qc = pm.run(qc)

print(f"原始深度: {qc.depth()}")
print(f"优化后深度: {optimized_qc.depth()}")
```

### 4. 使用日志

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('qiskit_ibm_runtime')
logger.setLevel(logging.DEBUG)
```

---

## 🚨 常见错误处理

### 错误 1: 账户未配置

```python
try:
    service = QiskitRuntimeService()
except Exception as e:
    print("请先配置账户:")
    print("QiskitRuntimeService.save_account(token='YOUR_TOKEN')")
```

### 错误 2: 电路过大

```python
if qc.num_qubits > backend.num_qubits:
    print(f"错误: 电路需要 {qc.num_qubits} 个量子比特")
    print(f"但后端只有 {backend.num_qubits} 个")
```

### 错误 3: 任务失败

```python
try:
    result = job.result()
except Exception as e:
    print(f"任务失败: {e}")
    print(f"错误信息: {job.error_message()}")
```

---

## 📈 性能优化建议

### 1. 电路优化
- 使用 `optimization_level=3` 进行转译
- 减少电路深度
- 使用原生门集

### 2. 批量处理
- 使用 Batch 模式处理独立任务
- 将参数数组化（而不是循环提交）

### 3. 会话管理
- 使用 Session 进行迭代算法
- 合理设置会话超时

### 4. 误差缓解
- 根据需求选择合适的 resilience_level
- 平衡准确性和执行时间

---

## 🎓 完整工作流示例

### 从开发到生产

```python
from qiskit import QuantumCircuit
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler
from qiskit_ibm_runtime.fake_provider import FakeManilaV2

def my_quantum_algorithm(use_real_hardware=False):
    """完整的量子算法工作流"""

    # 1. 创建电路
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)
    qc.measure_all()

    # 2. 本地测试
    if not use_real_hardware:
        print("🔧 本地测试模式")
        backend = FakeManilaV2()
    else:
        print("🚀 真实硬件模式")
        service = QiskitRuntimeService()
        backend = service.least_busy(operational=True, simulator=False)

    # 3. 优化电路
    from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
    pm = generate_preset_pass_manager(backend=backend, optimization_level=2)
    optimized_qc = pm.run(qc)

    print(f"电路优化: {qc.depth()} → {optimized_qc.depth()} 深度")

    # 4. 执行
    sampler = Sampler(mode=backend)
    sampler.options.default_shots = 1024

    if use_real_hardware:
        # 真实硬件：启用误差缓解
        sampler.options.resilience_level = 1
        sampler.options.environment.job_tags = ['my_experiment']

    job = sampler.run([optimized_qc])
    print(f"任务 ID: {job.job_id()}")

    # 5. 获取结果
    result = job.result()
    counts = result[0].data.meas.get_counts()

    # 6. 分析结果
    print(f"测量结果: {counts}")
    total = sum(counts.values())
    for state, count in counts.items():
        print(f"|{state}⟩: {count/total:.1%}")

    return result

# 开发阶段：本地测试
my_quantum_algorithm(use_real_hardware=False)

# 生产阶段：真实硬件
# my_quantum_algorithm(use_real_hardware=True)
```

**执行流程：**

1. **开发阶段** (本地)
   ```bash
   python my_algorithm.py
   # 输出:
   # 🔧 本地测试模式
   # 电路优化: 2 → 2 深度
   # 任务 ID: local-xxxx
   # 测量结果: {'00': 512, '11': 512}
   # |00⟩: 50.0%
   # |11⟩: 50.0%
   ```

2. **测试阶段** (云端模拟器)
   ```python
   # 修改代码使用云端模拟器
   backend = service.backend('ibmq_qasm_simulator')
   ```

3. **生产阶段** (真实硬件)
   ```python
   # 启用真实硬件模式
   my_quantum_algorithm(use_real_hardware=True)
   ```

---

## 🎯 总结

### 代码执行的三个关键点：

1. **创建电路** - 定义量子计算逻辑
2. **选择后端** - 决定在哪里执行（本地/云端/硬件）
3. **运行原语** - 使用 Sampler 或 Estimator 执行

### 最佳实践：

✅ 先在本地测试
✅ 优化电路深度
✅ 使用误差缓解
✅ 批量处理任务
✅ 监控任务状态

### 下一步：

1. 安装依赖：`pip install qiskit-ibm-runtime qiskit-aer`
2. 运行示例：`python example_local_execution.py`
3. 配置账户：访问 https://quantum.cloud.ibm.com/
4. 尝试真实硬件！

---

**Happy Quantum Computing! 🎉**
