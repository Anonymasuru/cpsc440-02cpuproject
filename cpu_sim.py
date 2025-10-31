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
            
            # ==== I-type ====
            elif opcode == 0x13:  # ADDI,ANDI,ORI,XORI,SLLI,SRLI,SRAI
                imm = sign_extend(instr >> 20, 12)
                if funct3 == 0x0:  # ADDI
                    self.regs[rd] = (self.regs[rs1] + imm) & 0xFFFFFFFF
                elif funct3 == 0x7:  # ANDI
                    self.regs[rd] = self.regs[rs1] & imm
                elif funct3 == 0x6:  # ORI
                    self.regs[rd] = self.regs[rs1] | imm
                elif funct3 == 0x4:  # XORI
                    self.regs[rd] = self.regs[rs1] ^ imm
                elif funct3 == 0x1:  # SLLI
                    shamt = (instr >> 20) & 0x1F
                    self.regs[rd] = (self.regs[rs1] << shamt) & 0xFFFFFFFF
                elif funct3 == 0x5:  # SRLI/SRAI
                    shamt = (instr >> 20) & 0x1F
                    if funct7 == 0x00:
                        self.regs[rd] = (self.regs[rs1] % (1 << 32)) >> shamt
                    elif funct7 == 0x20:
                        self.regs[rd] = (self.regs[rs1] >> shamt) & 0xFFFFFFFF

            elif opcode == 0x03:  # LW
                imm = sign_extend(instr >> 20, 12)
                addr = (self.regs[rs1] + imm) & 0xFFFFFFFF
                self.regs[rd] = self.mem.load_word(addr)

            elif opcode == 0x23:  # SW
                imm = ((instr >> 25) << 5) | ((instr >> 7) & 0x1F)
                imm = sign_extend(imm, 12)
                addr = (self.regs[rs1] + imm) & 0xFFFFFFFF
                self.mem.store_word(addr, self.regs[rs2])

            elif opcode == 0x63:  # BEQ, BNE
                imm = ((instr >> 31) << 12) | (((instr >> 7) & 1) << 11) | (((instr >> 25) & 0x3F) << 5) | (((instr >> 8) & 0xF) << 1)
                imm = sign_extend(imm, 13)
                if funct3 == 0x0 and self.regs[rs1] == self.regs[rs2]:  # BEQ
                    next_pc = self.pc + imm
                elif funct3 == 0x1 and self.regs[rs1] != self.regs[rs2]:  # BNE
                    next_pc = self.pc + imm

            elif opcode == 0x37:  # LUI
                imm = instr & 0xFFFFF000
                self.regs[rd] = imm

            elif opcode == 0x17:  # AUIPC
                imm = instr & 0xFFFFF000
                self.regs[rd] = (self.pc + imm) & 0xFFFFFFFF

            elif opcode == 0x6F:  # JAL
                imm = ((instr >> 31) << 20) | (((instr >> 12) & 0xFF) << 12) | (((instr >> 20) & 1) << 11) | (((instr >> 21) & 0x3FF) << 1)
                imm = sign_extend(imm, 21)
                self.regs[rd] = self.pc + 4
                next_pc = (self.pc + imm) & 0xFFFFFFFF
                if rd == 0 and imm == 0:
                    print("HALT detected (JAL x0, 0).")
                    break

            elif opcode == 0x67:  # JALR
                imm = sign_extend(instr >> 20, 12)
                self.regs[rd] = self.pc + 4
                next_pc = (self.regs[rs1] + imm) & 0xFFFFFFFE

            else:
                raise NotImplementedError(f"Unsupported opcode: {opcode:07b}")

            self.pc = next_pc
            self.regs[0] = 0  # x0 is always 0

        print("Program halted.")
        self.dump_registers()

    def dump_registers(self):
        print("\n==== Register Dump ====")
        for i in range(0, 32, 4):
            row = ' '.join([f"x{j:02}={self.regs[j]:08X}" for j in range(i, i+4)])
            print(row)

if __name__ == "__main__":
    with open("test_base.hex") as f:
        lines = f.readlines()
    cpu = CPU()
    cpu.load_prog_hex(lines)
    cpu.run()

