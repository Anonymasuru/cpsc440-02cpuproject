import f_register as fr
import utils as ut
import bitops as bop
XLEN = 32

# These operators appear to go through the entire array and produce results based on their logic criteria

# Logical AND between two bitvectors
def AND(a_bits, b_bits):
    return [1 if (a_bits[i] == 1 and b_bits[i] == 1) else 0 for i in range(len(a_bits))]

# Logical OR between two bitvectors
def OR(a_bits, b_bits):
    return [1 if (a_bits[i] == 1 or b_bits[i] == 1) else 0 for i in range(len(a_bits))]

# Logical XOR between two bitvectors
def XOR(a_bits, b_bits):
    return [1 if (a_bits[i] != b_bits[i]) else 0 for i in range(len(a_bits))]

# Logical NOT (invert each bit)
def NOT(a_bits):
    return [0 if bit == 1 else 1 for bit in a_bits]

def twos_complement(a):
    inverted = NOT(a)
    one = bop.init_bitvector_one()
    result, _ = ADD(inverted, one)
    return result

def mask_bits(value, mask):
    return [value_bit & mask_bit for value_bit, mask_bit in zip(value, mask)]

# Direct comparison operators
def bv_gt(a, b): return int(a > b) # greater than
def bv_lt(a, b): return int(a < b) # less than
def bv_eq(a, b): return int(a == b) # equal
def bv_ge(a, b): return int(a >= b) # greater than or equal
def bv_le(a, b): return int(a <= b) # less than or equal

#========
#SHIFTERS
#========

def SLL(rs1, n):
    # Copy the input to avoid modifying it directly
    shifted = rs1[:]

    # Perform the shift 'n' times
    for _ in range(n):
        shifted.pop(0)      # Remove the most significant bit (MSB)
        shifted.append(0)   # Add a zero at the least significant bit (LSB)
    
    return shifted

def SRL(rs1, n):
    shifted = rs1[:]  # copy to avoid mutating original

    for _ in range(n):
        shifted.pop()       # remove the rightmost bit (LSB)
        shifted.insert(0, 0)  # insert 0 at the left (MSB)

    return shifted

def SRA(rs1, n):
    shifted = rs1[:]  # copy to avoid mutating original
    msb = rs1[0]      # store the original sign bit

    for _ in range(n):
        shifted.pop()         # remove LSB
        shifted.insert(0, msb)  # insert MSB (sign bit) at left

    return shifted

#======
#ADDERS
#======

def half_adder(a, b):
    sum_bit = 1 if a != b else 0      # XOR for single bits
    carry   = 1 if a == 1 and b == 1 else 0  # AND for single bits
    return sum_bit, carry

def full_adder(a, b, carry_in):
    sum1, carry1 = half_adder(a, b)
    sum2, carry2 = half_adder(sum1, carry_in)
    carry_out = 1 if (carry1 == 1 or carry2 == 1) else 0  # OR
    return sum2, carry_out

#==============
#BITVECTOR MATH
#==============

# def ADD(rs1, rs2):
#     result = bop.init_bitvector()
#     carry = 0
#     for i in range(31, -1, -1): # In the event we ever switch off of 32bit, this needs to be adjusted.
#         sum_bit, carry = full_adder(rs1[i], rs2[i], carry)
#         result[i] = sum_bit
#     # Flag checks
#     N = result[0]                                                 # Negative flag
#     Z = 0 if any(result) else 1                                   # Zero flag
#     C = carry                                                     # Carry out of MSB
#     V = int(rs1[0] == rs2[0] and result[0] != rs1[0])             # Overflow flag

#     return result[-XLEN:], {"N": N, "Z": Z, "C": C, "V": V}

def ADD(rs1, rs2):
    if len(rs1) != len(rs2):
        raise ValueError("Bitvectors must have the same length")
    
    bitlen = len(rs1)
    result = bop.init_bitvector()
    carry = 0

    # Process bits from LSB to MSB
    for i in reversed(range(bitlen)):
        sum_bit, carry = full_adder(rs1[i], rs2[i], carry)
        result[i] = sum_bit

    # Flags
    N = result[0]                                        # Negative flag (MSB)
    Z = 0 if any(result) else 1                          # Zero flag
    C = carry                                            # Carry out of MSB
    V = int(rs1[0] == rs2[0] and result[0] != rs1[0])    # Overflow flag

    return result, {"N": N, "Z": Z, "C": C, "V": V}


def SUB(rs1, rs2):
    neg_rs2 = twos_complement(rs2)
    result, flags = ADD(rs1, neg_rs2)
    flags['C'] = 0 if flags['C'] else 1
    # flags['V'] = AND(XOR(rs1[0], rs2[0]), XOR(result[0], rs1[0]))
    flags['V'] = int(rs1[0] != rs2[0] and result[0] != rs1[0])
    return result[-XLEN:], flags

def SUB_unsigned(a_bits, b_bits, bitlen):
    neg_b = twos_complement(b_bits)  # produce same-width negation
    result, carry = ADD(a_bits, neg_b, bitlen)
    # In unsigned subtraction, carry=0 means borrow occurred
    borrow = 0 if carry else 1
    return result, borrow

# def SUB_unsigned(a_bits, b_bits, bitlen):
#     result = bop.init_bitvector(bitlen)
#     borrow = 0

#     for i in range(bitlen - 1, -1, -1):
#         a_bit = a_bits[i]
#         b_bit = b_bits[i]

#         # Subtract with borrow: diff = a - b - borrow
#         diff_bit = a_bit ^ b_bit ^ borrow
#         borrow = (not a_bit and (b_bit or borrow)) or (b_bit and borrow)
#         result[i] = int(diff_bit)

#     return result, int(borrow)


#===========
#MULTIPLIERS
#===========

def MUL(rs1, rs2):
    accumulator = bop.init_bitvector()
    multiplicand = rs1[:]
    multiplier = rs2[:]
    overflow = 0 
    step = 0 # MUL tracing requirement

    for _ in range(XLEN):
        if multiplier[-1] == 1:
            print("  -> LSB = 1, adding multiplicand to accumulator")
            accumulator, flags = ADD(accumulator, multiplicand)
            if flags["C"] == 1:   # carry-out from ADD MSB
                overflow = 1
        else:
            print("  -> LSB = 0, skipping addition")

        # Before shifting multiplicand, check if MSB will be lost
        if multiplicand[0] == 1:
            overflow = 1

        multiplicand = SLL(multiplicand, 1)
        multiplier = SRL(multiplier, 1)

        #trace code here
        print("Step:", step)
        print("  Accumulator:", bop.bits_to_str(accumulator))
        print("  Multiplier: ", bop.bits_to_str(multiplier))
        print("  Multiplicand:", bop.bits_to_str(multiplicand))

        step = step + 1

    return accumulator[-XLEN:], {"overflow": overflow}

def DIV(rs1, rs2):
    # Signed 32-bit division: returns quotient.
    # Can't divide by 0, return -1
    if rs2 == [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]:
        return [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
    neg_dividend = 1 if rs1[0] == 1 else 0
    neg_divisor = 1 if rs2[0] == 1 else 0
    # Step 2: Take absolute values
    dividend = twos_complement(rs1) if neg_dividend else rs1[:]
    divisor = twos_complement(rs2) if neg_divisor else rs2[:]
    # init quotient and remainder
    quotient = bop.init_bitvector()
    remainder = bop.init_bitvector()
    for i in range(XLEN):
        # Shift remainder left, bring in next dividend bit
        remainder = SLL(remainder, 1)
        remainder[-1] = dividend[i]
        # Compare remainder >= divisor
        if remainder >= divisor:
            remainder, _ = SUB(remainder, divisor)
            quotient[i] = 1

    # Step 4: Apply quotient sign
    if neg_dividend != neg_divisor:
        quotient = twos_complement(quotient)


    # Step 5: Apply remainder sign (same as dividend)
    if neg_dividend == 1:
        remainder = twos_complement(remainder)

    remainder_flag = remainder[-1]

    return quotient, remainder_flag

#==================
#IEE-754 OPERATIONS
#==================

def init_bitvector_max_exp():
    return [1,1,1,1,1,1,1,0]  # 254

def init_bitvector_zero_exp():
    bitvector = [0 for _ in range(8)] 
    return bitvector

def normalize(mant, exp):
    overflow = 0
    underflow = 0

    # Overflow: extra leading bit in mantissa
    if mant[0] == 1 and len(mant) > 1:
        mant = SRL(mant, 1)
        exp = bop.inc_one(exp)
        # Exponent overflow
        if exp > init_bitvector_max_exp():  # 8-bit max: 255
            overflow = 1

    # Underflow: leading zeros in mantissa
    while mant[0] == 0:
        mant = SLL(mant, 1)
        exp = bop.dec_one(exp)
        # Exponent underflow
        if exp < init_bitvector_zero_exp():  # 0
            underflow = 1
            break

    return mant, exp, overflow, underflow


def round_mantissa(mant):
    fraction_len = 23
    # extra bits beyond fraction
    extra_bits = mant[fraction_len+1:]
    round_bit = mant[fraction_len]
    sticky_bit = 1 if any(extra_bits) else 0


    # Determine if we need to increment mantissa
    if round_bit == 1 and (sticky_bit or mant[fraction_len-1]):
        mant = bop.inc_one(mant[:fraction_len+1]) + mant[fraction_len+1:]  # increment upper part
    else:
        mant = mant[:fraction_len+1]  # truncate extra bits

    return mant

def fadd_32(a, b):
    # Step 1: Unpack operands
    sign_a, exp_a, frac_a = bop.unpack_32(a)
    sign_b, exp_b, frac_b = bop.unpack_32(b)

    # Step 2: Handle denormalized numbers (no implicit 1 if exponent is 0)
    mant_a = ([1] + frac_a) if exp_a > init_bitvector_zero_exp() else frac_a[:]
    mant_b = ([1] + frac_b) if exp_b > init_bitvector_zero_exp() else frac_b[:]

    # Step 3: Align exponents
    while exp_b > exp_a:
        mant_a = SRL(mant_a, 1)
        exp_a = bop.inc_one(exp_a)
    while exp_a > exp_b:
        mant_b = SRL(mant_b, 1)
        exp_b = bop.inc_one(exp_b)

    # Step 4: Add or subtract mantissas depending on signs
    mant_len = max(len(mant_a), len(mant_b))
    pad_len = XLEN - mant_len
    mant_a_padded = [0]*pad_len + mant_a
    mant_b_padded = [0]*pad_len + mant_b

    if sign_a == sign_b:
        mant_sum, _ = ADD(mant_a_padded, mant_b_padded)
        result_sign = sign_a
    else:
        if mant_a_padded > mant_b_padded:
            mant_sum, _ = SUB(mant_a_padded, mant_b_padded)
            result_sign = sign_a
        else:
            mant_sum, _ = SUB(mant_b_padded, mant_a_padded)
            result_sign = sign_b
    mant_sum = mant_sum[pad_len:]

    # Step 5: Normalize mantissa and adjust exponent
    mant_sum, exp_a, overflow, underflow = normalize(mant_sum, exp_a)

    # Step 6: Rounding
    mant_sum = round_mantissa(mant_sum)

    # Step 7: Handle special cases
    if overflow:
        exp_a = bop.init_bitvector_max_exp()
        mant_sum = [0]*len(mant_sum)
    if underflow:
        mant_sum = [0]*len(mant_sum)
        exp_a = bop.init_bitvector_zero_exp()
        result_sign = 0  # +0

    # Step 8: Pack result
    if exp_a > bop.init_bitvector_zero_exp():
        result_bits = bop.pack_32([result_sign], exp_a, mant_sum[1:])
    else:
        result_bits = bop.pack_32([result_sign], exp_a, mant_sum[:])

    return result_bits, overflow, underflow


def fsub_32(a, b):
    # Step 1: Flip the sign of b
    sign_b, exp_b, frac_b = bop.unpack_32(b)
    flipped_sign_b = [XOR(sign_b[0], 1)]  # 0->1, 1->0
    b_flipped = bop.pack_32(flipped_sign_b, exp_b, frac_b)

    # Step 2: Use fadd_32 on a and -b
    result_bits, overflow, underflow = fadd_32(a, b_flipped)

    return result_bits, overflow, underflow

# def fmul_32(a, b):
#     # Step 1: Unpack operands
#     sign_a, exp_a, frac_a = bop.unpack_32(a)
#     sign_b, exp_b, frac_b = bop.unpack_32(b)

#     # Step 2: Determine result sign
#     result_sign = int(sign_a[0] != sign_b[0])

#     # Step 3: Handle zero operands early
#     zero_exp = init_bitvector_zero_exp()
#     zero_frac = [0]*len(frac_a)
#     if exp_a == zero_exp and all(bit == 0 for bit in frac_a):
#         return bop.pack_32([result_sign], zero_exp, zero_frac), 0, 0
#     if exp_b == zero_exp and all(bit == 0 for bit in frac_b):
#         return bop.pack_32([result_sign], zero_exp, zero_frac), 0, 0

#     # Step 4: Add implicit 1 for normalized numbers
#     if compare_bitvectors_gt(exp_a, zero_exp):
#         mant_a = [1] + frac_a[:]
#     else:
#         mant_a = frac_a[:]
#     if compare_bitvectors_gt(exp_b, zero_exp):
#         mant_b = [1] + frac_b[:]
#     else:
#         mant_b = frac_b[:]

#     # Step 5: Multiply mantissas using bitvector MUL
#     mant_product, mul_flags = MUL(mant_a, mant_b)
#     overflow = 0
#     underflow = 0
#     if mul_flags["overflow"] == 1:
#         overflow = 1

#     # Step 6: Exponent addition with bias subtraction
#     bias = bop.str_to_bits(ut.encoded_twos_complement(127)["bin"])
#   # bias for single-precision. We need to encode 127 into a bitvector somehow (encode_twos_complement). Should we do this by calling the function from CPU_sim?
#     temp_exp, _ = ADD(exp_a, exp_b)
#     result_exp, _ = SUB(temp_exp, bias)

#     # Step 7: Normalize mantissa
#     # If MSB of product is 1 (overflow from multiply), shift right
#     if mant_product[0] == 1:
#         mant_product = SRL(mant_product, 1)
#         result_exp = bop.inc_one(result_exp)
#         if compare_bitvectors_gt(result_exp, init_bitvector_max_exp()):
#             overflow = 1
#     # If MSB = 0, shift left until normalized
#     while mant_product[0] == 0:
        
#         mant_product = SLL(mant_product, 1)
#         result_exp = bop.dec_one(result_exp)
#         if compare_bitvectors_gt(zero_exp, result_exp) == 1:
#             underflow = 1
#             break

#     # Step 8: Round mantissa (approximate round-to-nearest-even)
#     mant_product = round_mantissa(mant_product)

#     # Step 9: Handle special cases
#     if overflow:
#         result_exp = init_bitvector_max_exp()
#         mant_product = [0]*len(mant_product)
#     if underflow:
#         result_exp = zero_exp
#         mant_product = [0]*len(mant_product)
#         result_sign = 0  # +0

#     # Step 10: Pack final result
#     if compare_bitvectors_gt(result_exp, zero_exp):
#         result_bits = fr.pack_32([result_sign], result_exp, mant_product[1:])  # drop implicit 1
#     else:
#         result_bits = fr.pack_32([result_sign], result_exp, mant_product[:])   # denormal

#     return result_bits, overflow, underflow