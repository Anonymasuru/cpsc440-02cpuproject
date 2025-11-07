# test_cpu_direct.py
from cpu_sim import CPU

# Create CPU instance
cpu = CPU()

# A small program encoded manually:
# addi x1, x0, 5
# addi x2, x0, 7
# add  x3, x1, x2
# jal  x0, 0  (halt)
program = [
    0x00500093,  # addi x1, x0, 5
    0x00700113,  # addi x2, x0, 7
    0x002081B3,  # add  x3, x1, x2
    0x0000006F,  # jal  x0, 0 (HALT)
]

# Manually load the program into memory
cpu.mem.load_prog_hex([f"{instr:08x}" for instr in program])

# Run the CPU
cpu.run()

# Check results
print("\nTest Assertions:")
print("x1 =", cpu.regs[1])  # Expect 5
print("x2 =", cpu.regs[2])  # Expect 7
print("x3 =", cpu.regs[3])  # Expect 12
assert cpu.regs[1] == 5
assert cpu.regs[2] == 7
assert cpu.regs[3] == 12
print("✅ CPU passed basic ADD/ADDI test")
