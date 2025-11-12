class FloatRegister:
    def __init__(self, num_registers=32, flen=32):
        self.num_registers = num_registers
        self.flen = flen
        self.regs = [[0] * flen for _ in range(num_registers)]

    def read(self, idx):
        return 0.0 if idx == 0 else self.regs[idx]

    def write(self, idx, value):
        if idx != 0:
            self.regs[idx] = float(value)
    # splits bitvector into sign, exponent, and fraction components