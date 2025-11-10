# deprecated

# register_file.py
class IntegerRegisterFile:
    def __init__(self, num_registers=32, xlen=32):
        self.num_registers = num_registers
        self.xlen = xlen
        self.regs = [0] * num_registers

    def read(self, idx):
        if idx < 0 or idx >= self.num_registers:
            raise IndexError("Register index out of range")
        return 0 if idx == 0 else self.regs[idx]

    def write(self, idx, value):
        if idx == 0:
            return
        if idx < 0 or idx >= self.num_registers:
            raise IndexError("Register index out of range")
        self.regs[idx] = value & ((1 << self.xlen) - 1)

    def dump(self):
        for i in range(0, self.num_registers, 4):
            print(' '.join([f"x{j:02}={self.read(j):08X}" for j in range(i, i+4)]))
