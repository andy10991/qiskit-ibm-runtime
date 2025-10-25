#!/usr/bin/env python3
"""
示例 2: 云端执行 - 使用 IBM Quantum 真实硬件或云端模拟器
适合：生产环境、精确计算、研究
前提：需要 IBM Quantum 账户和 API Token
"""

from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_ibm_runtime import QiskitRuntimeService, Session
from qiskit_ibm_runtime import SamplerV2 as Sampler
from qiskit_ibm_runtime import EstimatorV2 as Estimator


def setup_account():
    """
    设置 IBM Quantum 账户

    首次使用需要保存账户凭证：
    QiskitRuntimeService.save_account(
        channel="ibm_quantum_platform",
        token="YOUR_API_TOKEN_HERE",
        instance="YOUR_CRN_HERE"  # 可选
    )
    """
    try:
        # 尝试加载已保存的账户
        service = QiskitRuntimeService()
        print("✅ 成功加载已保存的账户")
        return service
    except Exception as e:
        print(f"❌ 账户加载失败: {e}")
        print("\n请先设置账户:")
        print("1. 访问 https://quantum.cloud.ibm.com/")
        print("2. 获取 API Token")
        print("3. 运行以下代码保存账户:")
        print("""
from qiskit_ibm_runtime import QiskitRuntimeService
QiskitRuntimeService.save_account(
    channel="ibm_quantum_platform",
    token="YOUR_API_TOKEN",
    instance="YOUR_CRN"  # 可选
)
        """)
        return None


def example_cloud_sampler():
    """在云端量子硬件上运行 Sampler"""
    print("=" * 60)
    print("示例 1: 云端执行 - Sampler")
    print("=" * 60)

    service = setup_account()
    if not service:
        return

    # 创建 Bell 态电路
    bell = QuantumCircuit(2)
    bell.h(0)
    bell.cx(0, 1)
    bell.measure_all()

    # 选择后端
    # 选项1: 使用最空闲的真实量子处理器
    # backend = service.least_busy(operational=True, simulator=False)

    # 选项2: 使用指定的量子处理器
    # backend = service.backend('ibm_brisbane')

    # 选项3: 使用云端模拟器（推荐用于测试）
    backend = service.backend('ibmq_qasm_simulator')

    print(f"使用后端: {backend.name}")
    print(f"量子比特数: {backend.num_qubits}")
    print(f"待处理任务数: {backend.status().pending_jobs}")

    # 优化电路以适配后端
    pm = generate_preset_pass_manager(backend=backend, optimization_level=1)
    isa_circuit = pm.run(bell)

    # 创建 Sampler 并运行
    sampler = Sampler(mode=backend)
    sampler.options.default_shots = 1024

    job = sampler.run([isa_circuit])
    print(f"\n任务已提交! Job ID: {job.job_id()}")
    print(f"任务状态: {job.status()}")
    print("等待结果...")

    # 获取结果（会阻塞直到完成）
    result = job.result()
    counts = result[0].data.meas.get_counts()

    print(f"\n测量结果: {counts}")
    print("✅ 任务完成!\n")

    return result


def example_cloud_estimator_with_session():
    """使用 Session 进行迭代计算"""
    print("=" * 60)
    print("示例 2: 云端执行 - Estimator + Session")
    print("=" * 60)

    service = setup_account()
    if not service:
        return

    # 创建参数化电路
    from qiskit.circuit import Parameter
    import numpy as np

    theta = Parameter('θ')
    circuit = QuantumCircuit(2)
    circuit.h(0)
    circuit.p(theta, 0)
    circuit.cx(0, 1)

    # 定义可观测量
    observable = SparsePauliOp.from_list([("ZZ", 1), ("XX", 1)])

    # 选择后端
    backend = service.backend('ibmq_qasm_simulator')

    # 优化电路
    pm = generate_preset_pass_manager(backend=backend, optimization_level=1)
    isa_circuit = pm.run(circuit)
    isa_observable = observable.apply_layout(isa_circuit.layout)

    # 使用 Session（任务优先调度，适合迭代算法）
    with Session(backend=backend) as session:
        print(f"Session ID: {session.session_id}")

        estimator = Estimator(mode=session)
        estimator.options.default_precision = 0.05
        estimator.options.resilience_level = 1  # 启用误差缓解

        # 迭代计算不同参数的期望值
        print("\n进行迭代计算...")
        for i in range(3):
            theta_val = [i * np.pi / 4]

            job = estimator.run([(isa_circuit, isa_observable, theta_val)])
            print(f"迭代 {i+1}: Job {job.job_id()} 已提交")

            result = job.result()
            ev = result[0].data.evs
            std = result[0].data.stds

            print(f"  θ = {theta_val[0]:.3f}, 期望值 = {ev:.3f} ± {std:.3f}")

        print(f"\n✅ Session 完成! 所有任务在同一会话中优先执行")

    return session


def example_batch_execution():
    """使用 Batch 模式批量提交任务"""
    print("=" * 60)
    print("示例 3: Batch 模式 - 批量执行")
    print("=" * 60)

    service = setup_account()
    if not service:
        return

    from qiskit_ibm_runtime import Batch

    # 创建多个电路
    circuits = []
    for i in range(3):
        qc = QuantumCircuit(2)
        qc.h(0)
        for _ in range(i):
            qc.cx(0, 1)
            qc.cx(1, 0)
        qc.measure_all()
        circuits.append(qc)

    backend = service.backend('ibmq_qasm_simulator')

    # 使用 Batch 模式
    with Batch(backend=backend) as batch:
        sampler = Sampler(mode=batch)
        sampler.options.default_shots = 500

        # 批量提交
        job = sampler.run(circuits)
        print(f"批量任务已提交: {job.job_id()}")

        result = job.result()

        for i, pub_result in enumerate(result):
            counts = pub_result.data.meas.get_counts()
            print(f"\n电路 {i+1} 结果: {counts}")

    print("\n✅ Batch 执行完成!\n")
    return result


def example_monitor_job():
    """监控任务执行状态"""
    print("=" * 60)
    print("示例 4: 任务监控")
    print("=" * 60)

    service = setup_account()
    if not service:
        return

    # 列出最近的任务
    jobs = service.jobs(limit=5)
    print("最近的 5 个任务:")
    for job in jobs:
        print(f"  - {job.job_id()}: {job.status()}")

    # 检索特定任务
    # job = service.job('JOB_ID_HERE')
    # result = job.result()

    print("\n可用的后端:")
    backends = service.backends()
    for backend in backends[:5]:
        print(f"  - {backend.name}: {backend.num_qubits} qubits")


if __name__ == "__main__":
    print("\n" + "☁️  Qiskit IBM Runtime - 云端执行示例" + "\n")

    import sys

    # 提示用户
    print("⚠️  注意: 这些示例需要有效的 IBM Quantum 账户")
    print("如果没有账户，请访问: https://quantum.cloud.ibm.com/\n")

    response = input("是否继续? (y/n): ")
    if response.lower() != 'y':
        print("已取消")
        sys.exit(0)

    # 运行示例
    try:
        example_cloud_sampler()
        # example_cloud_estimator_with_session()
        # example_batch_execution()
        example_monitor_job()

        print("=" * 60)
        print("✅ 云端示例执行完毕！")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ 错误: {e}")
        print("请检查网络连接和账户配置")
