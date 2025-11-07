XLEN = 32

class FloatRegister:
    def __init__(self, num_registers=32):
        self.num_registers = num_registers
        self.xlen = XLEN
        self.regs = [0.0] * num_registers

    def read(self, idx):
        return 0.0 if idx == 0 else self.regs[idx]

    def write(self, idx, value):
        if idx != 0:
            self.regs[idx] = float(value)
    
    def unpack_32(self, bits):
        sign = [bits[0]]       
        exp = bits[1:9] 
        frac = bits[9:]
        return sign, exp, frac

    def pack_32(self, sign, exp, frac):
        bits = sign + exp + frac
        return bits