import arithmetic_logic_unit as alu
from arithmetic_logic_unit import init_bitvector_from_int, encoded_twos_complement, decoded_twos_complement

XLEN = 32

class Memory:
    def __init__(self, size=1024 * 1024):
        self.mem = bytearray(size)

    def load_word(self, addr):
        word = int.from_bytes(self.mem[addr:addr+4], "little")
        return word

    def store_word(self, addr, value):
        self.mem[addr:addr+4] = value.to_bytes(4, "little", signed=False)

    def load_prog_hex(self, lines, base_addr=0):
        addr = base_addr
        for line in lines:
            line = line.strip()
            if not line:
                continue
            val = int(line, 16)
            self.store_word(addr, val)
            addr += 4

class CPU:
    def __init__(self):
        self.regs = [0] * 32
        self.pc = 0
        self.mem = Memory()

    def load_prog_hex(self, lines, base_addr=0):
        self.mem.load_prog_hex(lines, base_addr)
        self.pc = base_addr

    def fetch(self):
        instr = self.mem.load_word(self.pc)
        return instr
