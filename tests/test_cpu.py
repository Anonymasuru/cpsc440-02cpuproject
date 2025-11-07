"""
Test program for RISC-V CPU
Demonstrates various instruction types
"""

from riscv_cpu import RISCVCPU


def assemble_r_type(opcode, rd, funct3, rs1, rs2, funct7):
    """Assemble R-type instruction"""
    return (funct7 << 25) | (rs2 << 20) | (rs1 << 15) | (funct3 << 12) | (rd << 7) | opcode


def assemble_i_type(opcode, rd, funct3, rs1, imm):
    """Assemble I-type instruction"""
    return ((imm & 0xFFF) << 20) | (rs1 << 15) | (funct3 << 12) | (rd << 7) | opcode


def assemble_s_type(opcode, funct3, rs1, rs2, imm):
    """Assemble S-type instruction"""
    imm_11_5 = (imm >> 5) & 0x7F
    imm_4_0 = imm & 0x1F
    return (imm_11_5 << 25) | (rs2 << 20) | (rs1 << 15) | (funct3 << 12) | (imm_4_0 << 7) | opcode


def assemble_b_type(opcode, funct3, rs1, rs2, imm):
    """Assemble B-type instruction"""
    imm_12 = (imm >> 12) & 0x1
    imm_10_5 = (imm >> 5) & 0x3F
    imm_4_1 = (imm >> 1) & 0xF
    imm_11 = (imm >> 11) & 0x1
    return (imm_12 << 31) | (imm_10_5 << 25) | (rs2 << 20) | (rs1 << 15) | (funct3 << 12) | (imm_4_1 << 8) | (imm_11 << 7) | opcode


def assemble_u_type(opcode, rd, imm):
    """Assemble U-type instruction"""
    return (imm & 0xFFFFF000) | (rd << 7) | opcode


def assemble_j_type(opcode, rd, imm):
    """Assemble J-type instruction"""
    imm_20 = (imm >> 20) & 0x1
    imm_10_1 = (imm >> 1) & 0x3FF
    imm_11 = (imm >> 11) & 0x1
    imm_19_12 = (imm >> 12) & 0xFF
    return (imm_20 << 31) | (imm_19_12 << 12) | (imm_11 << 20) | (imm_10_1 << 21) | (rd << 7) | opcode


def test_basic_arithmetic():
    """Test basic arithmetic operations"""
    print("\n=== Test: Basic Arithmetic ===")
    
    cpu = RISCVCPU()
    
    program = [
        # ADDI x1, x0, 10      # x1 = 10
        assemble_i_type(0b0010011, 1, 0b000, 0, 10),
        
        # ADDI x2, x0, 20      # x2 = 20
        assemble_i_type(0b0010011, 2, 0b000, 0, 20),
        
        # ADD x3, x1, x2       # x3 = x1 + x2 = 30
        assemble_r_type(0b0110011, 3, 0b000, 1, 2, 0b0000000),
        
        # SUB x4, x2, x1       # x4 = x2 - x1 = 10
        assemble_r_type(0b0110011, 4, 0b000, 2, 1, 0b0100000),
        
        # Halt (all zeros)
        0x00000000
    ]
    
    cpu.load_program(program)
    cpu.debug = True
    cpu.run()
    
    print("\nResults:")
    print(f"x1 = {cpu.get_register(1)} (expected: 10)")
    print(f"x2 = {cpu.get_register(2)} (expected: 20)")
    print(f"x3 = {cpu.get_register(3)} (expected: 30)")
    print(f"x4 = {cpu.get_register(4)} (expected: 10)")
    
    assert cpu.get_register(1) == 10
    assert cpu.get_register(2) == 20
    assert cpu.get_register(3) == 30
    assert cpu.get_register(4) == 10
    print("✓ Test passed!")


def test_logical_operations():
    """Test logical operations"""
    print("\n=== Test: Logical Operations ===")
    
    cpu = RISCVCPU()
    
    program = [
        # ADDI x1, x0, 0xFF0   # x1 = 0xFF0
        assemble_i_type(0b0010011, 1, 0b000, 0, 0xFF0),
        
        # ADDI x2, x0, 0x0FF   # x2 = 0x0FF
        assemble_i_type(0b0010011, 2, 0b000, 0, 0x0FF),
        
        # AND x3, x1, x2       # x3 = x1 & x2 = 0x0F0
        assemble_r_type(0b0110011, 3, 0b111, 1, 2, 0b0000000),
        
        # OR x4, x1, x2        # x4 = x1 | x2 = 0xFFF
        assemble_r_type(0b0110011, 4, 0b110, 1, 2, 0b0000000),
        
        # XOR x5, x1, x2       # x5 = x1 ^ x2 = 0xF0F
        assemble_r_type(0b0110011, 5, 0b100, 1, 2, 0b0000000),
        
        0x00000000
    ]
    
    cpu.load_program(program)
    cpu.run()
    
    print("\nResults:")
    print(f"x3 = 0x{cpu.get_register(3):x} (expected: 0xf0)")
    print(f"x4 = 0x{cpu.get_register(4):x} (expected: 0xfff)")
    print(f"x5 = 0x{cpu.get_register(5):x} (expected: 0xf0f)")
    
    assert cpu.get_register(3) == 0xF0
    assert cpu.get_register(4) == 0xFFF
    assert cpu.get_register(5) == 0xF0F
    print("✓ Test passed!")


def test_memory_operations():
    """Test load and store operations"""
    print("\n=== Test: Memory Operations ===")
    
    cpu = RISCVCPU()
    
    program = [
        # ADDI x1, x0, 100     # x1 = 100 (address)
        assemble_i_type(0b0010011, 1, 0b000, 0, 100),
        
        # ADDI x2, x0, 42      # x2 = 42 (value)
        assemble_i_type(0b0010011, 2, 0b000, 0, 42),
        
        # SW x2, 0(x1)         # mem[100] = 42
        assemble_s_type(0b0100011, 0b010, 1, 2, 0),
        
        # LW x3, 0(x1)         # x3 = mem[100]
        assemble_i_type(0b0000011, 3, 0b010, 1, 0),
        
        0x00000000
    ]
    
    cpu.load_program(program)
    cpu.run()
    
    print("\nResults:")
    print(f"x3 = {cpu.get_register(3)} (expected: 42)")
    
    assert cpu.get_register(3) == 42
    print("✓ Test passed!")


def test_branch():
    """Test branch instructions"""
    print("\n=== Test: Branch Instructions ===")
    
    cpu = RISCVCPU()
    
    program = [
        # ADDI x1, x0, 10      # x1 = 10
        assemble_i_type(0b0010011, 1, 0b000, 0, 10),
        
        # ADDI x2, x0, 10      # x2 = 10
        assemble_i_type(0b0010011, 2, 0b000, 0, 10),
        
        # BEQ x1, x2, 8        # if x1 == x2, skip next instruction
        assemble_b_type(0b1100011, 0b000, 1, 2, 8),
        
        # ADDI x3, x0, 99      # x3 = 99 (should be skipped)
        assemble_i_type(0b0010011, 3, 0b000, 0, 99),
        
        # ADDI x3, x0, 42      # x3 = 42 (should execute)
        assemble_i_type(0b0010011, 3, 0b000, 0, 42),
        
        0x00000000
    ]
    
    cpu.load_program(program)
    cpu.run()
    
    print("\nResults:")
    print(f"x3 = {cpu.get_register(3)} (expected: 42)")
    
    assert cpu.get_register(3) == 42
    print("✓ Test passed!")


def test_lui_auipc():
    """Test LUI and AUIPC instructions"""
    print("\n=== Test: LUI and AUIPC ===")
    
    cpu = RISCVCPU()
    
    program = [
        # LUI x1, 0x12345      # x1 = 0x12345000
        assemble_u_type(0b0110111, 1, 0x12345000),
        
        # AUIPC x2, 0x1000     # x2 = PC + 0x1000000
        assemble_u_type(0b0010111, 2, 0x1000000),
        
        0x00000000
    ]
    
    cpu.load_program(program)
    cpu.run()
    
    print("\nResults:")
    print(f"x1 = 0x{cpu.get_register(1):08x} (expected: 0x12345000)")
    print(f"x2 = 0x{cpu.get_register(2):08x} (expected: 0x01000004)")
    
    assert cpu.get_register(1) == 0x12345000
    assert cpu.get_register(2) == 0x01000004  # PC was 4 when AUIPC executed
    print("✓ Test passed!")


def run_all_tests():
    """Run all test cases"""
    print("=" * 60)
    print("RISC-V CPU Test Suite")
    print("=" * 60)
    
    test_basic_arithmetic()
    test_logical_operations()
    test_memory_operations()
    test_branch()
    test_lui_auipc()
    
    print("\n" + "=" * 60)
    print("All tests passed! ✓")
    print("=" * 60)


if __name__ == "__main__":
    run_all_tests()