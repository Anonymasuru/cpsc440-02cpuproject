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

    def run(self, max_steps=200):
        for step in range(max_steps):
            instr = self.fetch()
            opcode = instr & 0x7F
            rd = (instr >> 7) & 0x1F
            funct3 = (instr >> 12) & 0x7
            rs1 = (instr >> 15) & 0x1F
            rs2 = (instr >> 20) & 0x1F
            funct7 = (instr >> 25) & 0x7F

            next_pc = self.pc + 4

            def sign_extend(value, bits):
                sign = 1 << (bits - 1)
                return (value & (sign - 1)) - (value & sign)
            
            # ==== R-type ====
            if opcode == 0x33:  # ADD,SUB,AND,OR,XOR,SLL,SRL,SRA
                if funct3 == 0x0:
                    if funct7 == 0x00:
                        self.regs[rd] = (self.regs[rs1] + self.regs[rs2]) & 0xFFFFFFFF
                    elif funct7 == 0x20:
                        self.regs[rd] = (self.regs[rs1] - self.regs[rs2]) & 0xFFFFFFFF
                elif funct3 == 0x7:
                    self.regs[rd] = self.regs[rs1] & self.regs[rs2]
                elif funct3 == 0x6:
                    self.regs[rd] = self.regs[rs1] | self.regs[rs2]
                elif funct3 == 0x4:
                    self.regs[rd] = self.regs[rs1] ^ self.regs[rs2]
                elif funct3 == 0x1:
                    self.regs[rd] = (self.regs[rs1] << (self.regs[rs2] & 0x1F)) & 0xFFFFFFFF
                elif funct3 == 0x5:
                    if funct7 == 0x00:
                        self.regs[rd] = (self.regs[rs1] % (1 << 32)) >> (self.regs[rs2] & 0x1F)
                    elif funct7 == 0x20:
                        self.regs[rd] = (self.regs[rs1] >> (self.regs[rs2] & 0x1F)) & 0xFFFFFFFF



