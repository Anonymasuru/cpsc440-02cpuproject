# XLEN = 32

# class IntegerRegisterFile:
#     def __init__(self, num_registers=32, xlen=32):
#         self.num_registers = num_registers
#         self.xlen = xlen
#         self.regs = [0] * num_registers

#     def read(self, idx):
#         return 0 if idx == 0 else self.regs[idx]

#     def write(self, idx, value):
#         if idx != 0:
#             self.regs[idx] = value & ((1 << self.xlen) - 1)

#     def dump(self):
#         for i in range(0, self.num_registers, 4):
#             print(' '.join([f"x{j:02}={self.read(j):08X}" for j in range(i, i+4)]))

XLEN = 32

class IntegerRegister:
    def __init__(self, num_registers=32):
        self.num_registers = num_registers
        self.xlen = XLEN
        self.regs = [0] * num_registers

    def read(self, idx):
        return 0 if idx == 0 else self.regs[idx]

    def write(self, idx, value):
        if idx != 0:
            self.regs[idx] = value & ((1 << self.xlen) - 1)