# File for placing reusable helper functions in

import arithmetic_logic_unit as alu

# convert integer into binary and hex string. Note that this returns strings; you may need to use bop.str_to_bits.
def encoded_twos_complement(self, value):
    overflow = value < -(2 ** (self.xlen - 1)) or value > (2 ** (self.xlen - 1)) - 1
    neg = value < 0
    magnitude = -value if neg else value
    bits = [(magnitude >> i) & 1 for i in reversed(range(self.xlen))]
    if neg:
        bits = alu.twos_complement(bits)
    bits = self.sign_extend(bits, self.xlen)
    bin_str = self.bits_to_str(bits)
    hex_str = self.bits_to_hex(bits)
    return {"bin": bin_str, "hex": hex_str, "overflow": overflow}
# convert bitvector into signed integer
def decoded_twos_complement(self, bits):
    # if string, convert to list of bits
    if isinstance(bits, str):
        bits = self.str_to_bits(bits)
    neg = bits[0] == 1
    mag_bits = alu.twos_complement(bits) if neg else bits
    result = 0
    for bit in mag_bits:
        result = (result * 2) + bit
    if neg:
        result = -result
    return result