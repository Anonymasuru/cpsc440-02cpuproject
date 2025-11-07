import cpu_sim as cpu
import arithmetic_logic_unit as alu
# file for bit manipulation operations
XLEN = cpu.XLEN
# converts bitvector into more legible string with underscores every 8 bits
def bits_to_str(bits):
    XLEN = len(bits)
    chunks = [''.join(str(b) for b in bits[i:i+8]) for i in range(0, XLEN, 8)]
    return '_'.join(chunks)
# reverse output of b2str and return str to bitvector
def str_to_bits(bitstr):
    return [int(c) for c in bitstr.replace('_', '')]
# creates a new bitvector of length XLEN initialized to all 0s
def init_bitvector():
    bitvector = [0 for _ in range(XLEN)] 
    return bitvector
# creates a new bitvector of length XLEN with total value of 1 [000...0001]
def init_bitvector_one():
    bitvector = init_bitvector()
    bitvector[-1] = 1
    return bitvector
# increments bitvector by 1
def inc_one(bits):
    inc = init_bitvector_one()
    result, _ = alu.ADD(bits, inc)
    return result
# decrements bitvector by 1
def dec_one(bits):
    dec = init_bitvector_one()
    result, _ = alu.SUB(bits, dec)
    return result