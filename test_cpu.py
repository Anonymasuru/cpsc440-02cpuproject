"""
Test Suite for RISC-V CPU Simulator
Tests the cpu_sim.py implementation with proper assembly encoding
"""

import cpu_sim

class RISCVAssembler:
    """Simple assembler to generate RISC-V machine code"""
    
    @staticmethod
    def r_type(opcode, rd, funct3, rs1, rs2, funct7):
        return (funct7 << 25) | (rs2 << 20) | (rs1 << 15) | (funct3 << 12) | (rd << 7) | opcode
    
    @staticmethod
    def i_type(opcode, rd, funct3, rs1, imm):
        return ((imm & 0xFFF) << 20) | (rs1 << 15) | (funct3 << 12) | (rd << 7) | opcode
    
    @staticmethod
    def s_type(opcode, funct3, rs1, rs2, imm):
        imm_11_5 = (imm >> 5) & 0x7F
        imm_4_0 = imm & 0x1F
        return (imm_11_5 << 25) | (rs2 << 20) | (rs1 << 15) | (funct3 << 12) | (imm_4_0 << 7) | opcode
    
    @staticmethod
    def b_type(opcode, funct3, rs1, rs2, imm):
        imm_12 = (imm >> 12) & 0x1
        imm_10_5 = (imm >> 5) & 0x3F
        imm_4_1 = (imm >> 1) & 0xF
        imm_11 = (imm >> 11) & 0x1
        return (imm_12 << 31) | (imm_10_5 << 25) | (rs2 << 20) | (rs1 << 15) | (funct3 << 12) | (imm_4_1 << 8) | (imm_11 << 7) | opcode
    
    @staticmethod
    def u_type(opcode, rd, imm):
        return (imm & 0xFFFFF000) | (rd << 7) | opcode
    
    @staticmethod
    def j_type(opcode, rd, imm):
        imm_20 = (imm >> 20) & 0x1
        imm_10_1 = (imm >> 1) & 0x3FF
        imm_11 = (imm >> 11) & 0x1
        imm_19_12 = (imm >> 12) & 0xFF
        return (imm_20 << 31) | (imm_19_12 << 12) | (imm_11 << 20) | (imm_10_1 << 21) | (rd << 7) | opcode
    
    # Instruction helpers
    @staticmethod
    def add(rd, rs1, rs2):
        return RISCVAssembler.r_type(0x33, rd, 0x0, rs1, rs2, 0x00)
    
    @staticmethod
    def sub(rd, rs1, rs2):
        return RISCVAssembler.r_type(0x33, rd, 0x0, rs1, rs2, 0x20)
    
    @staticmethod
    def and_op(rd, rs1, rs2):
        return RISCVAssembler.r_type(0x33, rd, 0x7, rs1, rs2, 0x00)
    
    @staticmethod
    def or_op(rd, rs1, rs2):
        return RISCVAssembler.r_type(0x33, rd, 0x6, rs1, rs2, 0x00)
    
    @staticmethod
    def xor(rd, rs1, rs2):
        return RISCVAssembler.r_type(0x33, rd, 0x4, rs1, rs2, 0x00)
    
    @staticmethod
    def sll(rd, rs1, rs2):
        return RISCVAssembler.r_type(0x33, rd, 0x1, rs1, rs2, 0x00)
    
    @staticmethod
    def srl(rd, rs1, rs2):
        return RISCVAssembler.r_type(0x33, rd, 0x5, rs1, rs2, 0x00)
    
    @staticmethod
    def sra(rd, rs1, rs2):
        return RISCVAssembler.r_type(0x33, rd, 0x5, rs1, rs2, 0x20)
    
    @staticmethod
    def addi(rd, rs1, imm):
        return RISCVAssembler.i_type(0x13, rd, 0x0, rs1, imm)
    
    @staticmethod
    def andi(rd, rs1, imm):
        return RISCVAssembler.i_type(0x13, rd, 0x7, rs1, imm)
    
    @staticmethod
    def ori(rd, rs1, imm):
        return RISCVAssembler.i_type(0x13, rd, 0x6, rs1, imm)
    
    @staticmethod
    def xori(rd, rs1, imm):
        return RISCVAssembler.i_type(0x13, rd, 0x4, rs1, imm)
    
    @staticmethod
    def lw(rd, rs1, imm):
        return RISCVAssembler.i_type(0x03, rd, 0x2, rs1, imm)
    
    @staticmethod
    def sw(rs2, rs1, imm):
        return RISCVAssembler.s_type(0x23, 0x2, rs1, rs2, imm)
    
    @staticmethod
    def beq(rs1, rs2, imm):
        return RISCVAssembler.b_type(0x63, 0x0, rs1, rs2, imm)
    
    @staticmethod
    def bne(rs1, rs2, imm):
        return RISCVAssembler.b_type(0x63, 0x1, rs1, rs2, imm)
    
    @staticmethod
    def lui(rd, imm):
        return RISCVAssembler.u_type(0x37, rd, imm)
    
    @staticmethod
    def auipc(rd, imm):
        return RISCVAssembler.u_type(0x17, rd, imm)
    
    @staticmethod
    def jal(rd, imm):
        return RISCVAssembler.j_type(0x6F, rd, imm)
    
    @staticmethod
    def jalr(rd, rs1, imm):
        return RISCVAssembler.i_type(0x67, rd, 0x0, rs1, imm)
    
    @staticmethod
    def halt():
        return RISCVAssembler.jal(0, 0)  # JAL x0, 0


def test_arithmetic():
    """Test basic arithmetic operations"""
    print("\n" + "="*60)
    print("TEST: Arithmetic Operations")
    print("="*60)
    
    asm = RISCVAssembler
    program = [
        asm.addi(1, 0, 10),      # x1 = 10
        asm.addi(2, 0, 20),      # x2 = 20
        asm.add(3, 1, 2),        # x3 = x1 + x2 = 30
        asm.sub(4, 2, 1),        # x4 = x2 - x1 = 10
        asm.halt()
    ]
    
    cpu = cpu_sim.CPU()
    cpu.load_prog_hex([f"0x{instr:08X}" for instr in program])
    cpu.run(max_steps=10)
    
    print(f"\nResults:")
    print(f"  x1 = {cpu.regs[1]} (expected: 10)")
    print(f"  x2 = {cpu.regs[2]} (expected: 20)")
    print(f"  x3 = {cpu.regs[3]} (expected: 30)")
    print(f"  x4 = {cpu.regs[4]} (expected: 10)")
    
    assert cpu.regs[1] == 10
    assert cpu.regs[2] == 20
    assert cpu.regs[3] == 30
    assert cpu.regs[4] == 10
    print("✓ Test PASSED")


def test_logical():
    """Test logical operations"""
    print("\n" + "="*60)
    print("TEST: Logical Operations")
    print("="*60)
    
    asm = RISCVAssembler
    program = [
        asm.addi(1, 0, 0xFF),    # x1 = 0xFF
        asm.addi(2, 0, 0xF0),    # x2 = 0xF0
        asm.and_op(3, 1, 2),     # x3 = x1 & x2 = 0xF0
        asm.or_op(4, 1, 2),      # x4 = x1 | x2 = 0xFF
        asm.xor(5, 1, 2),        # x5 = x1 ^ x2 = 0x0F
        asm.halt()
    ]
    
    cpu = cpu_sim.CPU()
    cpu.load_prog_hex([f"0x{instr:08X}" for instr in program])
    cpu.run(max_steps=10)
    
    print(f"\nResults:")
    print(f"  x3 = 0x{cpu.regs[3]:X} (expected: 0xF0)")
    print(f"  x4 = 0x{cpu.regs[4]:X} (expected: 0xFF)")
    print(f"  x5 = 0x{cpu.regs[5]:X} (expected: 0xF)")
    
    assert cpu.regs[3] == 0xF0
    assert cpu.regs[4] == 0xFF
    assert cpu.regs[5] == 0x0F
    print("✓ Test PASSED")


def test_memory():
    """Test load and store operations"""
    print("\n" + "="*60)
    print("TEST: Memory Operations")
    print("="*60)
    
    asm = RISCVAssembler
    program = [
        asm.addi(1, 0, 100),     # x1 = 100 (address)
        asm.addi(2, 0, 42),      # x2 = 42 (value)
        asm.sw(2, 1, 0),         # mem[100] = 42
        asm.lw(3, 1, 0),         # x3 = mem[100]
        asm.halt()
    ]
    
    cpu = cpu_sim.CPU()
    cpu.load_prog_hex([f"0x{instr:08X}" for instr in program])
    cpu.run(max_steps=10)
    
    print(f"\nResults:")
    print(f"  x3 = {cpu.regs[3]} (expected: 42)")
    
    assert cpu.regs[3] == 42
    print("✓ Test PASSED")


def test_branches():
    """Test branch instructions"""
    print("\n" + "="*60)
    print("TEST: Branch Instructions")
    print("="*60)
    
    asm = RISCVAssembler
    program = [
        asm.addi(1, 0, 10),      # x1 = 10
        asm.addi(2, 0, 10),      # x2 = 10
        asm.beq(1, 2, 8),        # if x1 == x2, skip next instruction
        asm.addi(3, 0, 99),      # x3 = 99 (should be skipped)
        asm.addi(3, 0, 42),      # x3 = 42 (should execute)
        asm.halt()
    ]
    
    cpu = cpu_sim.CPU()
    cpu.load_prog_hex([f"0x{instr:08X}" for instr in program])
    cpu.run(max_steps=10)
    
    print(f"\nResults:")
    print(f"  x3 = {cpu.regs[3]} (expected: 42)")
    
    assert cpu.regs[3] == 42
    print("✓ Test PASSED")


def test_lui_auipc():
    """Test LUI and AUIPC instructions"""
    print("\n" + "="*60)
    print("TEST: LUI and AUIPC")
    print("="*60)
    
    asm = RISCVAssembler
    program = [
        asm.lui(1, 0x12345000),  # x1 = 0x12345000
        asm.auipc(2, 0x1000),    # x2 = PC + 0x1000
        asm.halt()
    ]
    
    cpu = cpu_sim.CPU()
    cpu.load_prog_hex([f"0x{instr:08X}" for instr in program])
    cpu.run(max_steps=10)
    
    print(f"\nResults:")
    print(f"  x1 = 0x{cpu.regs[1]:08X} (expected: 0x12345000)")
    print(f"  x2 = 0x{cpu.regs[2]:08X} (expected: 0x00001004)")
    
    assert cpu.regs[1] == 0x12345000
    assert cpu.regs[2] == 0x00001004  # PC was 4 when AUIPC executed
    print("✓ Test PASSED")


def test_shifts():
    """Test shift operations"""
    print("\n" + "="*60)
    print("TEST: Shift Operations")
    print("="*60)
    
    asm = RISCVAssembler
    program = [
        asm.addi(1, 0, 8),       # x1 = 8
        asm.addi(2, 0, 2),       # x2 = 2 (shift amount)
        asm.sll(3, 1, 2),        # x3 = x1 << 2 = 32
        asm.srl(4, 1, 2),        # x4 = x1 >> 2 = 2
        asm.halt()
    ]
    
    cpu = cpu_sim.CPU()
    cpu.load_prog_hex([f"0x{instr:08X}" for instr in program])
    cpu.run(max_steps=10)
    
    print(f"\nResults:")
    print(f"  x3 = {cpu.regs[3]} (expected: 32)")
    print(f"  x4 = {cpu.regs[4]} (expected: 2)")
    
    assert cpu.regs[3] == 32
    assert cpu.regs[4] == 2
    print("✓ Test PASSED")


def run_all_tests():
    """Run complete test suite"""
    print("\n" + "="*60)
    print("RISC-V CPU TEST SUITE")
    print("="*60)
    
    tests = [
        test_arithmetic,
        test_logical,
        test_memory,
        test_branches,
        test_lui_auipc,
        test_shifts,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"✗ Test FAILED: {e}")
            failed += 1
        except Exception as e:
            print(f"✗ Test ERROR: {e}")
            failed += 1
    
    print("\n" + "="*60)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("="*60)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)