# 🎯 Qiskit IBM Runtime 代码执行原理

## 📖 核心概念

用 Qiskit IBM Runtime 编写的代码通过 **原语 (Primitives)** 执行，原语是连接经典代码和量子硬件的桥梁。

---

## 🔄 执行流程图

```
┌─────────────────────────────────────────────────────────────┐
│  1. 编写量子电路 (Python 代码)                                │
│  qc = QuantumCircuit(2)                                      │
│  qc.h(0)                                                     │
│  qc.cx(0, 1)                                                 │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│  2. 选择执行后端                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ 本地模拟器    │  │ 云端模拟器    │  │ 真实量子硬件  │      │
│  │ FakeManilaV2 │  │ QASM Sim     │  │ IBM Brisbane │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│  3. 创建原语实例                                              │
│  sampler = SamplerV2(mode=backend)                          │
│  或                                                          │
│  estimator = EstimatorV2(mode=backend)                      │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│  4. 配置选项（可选）                                          │
│  sampler.options.default_shots = 1024                       │
│  estimator.options.resilience_level = 1                     │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│  5. 提交任务                                                  │
│  job = sampler.run([circuit])                               │
│                                                              │
│  ┌────────────────────────────────────────────┐            │
│  │  本地执行       云端执行                     │            │
│  │  立即运行       提交到 IBM Quantum Platform │            │
│  │  直接返回       排队等待调度                 │            │
│  └────────────────────────────────────────────┘            │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│  6. 量子程序执行                                              │
│                                                              │
│  ┌────────────────────────────────────────────┐            │
│  │  电路转译 → 优化 → 映射到物理量子比特       │            │
│  │  ↓                                          │            │
│  │  在量子处理器上执行                          │            │
│  │  ↓                                          │            │
│  │  测量量子态 → 获取原始数据                   │            │
│  │  ↓                                          │            │
│  │  （可选）误差缓解处理                        │            │
│  └────────────────────────────────────────────┘            │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│  7. 获取结果                                                  │
│  result = job.result()  # 阻塞等待完成                       │
│  counts = result[0].data.meas.get_counts()                  │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│  8. 分析数据                                                  │
│  - 统计计数                                                   │
│  - 计算概率                                                   │
│  - 可视化结果                                                 │
│  - 用于算法的下一次迭代                                       │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎭 两种原语对比

### Sampler（采样器）

**用途**: 测量量子态，获取比特串分布

```python
# 输入: 量子电路（包含测量）
qc = QuantumCircuit(2)
qc.h(0)
qc.cx(0, 1)
qc.measure_all()

# 输出: 测量结果的统计计数
# {'00': 512, '11': 512}
```

**应用场景**:
- 量子采样算法
- 量子退火
- 量子模拟
- 量子随机数生成

---

### Estimator（估算器）

**用途**: 计算可观测量的期望值

```python
# 输入: 量子电路 + 可观测量（Pauli 算符）
circuit = QuantumCircuit(2)
observable = SparsePauliOp("ZZ")

# 输出: 期望值 ⟨ψ|O|ψ⟩
# 例如: 0.85 ± 0.02
```

**应用场景**:
- VQE（变分量子本征求解器）
- QAOA（量子近似优化算法）
- 量子机器学习
- 量子化学计算

---

## 🖥️ 三种执行环境详解

### 1️⃣ 本地模拟器

```python
from qiskit_ibm_runtime.fake_provider import FakeManilaV2

backend = FakeManilaV2()
```

**工作原理**:
- 在本地计算机上模拟量子电路
- 使用经典计算机内存存储量子态
- 可选择模拟真实硬件的噪声特性

**执行位置**: 本地计算机
**数据流**: Python → 本地模拟器 → 返回结果
**时间**: 秒级（小型电路）
**限制**: ~30 量子比特（受内存限制）

---

### 2️⃣ 云端模拟器

```python
service = QiskitRuntimeService()
backend = service.backend('ibmq_qasm_simulator')
```

**工作原理**:
- 电路发送到 IBM Cloud
- 在云端服务器上执行模拟
- 结果返回到本地

**执行位置**: IBM Cloud 数据中心
**数据流**:
```
本地 → IBM Cloud API → 云端模拟器 → 结果队列 → 本地
```
**时间**: 分钟级（包含网络和排队）
**限制**: 更大的电路（云端资源）

---

### 3️⃣ 真实量子硬件

```python
service = QiskitRuntimeService()
backend = service.backend('ibm_brisbane')
```

**工作原理**:
- 电路发送到 IBM Quantum Platform
- 排队等待量子处理器可用
- 在真实超导量子芯片上执行
- 测量结果经过后处理

**执行位置**: IBM 量子计算中心（物理量子处理器）
**数据流**:
```
本地 → IBM API → 任务队列 → 量子处理器
→ 测量系统 → 经典后处理 → 结果队列 → 本地
```
**时间**: 可能需要小时（取决于队列）
**特点**: 真实量子效应、噪声、退相干

---

## ⚙️ 任务执行模式

### 单任务模式（默认）

```python
sampler = SamplerV2(mode=backend)
job = sampler.run([circuit])
result = job.result()
```

每次调用都是独立的任务，适合一次性计算。

---

### Session 模式（迭代算法）

```python
with Session(backend=backend) as session:
    estimator = EstimatorV2(mode=session)

    # 多次调用在同一会话中
    for params in parameter_list:
        job = estimator.run([(circuit, observable, params)])
        result = job.result()
```

**优势**:
- 会话内的任务优先调度
- 减少排队等待时间
- 适合 VQE、QAOA 等迭代算法
- IBM 报告实现了 **120x 加速**

---

### Batch 模式（批量并行）

```python
with Batch(backend=backend) as batch:
    sampler = SamplerV2(mode=batch)

    # 一次性提交多个电路
    job = sampler.run(circuits)  # circuits 是列表
    result = job.result()
```

**优势**:
- 批量提交，减少网络开销
- 可能并行执行
- 适合多个独立任务

---

## 🔍 幕后发生了什么？

### 当你执行 `job = sampler.run([circuit])` 时：

#### 本地执行流程：
```
1. 验证电路格式
2. （可选）转译和优化电路
3. 使用 NumPy/其他库模拟量子态演化
4. 模拟测量过程（采样）
5. 返回结果对象
```

#### 云端执行流程：
```
1. 验证电路格式
2. 序列化电路（转换为 JSON/其他格式）
3. 通过 HTTPS 发送到 IBM Cloud API
4. IBM 服务器:
   a. 接收请求
   b. 验证账户和配额
   c. 添加到任务队列
   d. 分配到可用的量子处理器/模拟器
   e. 执行电路
   f. 存储结果
5. 客户端轮询或等待完成通知
6. 下载并反序列化结果
7. 返回 Python 对象
```

#### 真实硬件额外步骤：
```
8. 校准量子比特
9. 应用量子门脉冲序列
10. 读取量子态（多次重复）
11. 数据后处理：
    - 读出误差缓解
    - 零噪声外推（如果启用）
    - 统计处理
12. 返回缓解后的结果
```

---

## 📡 网络通信

### API 通信示例

```
客户端                          IBM Quantum Platform
  │                                    │
  │  POST /runtime/jobs               │
  │  Body: {circuit, options, ...}    │
  ├──────────────────────────────────>│
  │                                    │  创建任务
  │  Response: {job_id: "abc123"}     │  添加到队列
  │<────────────────────────────────┤
  │                                    │
  │  GET /runtime/jobs/abc123         │
  ├──────────────────────────────────>│
  │  Response: {status: "QUEUED"}     │
  │<────────────────────────────────┤
  │                                    │  执行中...
  │  GET /runtime/jobs/abc123         │
  ├──────────────────────────────────>│
  │  Response: {status: "RUNNING"}    │
  │<────────────────────────────────┤
  │                                    │  完成
  │  GET /runtime/jobs/abc123         │
  ├──────────────────────────────────>│
  │  Response: {status: "DONE",       │
  │             results: {...}}       │
  │<────────────────────────────────┤
  │                                    │
```

---

## 💾 数据格式

### 电路数据结构

```python
# Qiskit 电路对象
qc = QuantumCircuit(2)
qc.h(0)
qc.cx(0, 1)

# 内部表示（简化）
{
    "num_qubits": 2,
    "num_clbits": 0,
    "instructions": [
        {"name": "h", "qubits": [0]},
        {"name": "cx", "qubits": [0, 1]}
    ]
}
```

### 结果数据结构

```python
result = job.result()
# PrimitiveResult 对象

result[0]  # PubResult
result[0].data  # DataBin
result[0].data.meas  # BitArray
result[0].data.meas.get_counts()  # dict
# {'00': 512, '11': 512}
```

---

## ⚡ 性能考虑

### 本地模拟器
- **速度**: O(2^n) 复杂度，n = 量子比特数
- **瓶颈**: CPU 和内存
- **优化**: 使用 Qiskit Aer（C++ 加速）

### 云端模拟器
- **速度**: 网络延迟 + 队列时间 + 执行时间
- **瓶颈**: 网络、队列
- **优化**: 使用 Batch 批量提交

### 真实硬件
- **速度**: 量子门操作 ~100ns，但排队可能需要小时
- **瓶颈**: 队列、校准时间
- **优化**: 使用 Session、选择空闲后端

---

## 🛡️ 误差处理流程

### 无误差缓解（Level 0）
```
量子电路 → 执行 → 原始测量结果
```

### 读出误差缓解（Level 1）
```
量子电路 → 执行 → 原始结果
→ 测量噪声矩阵校准 → 缓解后结果
```

### ZNE 零噪声外推（Level 2）
```
量子电路 → 生成噪声放大版本（1x, 3x, 5x）
→ 多次执行 → 拟合噪声曲线 → 外推到零噪声 → 缓解结果
```

---

## 🎯 完整示例：从代码到结果

```python
# 1. 导入
from qiskit import QuantumCircuit
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2

# 2. 创建电路
qc = QuantumCircuit(2)
qc.h(0)
qc.cx(0, 1)
qc.measure_all()

# 3. 连接服务
service = QiskitRuntimeService()

# 4. 选择后端
backend = service.backend('ibmq_qasm_simulator')
print(f"使用: {backend.name}")
# 输出: 使用: ibmq_qasm_simulator

# 5. 创建 Sampler
sampler = SamplerV2(mode=backend)
sampler.options.default_shots = 1024

# 6. 提交任务
job = sampler.run([qc])
print(f"任务 ID: {job.job_id()}")
# 输出: 任务 ID: ch8e4qmg5d0...

# 7. 检查状态
print(f"状态: {job.status()}")
# 输出: 状态: JobStatus.QUEUED
# ... 等待 ...
# 输出: 状态: JobStatus.RUNNING
# 输出: 状态: JobStatus.DONE

# 8. 获取结果
result = job.result()
counts = result[0].data.meas.get_counts()

# 9. 分析
print(f"结果: {counts}")
# 输出: 结果: {'00': 503, '11': 521}

total = sum(counts.values())
for state, count in counts.items():
    prob = count / total
    print(f"|{state}⟩: {prob:.1%}")
# 输出:
# |00⟩: 49.1%
# |11⟩: 50.9%
```

### 这段代码的执行过程：

1. **第 1-2 行**: 导入库（本地）
2. **第 5-8 行**: 创建电路对象（本地内存）
3. **第 11 行**: 加载账户配置（读取本地文件）
4. **第 14 行**: 查询可用后端（API 调用 → IBM Cloud）
5. **第 18-19 行**: 创建 Sampler 对象（本地）
6. **第 22 行**: 提交任务（序列化电路 → HTTPS POST → IBM Cloud）
7. **第 23 行**: 打印任务 ID（已收到确认）
8. **第 26-27 行**: 查询状态（多次 API 调用）
9. **第 32 行**: 等待并下载结果（轮询 + HTTP GET）
10. **第 33 行**: 反序列化结果（本地处理）
11. **第 36-41 行**: 分析数据（本地计算）

---

## 🔑 关键要点

1. **原语是接口**: Sampler 和 Estimator 提供统一接口，隐藏底层复杂性

2. **后端决定执行位置**: 本地/云端/硬件由 backend 参数决定

3. **异步执行**: 云端任务是异步的，`job.result()` 会阻塞等待

4. **Session 优化**: 迭代算法应使用 Session 提高效率

5. **误差缓解**: 真实硬件需要误差缓解来提高精度

---

**现在你理解了 Qiskit IBM Runtime 代码如何执行！** 🎉
