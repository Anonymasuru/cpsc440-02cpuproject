import arithmetic_logic_unit as alu
import bitops as bop
import utils as ut

def test_AND():
    assert alu.AND([0], [0]) == [0]
    assert alu.AND([0], [1]) == [0]
    assert alu.AND([1], [0]) == [0]
    assert alu.AND([1], [1]) == [1]

def test_OR():
    assert alu.OR([0], [0]) == [0]
    assert alu.OR([0], [1]) == [1]
    assert alu.OR([1], [0]) == [1]
    assert alu.OR([1], [1]) == [1]

def test_XOR():
    assert alu.XOR([0], [0]) == [0]
    assert alu.XOR([0], [1]) == [1]
    assert alu.XOR([1], [0]) == [1]
    assert alu.XOR([1], [1]) == [0]

def test_NOT():
    assert alu.NOT([0]) == [1]
    assert alu.NOT([1]) == [0]

def test_twos_complement():
    assert alu.twos_complement([0]*31+[1]) == [1]*32
    assert alu.twos_complement([1,0,1,0] + [0]*28) == [0,1,1,0] + [0]*28
    assert alu.twos_complement([1]*32) == [0]*31 + [1]
    assert alu.twos_complement([0,1,0,1] + [0]*28) == [1,0,1,1] + [0]*28

def test_shift():
    bv_pos = [0]*24 + [0,1,0,1,1,0,0,1]
    bv_neg = [1] + [0]*23 + [0,1,1,0,0,1,0]

    # SLL tests
    print("\n Shifter test")
    print(bop.bits_to_str(bv_pos), "-> shift left by one ->", bop.bits_to_str(alu.SLL(bv_pos, 1)))
    assert alu.SLL(bv_pos, 1) == bv_pos[1:] + [0]
    assert alu.SLL(bv_pos, 3) == bv_pos[3:] + [0,0,0]
    assert alu.SLL(bv_pos, 0) == bv_pos
    assert alu.SLL(bv_pos, 32) == [0]*32

    # SRL tests
    assert alu.SRL(bv_pos, 1) == [0] + bv_pos[:-1]
    assert alu.SRL(bv_pos, 3) == [0,0,0] + bv_pos[:-3]
    assert alu.SRL(bv_pos, 0) == bv_pos
    assert alu.SRL(bv_pos, 32) == [0]*32

    # SRA tests
    msb_pos = bv_pos[0]
    msb_neg = bv_neg[0]

    # Shift by 1
    assert alu.SRA(bv_neg, 1) == [msb_neg] + bv_neg[:-1]
    assert alu.SRA(bv_pos, 1) == [msb_pos] + bv_pos[:-1]

    # Shift by 3
    assert alu.SRA(bv_neg, 3) == [msb_neg]*3 + bv_neg[:-3]

    # Shift by 0
    assert alu.SRA(bv_pos, 0) == bv_pos

    print("All 32-bit shift tests passed!")

def test_ALU():
    # test cases
    a = [0]*28 + [0,1,0,1]  # 5 in 32-bit
    b = [0]*28 + [0,1,1,0]  # 6 in 32-bit
    print("\nAddition test")
    sum_result, sum_flags = alu.ADD(a, b)
    print(bop.bits_to_str(a), "+", bop.bits_to_str(b), "->", bop.bits_to_str(sum_result), ";", sum_flags)
    print("\nSubtraction test")
    sum_result, sum_flags = alu.SUB(a, b)
    print(bop.bits_to_str(a), "-", bop.bits_to_str(b), "->", bop.bits_to_str(sum_result), ";", sum_flags)
    print("\nMUL test")
    sum_result, sum_flags = alu.MUL(a, b)
    print(bop.bits_to_str(a), "*", bop.bits_to_str(b), "->", bop.bits_to_str(sum_result), ";", sum_flags)
    print("\nDIV test")
    sum_result, sum_flags = alu.DIV(b, a)
    print(bop.bits_to_str(b), "/", bop.bits_to_str(a), "->", bop.bits_to_str(sum_result), ";", sum_flags)

    # sum_result now contains 11 in 32-bit binary
    # carry indicates overflow (1 if sum > 32 bits)

def test_FPU():
    print("\n===== FLOATING POINT UNIT TESTS =====")

    # Helper for pretty printing
    def show_result(op, a_bits, b_bits, result_bits, overflow, underflow):
        print(f"\n{op} test")
        print("A =", bop.bits_to_str(a_bits))
        print("B =", bop.bits_to_str(b_bits))
        print("Result =", bop.bits_to_str(result_bits))
        print(f"Overflow={overflow}, Underflow={underflow}")

    # Example float32 test operands in IEEE 754 format (as 32-bit lists)
    # You can get these from struct.unpack or an online IEEE-754 converter.
    # 1.5  → 0x3FC00000
    # 2.25 → 0x40100000
    # 0.5  → 0x3F000000
    # -1.5 → 0xBFC00000

    a_bits = bop.str_to_bits("00111111110000000000000000000000")  # 1.5
    b_bits = bop.str_to_bits("01000000000100000000000000000000")  # 2.25
    c_bits = bop.str_to_bits("00111111000000000000000000000000")  # 0.5
    d_bits = bop.str_to_bits("10111111110000000000000000000000")  # -1.5

    # ---- fadd_32 tests ----
    result_bits, overflow, underflow = alu.fadd_32(a_bits, b_bits)
    show_result("FADD (1.5 + 2.25)", a_bits, b_bits, result_bits, overflow, underflow)

    result_bits, overflow, underflow = alu.fadd_32(a_bits, d_bits)
    show_result("FADD (1.5 + -1.5)", a_bits, d_bits, result_bits, overflow, underflow)

    # ---- fsub_32 tests ----
    result_bits, overflow, underflow = alu.fsub_32(b_bits, a_bits)
    show_result("FSUB (2.25 - 1.5)", b_bits, a_bits, result_bits, overflow, underflow)

    result_bits, overflow, underflow = alu.fsub_32(a_bits, b_bits)
    show_result("FSUB (1.5 - 2.25)", a_bits, b_bits, result_bits, overflow, underflow)

    # # ---- fmul_32 tests ----
    # result_bits, overflow, underflow = alu.fmul_32(a_bits, b_bits)
    # show_result("FMUL (1.5 * 2.25)", a_bits, b_bits, result_bits, overflow, underflow)

    # result_bits, overflow, underflow = alu.fmul_32(a_bits, c_bits)
    # show_result("FMUL (1.5 * 0.5)", a_bits, c_bits, result_bits, overflow, underflow)

    # # ---- Special case test: multiply by zero ----
    # zero_bits = bop.init_bitvector()
    # result_bits, overflow, underflow = alu.fmul_32(a_bits, zero_bits)
    # show_result("FMUL (1.5 * 0.0)", a_bits, zero_bits, result_bits, overflow, underflow)


def test_code_mod():
    print("Testing 'encoded_twos_complement' with 13 and -13...\n")
    print(ut.encoded_twos_complement(13))
    print(ut.encoded_twos_complement(-13))
    print(ut.encoded_twos_complement(2**31)) # Overflow test

    print("\nTesting 'decoded_twos_complement'...\n")
    print(ut.decoded_twos_complement("00000000000000000000000000001101"))
    print(ut.decoded_twos_complement("11111111111111111111111111110011"))

def run_tests():
    print("\nLogical operator test")
    test_AND()
    test_OR()
    test_XOR()
    test_NOT()
    print("All logical operator tests passed")
    test_ALU()
    # test_FPU()
    test_shift()
    test_twos_complement()
    test_code_mod()
    print("All tests passed!")

if __name__ == "__main__":
    run_tests()
