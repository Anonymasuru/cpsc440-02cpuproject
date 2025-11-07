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
    def sign_extend(self, bits, target_length):
        current_len = len(bits)
        if current_len >= target_length:
            return bits[-target_length:]
        return [bits[0]] * (target_length - current_len) + bits

    def zero_extend(self, bits, target_length):
        current_len = len(bits)
        if current_len >= target_length:
            return bits[-target_length:]
        return [0] * (target_length - current_len) + bits

    def bits_to_hex(self, bits):
        nibble_to_hex = {
            (0,0,0,0): '0', (0,0,0,1): '1', (0,0,1,0): '2', (0,0,1,1): '3',
            (0,1,0,0): '4', (0,1,0,1): '5', (0,1,1,0): '6', (0,1,1,1): '7',
            (1,0,0,0): '8', (1,0,0,1): '9', (1,0,1,0): 'A', (1,0,1,1): 'B',
            (1,1,0,0): 'C', (1,1,0,1): 'D', (1,1,1,0): 'E', (1,1,1,1): 'F'
        }
        return ''.join(nibble_to_hex[tuple(bits[i:i+4])] for i in range(0, len(bits), 4))