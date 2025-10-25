#!/usr/bin/env python3
"""
示例 1: 本地执行 - 使用模拟器测试量子程序
适合：开发、调试、学习
优点：快速、免费、无需网络
"""

from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_ibm_runtime import SamplerV2 as Sampler
from qiskit_ibm_runtime import EstimatorV2 as Estimator
from qiskit_ibm_runtime.fake_provider import FakeManilaV2

def example_sampler_local():
    """使用本地模拟器运行 Sampler"""
    print("=" * 60)
    print("示例 1: Sampler - 本地执行")
    print("=" * 60)

    # 创建一个简单的 Bell 态电路
    bell = QuantumCircuit(2, name="Bell")
    bell.h(0)  # 在第一个量子比特上应用 Hadamard 门
    bell.cx(0, 1)  # 应用 CNOT 门
    bell.measure_all()  # 测量所有量子比特

    # 使用本地模拟器（FakeManilaV2 模拟真实硬件的噪声特性）
    backend = FakeManilaV2()

    # 创建 Sampler 实例
    sampler = Sampler(mode=backend)
    sampler.options.default_shots = 1024  # 设置测量次数

    # 运行量子电路
    job = sampler.run([bell])

    # 获取结果
    result = job.result()
    pub_result = result[0]
    counts = pub_result.data.meas.get_counts()

    print(f"Job ID: {job.job_id()}")
    print(f"测量结果: {counts}")
    print("期望结果: 应该约50%是|00⟩，50%是|11⟩（Bell态特征）\n")

    return result


def example_estimator_local():
    """使用本地模拟器运行 Estimator"""
    print("=" * 60)
    print("示例 2: Estimator - 本地执行")
    print("=" * 60)

    # 创建参数化量子电路
    from qiskit.circuit import Parameter
    theta = Parameter('θ')

    circuit = QuantumCircuit(2)
    circuit.h(0)  # 生成叠加态
    circuit.p(theta, 0)  # 添加相位
    circuit.cx(0, 1)  # 纠缠

    # 定义要测量的可观测量（Pauli 字符串）
    observable = SparsePauliOp.from_list([
        ("ZZ", 1.0),  # Z⊗Z 算符，系数为1
        ("XX", 0.5),  # X⊗X 算符，系数为0.5
    ])

    # 使用本地模拟器
    backend = FakeManilaV2()
    pm = generate_preset_pass_manager(backend=backend, optimization_level=1)
    isa_circuit = pm.run(circuit)
    isa_observable = observable.apply_layout(isa_circuit.layout)

    # 创建 Estimator 实例
    estimator = Estimator(mode=backend)

    # 对不同的 theta 值计算期望值
    theta_values = [[0.0], [1.57], [3.14]]  # 0, π/2, π

    job = estimator.run([(isa_circuit, isa_observable, theta_values)])
    result = job.result()
    pub_result = result[0]

    print(f"Job ID: {job.job_id()}")
    print(f"期望值: {pub_result.data.evs}")
    print(f"标准差: {pub_result.data.stds}")
    print("说明: 这些是可观测量的期望值，用于优化量子算法\n")

    return result


def example_with_aer_simulator():
    """使用 Qiskit Aer 高性能模拟器"""
    print("=" * 60)
    print("示例 3: 使用 Aer 模拟器（更快速）")
    print("=" * 60)

    try:
        from qiskit_aer import AerSimulator

        # 创建量子电路
        qc = QuantumCircuit(3)
        qc.h([0, 1, 2])  # 在所有量子比特上应用 H 门
        qc.measure_all()

        # 使用 Aer 模拟器
        backend = AerSimulator()
        sampler = Sampler(mode=backend)
        sampler.options.default_shots = 2000

        job = sampler.run([qc])
        result = job.result()
        counts = result[0].data.meas.get_counts()

        print(f"Job ID: {job.job_id()}")
        print(f"测量结果: {counts}")
        print("期望: 8种状态均匀分布（000到111）\n")

        return result
    except ImportError:
        print("需要安装 qiskit-aer: pip install qiskit-aer\n")
        return None


if __name__ == "__main__":
    print("\n" + "🚀 Qiskit IBM Runtime - 本地执行示例" + "\n")

    # 运行示例
    example_sampler_local()
    example_estimator_local()
    example_with_aer_simulator()

    print("=" * 60)
    print("✅ 所有本地示例执行完毕！")
    print("=" * 60)
    print("\n提示:")
    print("1. 本地执行不需要 IBM Quantum 账户")
    print("2. 使用 FakeManilaV2 等模拟真实硬件的噪声")
    print("3. 用于开发和测试，然后再提交到真实硬件")
    print("4. 执行速度快，适合迭代开发\n")
