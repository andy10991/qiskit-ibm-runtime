#!/usr/bin/env python3
"""
示例 3: 高级功能 - 展示实际量子算法
包括: VQE、误差缓解、动态电路等
"""

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit import Parameter
from qiskit.quantum_info import SparsePauliOp
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_ibm_runtime import SamplerV2 as Sampler
from qiskit_ibm_runtime import EstimatorV2 as Estimator
from qiskit_ibm_runtime import Session
from qiskit_ibm_runtime.fake_provider import FakeManilaV2


def example_vqe_simulation():
    """
    变分量子本征求解器 (VQE) 示例
    用于找到 Hamiltonian 的最小本征值
    """
    print("=" * 60)
    print("示例 1: VQE 算法 - 氢分子基态能量计算")
    print("=" * 60)

    # 定义氢分子的 Hamiltonian（简化版）
    # H = -1.05 * II + 0.39 * ZZ - 0.39 * XX - 0.01 * YY
    hamiltonian = SparsePauliOp.from_list([
        ("II", -1.05),
        ("ZZ", 0.39),
        ("XX", -0.39),
        ("YY", -0.01),
    ])

    # 创建变分电路（ansatz）
    def create_ansatz(params):
        qc = QuantumCircuit(2)
        qc.ry(params[0], 0)
        qc.ry(params[1], 1)
        qc.cx(0, 1)
        qc.ry(params[2], 0)
        qc.ry(params[3], 1)
        return qc

    # 使用本地后端
    backend = FakeManilaV2()

    # 经典优化器（简单的梯度下降）
    def cost_function(params, estimator, circuit, observable):
        """计算能量期望值"""
        job = estimator.run([(circuit, observable, params)])
        result = job.result()
        energy = result[0].data.evs
        return energy

    # 运行 VQE
    with Session(backend=backend) as session:
        estimator = Estimator(mode=session)
        estimator.options.resilience_level = 1

        # 初始参数
        params = [0.0, 0.0, 0.0, 0.0]

        print("开始优化...")
        print(f"初始参数: {params}")

        # 简单的优化循环（实际应用中应使用 scipy.optimize）
        for iteration in range(5):
            circuit = create_ansatz(params)
            pm = generate_preset_pass_manager(backend=backend, optimization_level=1)
            isa_circuit = pm.run(circuit)
            isa_observable = hamiltonian.apply_layout(isa_circuit.layout)

            energy = cost_function(params, estimator, isa_circuit, isa_observable)
            print(f"迭代 {iteration + 1}: 能量 = {energy:.4f} Ha")

            # 简单的参数更新（这里只是演示）
            params = [p + np.random.normal(0, 0.1) for p in params]

    print(f"\n最终能量: {energy:.4f} Ha")
    print("参考值（精确解）: -1.857 Ha")
    print("✅ VQE 优化完成!\n")


def example_error_mitigation():
    """
    误差缓解示例
    展示如何使用不同的误差抑制和缓解技术
    """
    print("=" * 60)
    print("示例 2: 误差缓解技术")
    print("=" * 60)

    # 创建一个简单电路
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)
    qc.measure_all()

    backend = FakeManilaV2()

    sampler = Sampler(mode=backend)

    # 配置误差缓解选项
    print("\n配置误差缓解选项:")

    # 1. 基本设置（无误差缓解）
    print("\n1️⃣ 无误差缓解:")
    sampler.options.resilience_level = 0
    job = sampler.run([qc])
    result = job.result()
    counts_no_mitigation = result[0].data.meas.get_counts()
    print(f"   结果: {counts_no_mitigation}")

    # 2. 读出误差缓解
    print("\n2️⃣ 启用读出误差缓解:")
    sampler.options.resilience_level = 1
    job = sampler.run([qc])
    result = job.result()
    counts_with_mitigation = result[0].data.meas.get_counts()
    print(f"   结果: {counts_with_mitigation}")

    # 3. 动态解耦（抑制噪声）
    print("\n3️⃣ 配置动态解耦:")
    sampler.options.dynamical_decoupling.enable = True
    sampler.options.dynamical_decoupling.sequence_type = "XY4"
    print("   动态解耦序列: XY4")

    # 4. Twirling（随机化编译）
    print("\n4️⃣ 配置 Pauli Twirling:")
    sampler.options.twirling.enable_gates = True
    sampler.options.twirling.enable_measure = True
    print("   Twirling 已启用")

    print("\n✅ 误差缓解配置完成!\n")


def example_zero_noise_extrapolation():
    """
    零噪声外推 (ZNE) 示例
    通过放大噪声并外推到零噪声极限
    """
    print("=" * 60)
    print("示例 3: 零噪声外推 (ZNE)")
    print("=" * 60)

    # 创建电路和可观测量
    theta = Parameter('θ')
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.p(theta, 0)
    qc.cx(0, 1)

    observable = SparsePauliOp.from_list([("ZZ", 1)])

    backend = FakeManilaV2()
    pm = generate_preset_pass_manager(backend=backend, optimization_level=1)
    isa_circuit = pm.run(qc)
    isa_observable = observable.apply_layout(isa_circuit.layout)

    estimator = Estimator(mode=backend)

    # 配置 ZNE
    print("配置 ZNE 参数:")
    estimator.options.resilience_level = 2  # 启用 ZNE
    estimator.options.resilience.zne_mitigation = True
    estimator.options.resilience.zne.noise_factors = [1, 3, 5]  # 噪声放大因子
    estimator.options.resilience.zne.extrapolator = "linear"  # 外推方法

    print(f"  噪声因子: {estimator.options.resilience.zne.noise_factors}")
    print(f"  外推方法: {estimator.options.resilience.zne.extrapolator}")

    # 运行
    job = estimator.run([(isa_circuit, isa_observable, [1.57])])  # θ = π/2
    result = job.result()

    print(f"\n外推后的期望值: {result[0].data.evs:.4f}")
    print(f"标准差: {result[0].data.stds:.4f}")
    print("✅ ZNE 缓解完成!\n")


def example_execution_options():
    """
    执行选项配置示例
    """
    print("=" * 60)
    print("示例 4: 执行选项配置")
    print("=" * 60)

    backend = FakeManilaV2()
    sampler = Sampler(mode=backend)

    # 配置各种执行选项
    print("可配置的选项:")

    # 1. 基本选项
    sampler.options.default_shots = 2048
    print(f"1️⃣ 测量次数: {sampler.options.default_shots}")

    # 2. 执行选项
    sampler.options.execution.init_qubits = True  # 初始化量子比特
    sampler.options.execution.rep_delay = 0.001  # 重复延迟（秒）
    print(f"2️⃣ 初始化量子比特: {sampler.options.execution.init_qubits}")
    print(f"3️⃣ 重复延迟: {sampler.options.execution.rep_delay} s")

    # 3. 最大执行时间
    sampler.options.max_execution_time = 600  # 秒
    print(f"4️⃣ 最大执行时间: {sampler.options.max_execution_time} s")

    # 4. 环境选项（添加标签等）
    sampler.options.environment.job_tags = ["tutorial", "test"]
    print(f"5️⃣ 任务标签: {sampler.options.environment.job_tags}")

    # 5. 日志级别
    sampler.options.environment.log_level = "INFO"
    print(f"6️⃣ 日志级别: {sampler.options.environment.log_level}")

    print("\n✅ 选项配置完成!\n")


def example_result_visualization():
    """
    结果可视化示例
    """
    print("=" * 60)
    print("示例 5: 结果分析")
    print("=" * 60)

    # 创建并运行电路
    qc = QuantumCircuit(3)
    qc.h(range(3))
    qc.measure_all()

    backend = FakeManilaV2()
    sampler = Sampler(mode=backend)
    sampler.options.default_shots = 1000

    job = sampler.run([qc])
    result = job.result()
    pub_result = result[0]

    # 分析结果
    print("任务元数据:")
    print(f"  - 电路元数据: {pub_result.metadata}")

    counts = pub_result.data.meas.get_counts()
    print(f"\n测量计数: {counts}")

    # 计算概率分布
    total_shots = sum(counts.values())
    print(f"\n概率分布:")
    for state, count in sorted(counts.items()):
        prob = count / total_shots
        print(f"  |{state:03b}⟩: {prob:.3f} ({count}/{total_shots})")

    # 理论概率（均匀叠加）
    print(f"\n理论概率（理想情况）: 1/8 = 0.125 for each state")
    print("✅ 结果分析完成!\n")


if __name__ == "__main__":
    print("\n" + "⚡ Qiskit IBM Runtime - 高级功能示例" + "\n")

    # 运行示例
    example_vqe_simulation()
    example_error_mitigation()
    example_zero_noise_extrapolation()
    example_execution_options()
    example_result_visualization()

    print("=" * 60)
    print("✅ 所有高级示例执行完毕！")
    print("=" * 60)
    print("\n这些示例展示了:")
    print("1. VQE - 变分量子算法")
    print("2. 误差缓解 - 提高结果准确性")
    print("3. ZNE - 零噪声外推")
    print("4. 执行选项 - 精细控制")
    print("5. 结果分析 - 数据处理\n")
