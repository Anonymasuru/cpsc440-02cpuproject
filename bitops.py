import arithmetic_logic_unit as alu
# file for bit manipulation operations
XLEN = 32
# converts bitvector into more legible string with underscores every 8 bits
def bits_to_str(bits):
    XLEN = len(bits)
    chunks = [''.join(str(b) for b in bits[i:i+8]) for i in range(0, XLEN, 8)]
    return '_'.join(chunks)
# reverse output of b2str and return str to bitvector
def str_to_bits(bitstr):
    return [int(c) for c in bitstr.replace('_', '')]
# creates a new bitvector of length XLEN initialized to all 0s
def bits_to_hex(bits):
    nibble_to_hex = {
        (0,0,0,0): '0', (0,0,0,1): '1', (0,0,1,0): '2', (0,0,1,1): '3',
        (0,1,0,0): '4', (0,1,0,1): '5', (0,1,1,0): '6', (0,1,1,1): '7',
        (1,0,0,0): '8', (1,0,0,1): '9', (1,0,1,0): 'A', (1,0,1,1): 'B',
        (1,1,0,0): 'C', (1,1,0,1): 'D', (1,1,1,0): 'E', (1,1,1,1): 'F'
    }
    return ''.join(nibble_to_hex[tuple(bits[i:i+4])] for i in range(0, len(bits), 4))
# stub. Might be necessary, idk yet
def hex_to_bits(hexstr):
    return hexstr
    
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
    # Truncate/pad result to original length (handles carry)
    result = result[-bitlen:]  # take last 'bitlen' bits
    return result
# sign-extend bitvector to target length (extends bitvector but keeps sign)
def sign_extend(bits, target_length):
    current_len = len(bits)
    if current_len >= target_length:
        return bits[-target_length:]
    return [bits[0]] * (target_length - current_len) + bits
# zero-extend bitvector to target length (extends bitvector but does not keep sign)
def zero_extend(bits, target_length):
    current_len = len(bits)
    if current_len >= target_length:
        return bits[-target_length:]
    return [0] * (target_length - current_len) + bits
def unpack_32(bits):
    sign = [bits[0]]       
    exp = bits[1:9] 
    frac = bits[9:]
    return sign, exp, frac
# inverse of unpack_32
def pack_32(sign, exp, frac):
    bits = sign + exp + frac
    return bits