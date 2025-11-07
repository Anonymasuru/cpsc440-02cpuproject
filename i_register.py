import arithmetic_logic_unit as alu

class IntegerRegister:
    def __init__(self, num_registers=32, xlen=32):
        self.num_registers = num_registers
        self.xlen = xlen
        self.regs = [0] * num_registers

    def read(self, idx):
        return 0 if idx == 0 else self.regs[idx]

    def write(self, idx, value):
        if idx != 0:
            self.regs[idx] = value & ((1 << self.xlen) - 1)

    # helpers
