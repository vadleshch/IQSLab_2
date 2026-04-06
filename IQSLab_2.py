import random
from fractions import Fraction
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit.circuit.library import QFT
from qiskit.primitives import StatevectorSampler

N = 15
count_qubits = 8
target_qubits = 4
q = 2 ** count_qubits
bases = [2, 4, 7, 8, 11, 13, 14]

def mult_mod_15_gate(b):
    qc = QuantumCircuit(4)

    if b == 2 or b == 13:
        qc.swap(2, 3)
        qc.swap(1, 2)
        qc.swap(0, 1)
    elif b == 7 or b == 8:
        qc.swap(0, 1)
        qc.swap(1, 2)
        qc.swap(2, 3)
    elif b == 4 or b == 11:
        qc.swap(1, 3)
        qc.swap(0, 2)

    if b == 7 or b == 11 or b == 13 or b == 14:
        qc.x(0)
        qc.x(1)
        qc.x(2)
        qc.x(3)

    return qc.to_gate()

def build_circuit(a):
    control = QuantumRegister(count_qubits, "c")
    target = QuantumRegister(target_qubits, "t")
    out = ClassicalRegister(count_qubits, "out")

    qc = QuantumCircuit(control, target, out)
    qc.x(target[0])

    for k in range(count_qubits):
        qc.h(control[k])
        b = pow(a, 2 ** k, N)

        if b != 1:
            gate = mult_mod_15_gate(b).control()
            qc.compose(gate, [control[k], target[0], target[1], target[2], target[3]], inplace=True)

    qc.compose(QFT(count_qubits, inverse=True), control, inplace=True)
    qc.measure(control, out)

    return qc

def get_order(a, bits):
    y = int(bits, 2)

    if y == 0:
        return None

    frac = Fraction(y, q).limit_denominator(N)
    d = frac.denominator

    if d <= 1:
        return None

    for k in range(1, N + 1):
        r = d * k
        if r > N:
            break
        if pow(a, r, N) == 1:
            return r

    return None

def shor(a):
    sampler = StatevectorSampler()
    qc = build_circuit(a)
    result = sampler.run([qc], shots=1024).result()[0]
    counts = result.data["out"].get_counts()
    sorted_counts = sorted(counts.items(), key=lambda x: x[1], reverse=True)

    r = None
    bits = None
    y = None

    for bits0, _ in sorted_counts:
        r0 = get_order(a, bits0)
        if r0 is not None:
            r = r0
            bits = bits0
            y = int(bits0, 2)
            break

    return a, r, bits, y, counts

def print_result(res):
    a, r, bits, y, counts = res

    print("a =", a)
    print("Порядок =", r)
    print("Рядок вимірювання =", bits)
    print("y =", y)
    print("Результати вимірювань:")

    sorted_counts = sorted(counts.items(), key=lambda x: x[1], reverse=True)

    for bits, count in sorted_counts:
        print(bits, ":", count)

    print()

selected = random.sample(bases, 3)

for a in selected:
    print_result(shor(a))